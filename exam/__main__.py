"""The model exam: which model should do which task?

Usage, in order:
  python -m exam check             the exam itself: solutions pass, broken code fails (free)
  python -m exam plan              what it would cost (free)
  python -m exam answers --go      every model answers every prompt (paid)
  python -m exam judge --go        grade the answers that need a judge (paid)
  python -m exam human             grade a few of those yourself, without seeing names or the judge's marks
  python -m exam routes            build routes, check them on unseen prompts, write a report (free)

Add --preset NAME to use another folder in presets/.
"""
import argparse
import hashlib
import json
import random

from gateway.openrouter import BadKey, BudgetExceeded, read_key, worst_cost

from . import sandbox
from .collect import budget_for, collect, load, sender
from .grade import grade_by_tests, judge_text, read_marks, score_marks
from .preset import Preset
from .routes import average, choose, final_check, model_costs

LETTERS = {"g": "good", "m": "mediocre", "f": "fail"}


def check(preset):
    sandbox.prove()
    print("Sandbox: every escape attempt was stopped")
    problems = []
    for task, name, p in preset.all():
        if preset.tasks[task]["graded_by"] != "tests":
            continue
        passed, why = sandbox.passes_tests(p["solution"], p["tests"])
        if not passed:
            problems.append(f"{name}: the correct solution fails ({why})")
        if "broken" in p and sandbox.passes_tests(p["broken"], p["tests"])[0]:
            problems.append(f"{name}: the broken code passes")
    for task, prompts in preset.prompts.items():
        print(f"{task}: {len(prompts)} prompts, graded by {preset.tasks[task]['graded_by']}")
    if problems:
        raise SystemExit("\n".join(problems))
    print("The exam is sound: every solution passes and every broken version fails.")


def answer_jobs(preset):
    return [(name, model, spec, preset.ask(task, p)) for task, name, p in preset.all() for model, spec in preset.models.items()]


def judged(preset):
    return [(task, name, p) for task, name, p in preset.all() if preset.tasks[task]["graded_by"] == "judge"]


def marks_file(preset):
    """One file per judge, so two judges can be compared."""
    return preset.out / f"marks-{preset.settings['judge']['name']}.jsonl"


def plan(preset):
    jobs, budget = answer_jobs(preset), budget_for(preset)
    done = load(preset.out / "answers.jsonl")
    print(f"{len(preset.all())} prompts x {len(preset.models)} models = {len(jobs)} answers, {len(done)} already collected")
    for model, spec in preset.models.items():
        worst = sum(worst_cost(spec, text, preset.settings["max_output_tokens"]) for _, m, _, text in jobs if m == model)
        print(f"  {model:<24} at most ${worst:.2f}")
    judge = preset.settings["judge"]
    count = len(judged(preset)) * len(preset.models)
    worst = count * worst_cost(judge, "x" * 8000, judge["max_output_tokens"])
    print(f"  judge {judge['name']:<18} at most about ${worst:.2f} for {count} answers")
    print(f"Those are worst cases. Hard cap for everything: ${budget.cap:.2f}, used so far ${budget.spent:.4f}")


def collect_answers(preset, key, send=None):
    preset.freeze()
    collect(answer_jobs(preset), preset.out / "answers.jsonl", budget_for(preset), key,
            preset.settings["max_output_tokens"], send or sender(preset))


def run_judge(preset, key, send=None):
    preset.freeze()
    answers, judge = load(preset.out / "answers.jsonl"), preset.settings["judge"]
    jobs, lists = [], {}
    for task, name, p in judged(preset):
        for model in preset.models:
            if (name, model) not in answers:
                raise SystemExit("Collect the answers first: python -m exam answers --go")
            if answers[name, model]["status"] == "answered":  # no complete answer scores 0 without a judge
                lists[name] = preset.tasks[task]["checklist"]
                jobs.append((name, model, judge, judge_text(p["prompt"], p["key point"], answers[name, model]["text"], lists[name])))
    checklists = {json.dumps(sorted(c)): c for c in lists.values()}

    def usable(result):
        marks = next((m for c in checklists.values() if (m := read_marks(result["text"], c))), None)
        return result | ({"marks": marks, "status": "answered"} if marks else {"status": "failed", "error": "unreadable marks"})

    collect(jobs, marks_file(preset), budget_for(preset), key, judge["max_output_tokens"], send or sender(preset), usable, give_up=False)


