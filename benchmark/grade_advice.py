"""Grade advice answers without knowing which model wrote them.

Usage: python -m benchmark.grade_advice            grade (stops and resumes safely)
       python -m benchmark.grade_advice --reveal   show the models, only once grading is finished
"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from .rubric import rubric_score
from .run_advice import OUT, PROMPTS, load_answers

CHECKLIST = Path(__file__).resolve().parents[1] / "config" / "checklists.json"
QUESTIONS_TO_GRADE = 2  # 2 questions x 3 models = 6 answers; cut from 4 before any names were revealed
MARKS = {"g": "good", "m": "mediocre", "f": "fail"}


def blind_order(question_id, models):
    """The same shuffled A/B/C order every time, different for each question."""
    order = sorted(models)
    random.Random("blind-v1" + question_id).shuffle(order)
    return dict(zip("ABCDEFG", order))


def pick_questions(prompts, answers, graded=()):
    """Random questions that every model answered fully. Ones already being graded stay in."""
    models = {m for _, m in answers}
    ready = [p for p in prompts if models and all(answers.get((p["id"], m), {}).get("status") == "answered" for m in models)]
    random.Random("sample-v1").shuffle(ready)
    ready.sort(key=lambda p: p["id"] not in graded)
    return ready[:QUESTIONS_TO_GRADE], models


def items_for(prompt):
    shared = json.loads(CHECKLIST.read_text())["advice"]["questions"]
    return {q["id"]: q["ask"] for q in shared} | {"specific": prompt["specific_check"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reveal", action="store_true")
    args = parser.parse_args()
    answers = load_answers()
    path = OUT / "my_marks.jsonl"
    saved = {(r["question"], r["letter"]): r["marks"] for r in map(json.loads, path.read_text().splitlines())} if path.exists() else {}
    chosen, models = pick_questions(json.loads(PROMPTS.read_text())["prompts"], answers, {q for q, _ in saved})
    if not chosen:
        raise SystemExit("No complete answers yet. Run: python -m benchmark.run_advice --go")
    todo = [(p, letter, model) for p in chosen for letter, model in blind_order(p["id"], models).items()
            if (p["id"], letter) not in saved]
    if args.reveal:
        if todo:
            raise SystemExit(f"{len(todo)} answers left to grade. The names stay hidden until you finish.")
        scores = defaultdict(list)
        for p in chosen:
            for letter, model in blind_order(p["id"], models).items():
                scores[model].append(rubric_score(p["weights"], saved[p["id"], letter]))
        for model, values in sorted(scores.items(), key=lambda kv: -sum(kv[1])):
            print(f"{model:<24}{sum(values) / len(values):>6.0%}   from {len(values)} answers")
        print("A handful of answers is only a hint, not a ranking.")
        return
    for count, (p, letter, model) in enumerate(todo, 1):
        print(f"\n{'=' * 70}\n{count} of {len(todo)}\nQUESTION: {p['prompt']}\n\nANSWER {letter}:\n{answers[p['id'], model]['text']}\n{'-' * 70}")
        marks = {}
        for item, ask in items_for(p).items():
            mark = ""
            while mark not in MARKS:
                mark = input(f"{ask}  [g]ood / [m]ediocre / [f]ail / [q]uit: ").strip().lower()
                if mark == "q":
                    print("Saved. Run the same command to continue.")
                    return
            marks[item] = MARKS[mark]
        with path.open("a") as f:
            f.write(json.dumps({"question": p["id"], "letter": letter, "marks": marks}) + "\n")
    print("\nAll graded. Add --reveal to see which model was which.")


if __name__ == "__main__":
    main()
