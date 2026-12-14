"""Run from exercises/: python benchmark_embeddings.py DIRECTORY_WITH_ONNX_AND_TOKENIZER"""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from statistics import mean

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from ex05_semantic_cache_trap.trap import entity_guard, load_pairs, score_pairs, sweep


def main(folder):
    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    model = ort.InferenceSession(str(folder / "model_qint8_avx512_vnni.onnx"),
                                providers=["CPUExecutionProvider"])

    @lru_cache
    def embed(text):
        # Symmetric query similarity. Each input is unpadded.
        tokens = tokenizer.encode("query: " + text)
        ids = np.array([tokens.ids], dtype=np.int64)
        features = {"input_ids": ids, "attention_mask": np.ones_like(ids),
                    "token_type_ids": np.zeros_like(ids)}
        hidden = model.run(["last_hidden_state"], features)[0]
        return hidden[0].mean(axis=0)

    pairs = load_pairs()
    trigram = score_pairs(pairs)
    e5 = score_pairs(pairs, embed_fn=embed)
    with open("embedding_results.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["pair", "same_answer", "guard_pass", "trigram", "e5"])
        for i, (a, b) in enumerate(zip(trigram, e5), 1):
            writer.writerow([i, a["same_answer"], entity_guard(a["cached"], a["incoming"]),
                             a["similarity"], b["similarity"]])
    for scores in (trigram, e5):
        for label in (True, False):
            print(label, mean(p["similarity"] for p in scores if p["same_answer"] == label))
        for guard in (None, entity_guard):
            for result in sweep(scores, [0.80, 0.85, 0.90, 0.95], guard):
                print(result["threshold"], result["true_hits"], result["false_hits"],
                      result["false_hit_rate"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
