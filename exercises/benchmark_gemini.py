"""Run from exercises/ with GEMINI_API_KEY set or in a local .env file."""
import csv
import os
import sys
from pathlib import Path
from statistics import mean

import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import errors

from ex05_semantic_cache_trap.trap import entity_guard, load_pairs, score_pairs, sweep


def main(model):
    load_dotenv(encoding="utf-8-sig")
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise SystemExit("Missing GEMINI_API_KEY")

    pairs = load_pairs()
    texts = list(dict.fromkeys(p[k] for p in pairs for k in ("cached", "incoming")))
    with genai.Client(api_key=key) as client:
        response = client.models.embed_content(model=model, contents=texts)
    vectors = {text: np.asarray(item.values) for text, item in
               zip(texts, response.embeddings, strict=True)}
    scored = score_pairs(pairs, embed_fn=vectors.__getitem__)
    if not all(np.isfinite(p["similarity"]) for p in scored):
        raise ValueError("Invalid cosine similarity")

    path = Path(__file__).with_name("gemini_results.csv")
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["pair", "same_answer", "guard_pass", "model", "dimensions", "similarity"])
        for i, p in enumerate(scored, 1):
            writer.writerow([i, p["same_answer"], entity_guard(p["cached"], p["incoming"]),
                             model, vectors[p["cached"]].size, p["similarity"]])
    for label in (True, False):
        print(label, mean(p["similarity"] for p in scored if p["same_answer"] == label))
    for guard in (None, entity_guard):
        for result in sweep(scored, [0.80, 0.85, 0.90, 0.95], guard):
            print(result)


if __name__ == "__main__":
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else "gemini-embedding-001")
    except errors.APIError as exc:
        raise SystemExit(f"Gemini API error {exc.code}: {exc.status}") from None
