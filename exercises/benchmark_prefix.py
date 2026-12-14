"""Run from exercises/: python benchmark_prefix.py LLAMA_SERVER MODEL_GGUF"""
import csv
import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from statistics import median

import requests

from ex04_prompt_caching.caching import build_prompt
from ex07_cut_gate.gate import percentile

ORDERS = "A1 B2 C3 A1 B2 D4 E5 F6 G7 H8".split()


def measure(session, url, prompt, cache=True):
    params = dict(prompt=prompt, cache_prompt=cache, n_predict=1, temperature=0,
                  stream=True, ignore_eos=True, id_slot=0)
    start = time.perf_counter()
    first = None
    with session.post(url + "/completion", json=params, stream=True, timeout=60) as response:
        response.raise_for_status()
        for line in response.iter_lines(chunk_size=1):
            if not line.startswith(b"data: "):
                continue
            event = json.loads(line[6:])
            if not event["stop"] and first is None:
                first = (time.perf_counter() - start) * 1000
            if event["stop"]:
                if first is None:
                    raise RuntimeError(event)
                return event["timings"]["prompt_n"], round(first, 3)
    raise RuntimeError("Incomplete event stream")


def run(url):
    rows = []
    with requests.Session() as session:
        session.trust_env = False
        for _ in range(120):
            try:
                if session.get(url + "/health", timeout=1).ok:
                    break
            except requests.ConnectionError:
                pass
            time.sleep(0.25)
        else:
            raise RuntimeError("llama-server did not start")

        for trial in range(1, 6):
            for stable in ([True, False] if trial % 2 else [False, True]):
                measure(session, url, "Warm up", cache=False)
                for i, order in enumerate(ORDERS, 1):
                    segments, _ = build_prompt(order, stable)
                    prompt = "\n".join(segment[1] for segment in segments)
                    tokens, ms = measure(session, url, prompt)
                    if i == 1:
                        cold = tokens
                    rows.append(dict(trial=trial, stable_first=stable, position=i,
                                     order=order, prompt_evaluated=tokens,
                                     hit=tokens < cold / 2, ttft_ms=ms))
    return rows


def main(server, model):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    args = [server, "-m", model, "-c", "2048", "-np", "1", "-t", "4",
            "-tb", "4", "-ngl", "0", "--host", "127.0.0.1", "--port", port]
    proc = subprocess.Popen(args)
    try:
        rows = run("http://127.0.0.1:" + port)
    finally:
        proc.terminate()
        proc.wait()
    with Path("prefix_results.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for stable in (True, False):
        group = [r for r in rows if r["stable_first"] == stable]
        times = [r["ttft_ms"] for r in group]
        print(stable, sum(r["hit"] for r in group), len(group), median(times),
              percentile(times, 95), sorted({r["prompt_evaluated"] for r in group}))


if __name__ == "__main__":
    main(*sys.argv[1:])
