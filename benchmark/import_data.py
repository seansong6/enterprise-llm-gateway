"""Turn the LLMRouterBench archive into one small table per group.

Usage: python -m benchmark.import_data path/to/bench-release.tar.gz

One row = one question answered by one model. Question and answer text is not kept there.
Question text goes to data/prompts/, which git ignores: the datasets keep their own licenses.
"""
import hashlib
import json
import sys
import tarfile
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
ARCHIVE_SHA256 = "b79f8cde1a6f029c2efa663a3a3b6f7748defb22341fe59f328cebef6648c8f1"

# USD per million tokens (input, output), from the LLMRouterBench README, commit 15deef1.
PRICES = {
    "gpt-5": (1.25, 10.00),
    "deepseek-r1-0528": (0.50, 2.15),
    "qwen3-235b-a22b-2507": (0.09, 0.60),
}
# (dataset, split) in the benchmark -> our task name
TASKS = {
    ("livecodebench", "test"): "code",
    ("mmlupro", "test_3000"): "knowledge",
    ("simpleqa", "test"): "factual",
}


def group_for(question_text):
    """Same question text always lands in the same group: 60/20/20."""
    key = hashlib.sha256(question_text.encode()).hexdigest()[:16]
    bucket = int(hashlib.sha256(("split-v1" + key).encode()).hexdigest(), 16) % 10
    return "practice" if bucket < 6 else "tuning" if bucket < 8 else "hidden"


def make_row(task, model, record):
    tokens_in, tokens_out = record.get("prompt_tokens"), record.get("completion_tokens")
    answered = bool(tokens_in and tokens_out)
    price_in, price_out = PRICES[model]
    return {
        "question": f"{task}-{record['index']}",
        "task": task,
        "model": model,
        "status": "answered" if answered else "failed_call",
        "score": float(record["score"]) if answered else 0.0,
        "tokens_in": tokens_in if answered else None,
        "tokens_out": tokens_out if answered else None,
        # Recomputed: some recorded costs do not match the list price.
        "cost": (tokens_in * price_in + tokens_out * price_out) / 1e6 if answered else None,
    }


def main(archive):
    with open(archive, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != ARCHIVE_SHA256:
            raise SystemExit("Archive does not match the version this project was built on.")
    groups = {"practice": [], "tuning": [], "hidden": []}
    prompts = {"practice": {}, "tuning": {}, "hidden": {}}
    seen = set()
    with tarfile.open(archive) as tar:
        for member in tar:
            if not member.isfile() or not member.name.endswith(".json"):
                continue
            if not any(f"/{m}/" in member.name for m in PRICES):
                continue
            run = json.load(tar.extractfile(member))
            task = TASKS.get((run["dataset_name"], run["split"]))
            if task is None or run["model_name"] not in PRICES:
                continue
            if (task, run["model_name"]) in seen:
                raise SystemExit(f"Two result files for {task} / {run['model_name']}")
            seen.add((task, run["model_name"]))
            for record in run["records"]:
                group, row = group_for(record["origin_query"]), make_row(task, run["model_name"], record)
                groups[group].append(row)
                prompts[group][row["question"]] = {"question": row["question"], "task": task, "prompt": record["origin_query"]}
    if len(seen) != len(TASKS) * len(PRICES):
        raise SystemExit(f"Missing results, only found: {sorted(seen)}")
    DATA.mkdir(exist_ok=True)
    for name, rows in groups.items():
        rows.sort(key=lambda r: (r["task"], r["question"], r["model"]))
        (DATA / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        (DATA / "prompts").mkdir(exist_ok=True)
        (DATA / "prompts" / f"{name}.jsonl").write_text(
            "".join(json.dumps(p) + "\n" for _, p in sorted(prompts[name].items())))
        print(name, len(rows) // len(PRICES), "questions")


if __name__ == "__main__":
    main(sys.argv[1])