def human_sample(preset, answers):
    """Random answered prompts, shuffled, so names can't be guessed from the order."""
    ready = [(task, name, model) for task, name, _ in judged(preset) for model in preset.models
             if answers.get((name, model), {}).get("status") == "answered"]
    random.Random("human-v1").shuffle(ready)
    return ready[:preset.settings["human_answers"]]


def human(preset, ask=input):
    answers, path = load(preset.out / "answers.jsonl"), preset.out / "human.jsonl"
    done, sample = load(path), human_sample(preset, answers)
    if not sample:
        raise SystemExit("Collect the answers first: python -m exam answers --go")
    todo = [s for s in sample if (s[1], s[2]) not in done]
    for count, (task, name, model) in enumerate(todo, 1):
        p, checklist = preset.prompts[task][name], preset.tasks[task]["checklist"]
        print(f"\n{'=' * 70}\n{count} of {len(todo)}\n{p['prompt']}\n\nKEY POINT: {p['key point']}\n\nANSWER:\n{answers[name, model]['text']}\n{'-' * 70}")
        marks = {}
        for item, rule in checklist.items():
            mark = ""
            while mark not in LETTERS:
                mark = ask(f"{rule['ask']}  [g]ood / [m]ediocre / [f]ail / [q]uit: ").strip().lower()
                if mark == "q":
                    return print("Finished answers are saved. Run the same command to continue.")
            marks[item] = LETTERS[mark]
        with path.open("a") as f:
            f.write(json.dumps({"prompt": name, "model": model, "status": "answered", "marks": marks}) + "\n")
    print("\nAll graded.")


def judge_agreement(preset, answers):
    """How often the judge gives the same mark as the person. None until there is something to compare."""
    people, judge = load(preset.out / "human.jsonl"), load(marks_file(preset))
    same = total = 0
    gaps = []
    for task, name, model in human_sample(preset, answers):
        a, b = people.get((name, model)), judge.get((name, model))
        if a and b and "marks" in b:
            checklist = preset.tasks[task]["checklist"]
            same += sum(a["marks"][i] == b["marks"][i] for i in checklist)
            total += len(checklist)
            gaps.append(score_marks(b["marks"], checklist) - score_marks(a["marks"], checklist))
    return {"answers": len(gaps), "same_mark": same / total, "judge_minus_person": average(gaps)} if gaps else None


def all_scores(preset, answers):
    """{(prompt, model): (score, reason)}"""
    sandbox.prove()
    marks, scores, to_run = load(marks_file(preset)), {}, {}
    for task, name, p in preset.all():
        rules = preset.tasks[task]
        for model in preset.models:
            answer = answers.get((name, model))
            if answer is None:
                raise SystemExit("Some answers are missing. Run: python -m exam answers --go")
            if rules["graded_by"] == "tests":
                to_run[name, model] = (p, answer)
            elif answer["status"] != "answered":
                scores[name, model] = (0.0, "no complete answer")
            elif "marks" not in marks.get((name, model), {}):
                raise SystemExit("Some answers are not judged yet. Run: python -m exam judge --go")
            else:
                scores[name, model] = (score_marks(marks[name, model]["marks"], rules["checklist"]), "")
    return scores | grade_by_tests(to_run)


def build(preset, scores, answers):
    old_model, routes, tables, new, old, new_costs, old_costs = preset.settings["baseline"], {}, {}, {}, {}, [], []
    for task in preset.tasks:
        chosen, _ = preset.split(task)
        routes[task], tables[task] = choose({m: [scores[p, m][0] for p in chosen] for m in preset.models},
                                            {m: model_costs(answers, chosen, m) for m in preset.models}, preset.settings["route_limit"])
    for task in preset.tasks:  # only after every route is decided
        _, unseen = preset.split(task)
        first = routes[task][0]
        new[task], old[task] = [scores[p, first][0] for p in unseen], [scores[p, old_model][0] for p in unseen]
        new_costs.append(model_costs(answers, unseen, first)); old_costs.append(model_costs(answers, unseen, old_model))
    costs = [None if None in c else average(c) for c in (new_costs, old_costs)]
    result = final_check(new, old, *costs, preset.settings["final_check"])
    return {"preset": preset.name, "models": list(preset.models), "judge": preset.settings["judge"]["name"], "baseline": old_model,
            "routes": routes, "choosing": tables, "final": result | {
                "new_scores": {t: average(v) for t, v in new.items()}, "old_scores": {t: average(v) for t, v in old.items()},
                "new_cost_per_1000": costs[0] and 1000 * costs[0], "old_cost_per_1000": costs[1] and 1000 * costs[1]}}


