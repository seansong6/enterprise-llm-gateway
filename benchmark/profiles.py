"""Summarise practice results into config/model_profiles.json.

Usage: python -m benchmark.profiles
"""
import json
from collections import defaultdict
from pathlib import Path

from .import_data import PRICES
from .scoreboard import load

OUT = Path(__file__).resolve().parents[1] / "config" / "model_profiles.json"


def build(table):
    groups = defaultdict(list)
    for results in table.values():
        for model, row in results.items():
            groups[model, row["task"]].append(row)
    models = {m: {"usd_per_million_in": p[0], "usd_per_million_out": p[1], "tasks": {}} for m, p in PRICES.items()}
    for (model, task), rows in sorted(groups.items()):
        lengths = [r["tokens_out"] for r in rows if r["tokens_out"] is not None]
        models[model]["tasks"][task] = {
            "questions": len(rows),
            "quality": round(sum(r["score"] for r in rows) / len(rows), 4),
            "average_tokens_out": round(sum(lengths) / len(lengths)),
        }
    return models


if __name__ == "__main__":
    OUT.write_text(json.dumps({"source": "LLMRouterBench, practice group only", "models": build(load("practice"))}, indent=2) + "\n")
    print("wrote", OUT.name)