def show(report, uses):
    for task, table in report["choosing"].items():
        print(f"\n{task.upper()}: use {report['routes'][task][0]}")
        for r in table:
            cost = "unknown" if r["cost"] is None else f"${1000 * r['cost']:.2f}"
            print(f"  {r['model']:<24}{r['score']:>6.0%}{cost:>10} per 1,000   {r['verdict']}")
    f = report["final"]
    print(f"\nCHECK ON UNSEEN PROMPTS, against always using {report['baseline']}")
    for t in f["new_scores"]:
        print(f"  {t:<10}{f['new_scores'][t]:>6.0%}   was {f['old_scores'][t]:.0%}")
    if f["new_cost_per_1000"] is not None and f["old_cost_per_1000"] is not None:
        print(f"  cost per 1,000: ${f['new_cost_per_1000']:.2f}, was ${f['old_cost_per_1000']:.2f}")
    low, high = f["likely_difference"]
    print(f"  quality difference: likely between {100 * low:+.0f} and {100 * high:+.0f} points")
    print("RESULT: PASSED, these routes are ready to review" if f["passed"] else "RESULT: KEEP THE CURRENT ROUTES: " + "; ".join(f["broken_rules"]))
    a = report["judge_agreement"]
    print(f"\nJudge {report['judge']}: " + (f"gave the same mark as you {a['same_mark']:.0%} of the time, and scored {100 * a['judge_minus_person']:+.0f} points against you, on {a['answers']} answers"
                                          if a else "not checked against a person yet. Run: python -m exam human"))
    if report["judge_related_to"]:
        print(f"Caution: the judge comes from the same maker as {', '.join(report['judge_related_to'])}.")
    if uses > 1:
        print(f"Caution: the unseen prompts have now been used {uses} times. Each reuse makes them a weaker check.")


def make_routes(preset):
    preset.freeze()
    answers = load(preset.out / "answers.jsonl")
    scores = all_scores(preset, answers)
    judge = preset.settings["judge"]
    report = build(preset, scores, answers) | {
        "judge_agreement": judge_agreement(preset, answers),
        "judge_related_to": [m for m, s in preset.models.items() if s["maker"] == judge["maker"]]}
    # A new check is counted when the models, judge or rules change, not when the same report is shown again.
    setup = hashlib.sha256(json.dumps([preset.settings, sorted((k, v[0]) for k, v in scores.items())], sort_keys=True).encode()).hexdigest()
    history = preset.out / "checks.jsonl"
    past = [json.loads(line)["setup"] for line in history.read_text().splitlines()] if history.exists() else []
    if setup not in past:
        with history.open("a") as f:
            f.write(json.dumps({"setup": setup, "passed": report["final"]["passed"]}) + "\n")
        past.append(setup)
    (preset.out / "report.json").write_text(json.dumps(report | {"times_unseen_used": len(past)}, indent=2) + "\n")
    (preset.out / "scores.json").write_text(json.dumps([{"prompt": p, "model": m, "score": s, "reason": why} for (p, m), (s, why) in scores.items()], indent=1) + "\n")
    show(report, len(past))
    return report


def main():
    parser = argparse.ArgumentParser(prog="python -m exam", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=["check", "plan", "answers", "judge", "human", "routes"])
    parser.add_argument("--preset", default="tech")
    parser.add_argument("--go", action="store_true", help="make the paid calls")
    args = parser.parse_args()
    preset = Preset(args.preset)
    try:
        if args.step in ("answers", "judge"):
            if not args.go:
                plan(preset)
                return print("Nothing was sent. Add --go to make the calls.")
            check(preset) if args.step == "answers" else None
            return {"answers": collect_answers, "judge": run_judge}[args.step](preset, read_key())
        {"check": check, "plan": plan, "human": human, "routes": make_routes}[args.step](preset)
    except (BadKey, BudgetExceeded, sandbox.SandboxProblem) as stop:
        raise SystemExit(str(stop))


if __name__ == "__main__":
    main()
