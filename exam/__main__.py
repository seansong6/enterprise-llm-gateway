"""The exam: which model should do which task, and which routing strategy is worth using?

Usage, in order:
  python -m exam check             the exam itself: solutions pass, broken code fails (free)
  python -m exam plan              what it would cost (free)
  python -m exam answers --go --first 3   a small pilot: 3 prompts per task (paid)
  python -m exam status            what the answers cost so far, and what the rest should cost (free)
  python -m exam answers --go      every model answers every prompt, skipping any already done (paid)
  python -m exam judge --go        grade the answers that need a judge (paid)
  python -m exam human             grade a few of those yourself, without seeing names or the judge's marks
  python -m exam labels --go       the labelling model sorts every prompt (paid, about a cent)
  python -m exam compare           compare strategies, check the best one on unseen prompts (free)
  python -m exam compare --budget 5    the best quality for at most $5 per 1,000 prompts (free)
  python -m exam compare --within 3    the cheapest within 3 points of GPT-5, or of --against MODEL (free)
  python -m exam publish           save the scores the app's What if page uses, for every preset that is ready (free)

Add --preset NAME to choose from presets/. Tasks are shared, so one that is already answered costs nothing
in another preset. Add --neat to use the tidy wording instead of
the messy one: answers are kept apart, but the spending cap is shared.
"""
import argparse
import hashlib
import json
import random

from gateway.openrouter import BadKey, BudgetExceeded, read_key, worst_cost

from . import labeller, sandbox, whatif
from .collect import budget_for, collect, load, sender
from .grade import NOT_STATED, check_answer, grade_by_answer, grade_by_tests, judge_text, plain, read_marks, score_marks
from .preset import Preset, names
from .routes import average, final_check
from .strategies import Table, advise, keyword_labels, shares, strategies

LETTERS = {"g": "good", "m": "mediocre", "f": "fail"}


def check(preset):
    sandbox.prove()
    print("Sandbox: every escape attempt was stopped")
    problems = []
    for task, name, p in preset.all():
        if preset.tasks[task]["graded_by"] == "answer":
            problem = check_exact(p)
            if problem:
                problems.append(f"{name}: {problem}")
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
    print("The exam is sound: every solution gives the right answer and every broken version fails.")


def check_exact(p):
    """Work the answer out again where there is a solution. Otherwise make sure it is really in the data."""
    rule = p["answer"]
    if "solution" in p:
        ended, text = sandbox.run(f"DATA = {p.get('data', '')!r}\n{p['solution']}")
        if ended != "finished":
            return f"the solution {ended}: {text.strip()[-150:]}"
        ok, why = check_answer(rule, text.strip())
        return None if ok else f"the solution disagrees: {why}"
    check_answer(rule, "1")  # raises if the rule can't be read
    if rule.startswith("text ") and not any(f" {plain(a)} " in f" {plain(p['data'])} " for a in rule[5:].partition(" but not ")[0].split(" | ")):
        return "the answer is not in the data"
    return None


def answer_jobs(preset, first=None, only=None):
    """first: only this many prompts per task, always from the ones used for choosing. only: just these models."""
    wanted = {n for t in preset.tasks for n in preset.split(t)[0][:first]} if first else None
    return [(name, model, spec, preset.ask(task, p)) for task, name, p in preset.all() if wanted is None or name in wanted
            for model, spec in preset.models.items() if not only or model in only]


def judged(preset):
    return [(task, name, p) for task, name, p in preset.all() if preset.tasks[task]["graded_by"] == "judge"]


def marks_file(preset):
    """One file per judge and thinking level, so two judges can be compared."""
    judge = preset.settings["judge"]
    return preset.out / f"marks-{judge['name']}{'-' + judge['reasoning_effort'] if 'reasoning_effort' in judge else ''}.jsonl"


def plan(preset, first=None):
    jobs, budget = answer_jobs(preset, first), budget_for(preset)
    done = load(preset.out / "answers.jsonl")
    print(f"{len(jobs) // len(preset.models)} prompts x {len(preset.models)} models = {len(jobs)} answers, {sum((j[0], j[1]) in done for j in jobs)} already collected")
    for model, spec in preset.models.items():
        worst = sum(worst_cost(spec, text, preset.settings["max_output_tokens"]) for _, m, _, text in jobs if m == model)
        print(f"  {model:<24} at most ${worst:.2f}")
    judge = preset.settings["judge"]
    count = len(judged(preset)) * len(preset.models)
    worst = count * worst_cost(judge, "x" * 8000, judge["max_output_tokens"])
    if count:
        print(f"  judge {judge['name']:<18} at most about ${worst:.2f} for {count} answers")
    print(f"Those are worst cases. Hard cap for everything: ${budget.cap:.2f}, used so far ${budget.spent:.4f}")


def collect_answers(preset, key, send=None, first=None, only=None):
    preset.freeze()
    collect(answer_jobs(preset, first, only), preset.out / "answers.jsonl", budget_for(preset), key,
            preset.settings["max_output_tokens"], send or sender(preset))


def run_judge(preset, key, send=None):
    preset.freeze()
    answers, judge = load(preset.out / "answers.jsonl"), preset.settings["judge"]
    jobs, lists = [], {}
    for task, name, p in judged(preset):
        for model in preset.models:
            if (name, model) not in answers:
                continue
            if answers[name, model]["status"] == "answered":  # no complete answer scores 0 without a judge
                lists[name] = preset.tasks[task]["checklist"]
                jobs.append((name, model, judge, judge_text(preset.said(p), p["key point"], answers[name, model]["text"], lists[name])))
    if not judged(preset):
        return print("Nothing in this preset needs a judge.")
    if not jobs:
        raise SystemExit("Collect the answers first: python -m exam answers --go")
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
        print(f"\n{'=' * 70}\n{count} of {len(todo)}\n{preset.said(p)}\n\nKEY POINT: {p['key point']}\n\nANSWER:\n{answers[name, model]['text']}\n{'-' * 70}")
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
            elif rules["graded_by"] == "answer":
                scores[name, model] = grade_by_answer(p, answer)
            elif answer["status"] != "answered":
                scores[name, model] = (0.0, "no complete answer")
            elif "marks" not in marks.get((name, model), {}):
                raise SystemExit("Some answers are not judged yet. Run: python -m exam judge --go")
            else:
                scores[name, model] = (score_marks(marks[name, model]["marks"], rules["checklist"]), "")
    return scores | grade_by_tests(to_run)


def label_file(preset):
    return preset.out / f"labels-{preset.settings['labeller']}-{labeller.version(preset.tasks)}.jsonl"


def run_labels(preset, key, send=None):
    name = preset.settings["labeller"]
    jobs = [(p_name, name, preset.models[name], labeller.request(preset.said(p), preset.tasks)) for _, p_name, p in preset.all()]
    collect(jobs, label_file(preset), budget_for(preset), key, 10, send or sender(preset), give_up=False)


def label_sets(preset):
    """{name: ({prompt: label}, dollars per prompt)}. The model's labels are left out until all are collected."""
    sets, name = {"Keywords": (keyword_labels(preset), 0.0)}, preset.settings["labeller"]
    rows = load(label_file(preset))
    rows = {n: rows[n, name] for _, n, _ in preset.all() if (n, name) in rows and rows[n, name]["status"] != "failed"}
    if len(rows) == len(preset.all()):
        costs = [r.get("cost") for r in rows.values()]
        sets[f"{name} labels"] = ({n: labeller.read_label(r["text"], preset.tasks) for n, r in rows.items()},
                                  None if None in costs else average(costs))
    return sets


def build(preset, scores, answers, budget=None, within=None, against=None):
    """Choose routes and a strategy on the choosing prompts. Only then look at the unseen ones."""
    settings, models = preset.settings, list(preset.models)
    seen, labels = Table(preset, scores, answers, 0), label_sets(preset)
    limit = None if budget is None else budget / 1000
    against = against or settings["baseline"]
    floor = None if within is None else seen.play(seen.always(against))["quality"] - within / 100
    advice = advise(seen, labels, settings["baseline"], limit, floor)
    routes, reasons, plays, pick = advice["routes"], advice["reasons"], advice["plays"], advice["pick"]
    baseline, rules = against, settings["final_check"]
    if within is not None:  # the person chose how much quality to give up
        rules = {"average_drop": within / 100, "task_drop": max(rules["task_drop"], 2 * within / 100)}
    elif limit is not None:  # compare with the best single model that fits the budget
        singles = {m: plays[f"Always {m}"][0] for m in models if plays[f"Always {m}"][0]["cost"] is not None and plays[f"Always {m}"][0]["cost"] <= limit}
        baseline = min(singles, key=lambda m: (-singles[m]["quality"], singles[m]["cost"])) if singles else None
    report = {
        "preset": preset.name, "models": models, "judge": settings["judge"]["name"], "budget_per_1000": budget, "within_points": within, "baseline": baseline,
        "routes": routes, "choosing": reasons, "recommended": pick,
        "right_labels": {n: average([float(l[name] == task) for task, name, _ in preset.all()]) for n, (l, _) in labels.items()},
        "strategies": [{"name": n, "usable": ok, "quality": r["quality"], "tasks": r["tasks"],
                        "cost_per_1000": None if r["cost"] is None else 1000 * r["cost"]} for n, (r, ok) in plays.items()],
        "final": None}
    if pick and baseline:
        unseen = Table(preset, scores, answers, 1)
        picks, cost, _ = strategies(unseen, routes, labels, settings["baseline"])[pick]
        new, old = unseen.play(picks, cost), unseen.play(unseen.always(baseline))
        report["final"] = final_check(new["scores"], old["scores"], new["cost"], old["cost"], rules, shares(preset), limit) | {
            "new_scores": new["tasks"], "old_scores": old["tasks"],
            "new_cost_per_1000": None if new["cost"] is None else 1000 * new["cost"],
            "old_cost_per_1000": None if old["cost"] is None else 1000 * old["cost"]}
    return report


def money(value):
    return "unknown" if value is None else f"${value:.2f}"


def show(report, uses):
    for task, table in report["choosing"].items():
        print(f"\n{task.upper()}" + (f": use {report['routes'][task][0]}" if report["routes"] else ""))
        for r in table:
            reason = r["verdict"] if report["budget_per_1000"] is None else ""
            print(f"  {r['model']:<24}{r['score']:>6.0%}{money(r['cost'] and 1000 * r['cost']):>10} per 1,000   {reason}")
    print("\nSTRATEGIES, on the prompts used for choosing" + ("" if report["budget_per_1000"] is None else f", budget ${report['budget_per_1000']:.2f} per 1,000"))
    for r in sorted(report["strategies"], key=lambda r: (not r["usable"], -r["quality"], r["cost_per_1000"] or 0)):
        note = "  <- recommended" if r["name"] == report["recommended"] else "" if r["usable"] else "  (for comparison only)"
        print(f"  {r['name']:<44}{r['quality']:>6.0%}{money(r['cost_per_1000']):>10}{note}")
    print("  Right labels: " + ", ".join(f"{n} {v:.0%}" for n, v in report["right_labels"].items()))
    print("  These prompts were written for one task each, so labelling real ones will be harder.")
    if len(report["right_labels"]) == 1:
        print("  The labelling model's labels are not collected yet. Run: python -m exam labels --go")
    f = report["final"]
    if not f:
        return print("\nRESULT: nothing fits those limits.")
    print(f"\nCHECK ON UNSEEN PROMPTS: {report['recommended']}, against always using {report['baseline']}")
    for t in f["new_scores"]:
        print(f"  {t:<10}{f['new_scores'][t]:>6.0%}   was {f['old_scores'][t]:.0%}")
    print(f"  cost per 1,000: {money(f['new_cost_per_1000'])}, was {money(f['old_cost_per_1000'])}")
    low, high = f["likely_difference"]
    print(f"  quality difference: likely between {100 * low:+.0f} and {100 * high:+.0f} points")
    if report["recommended"] == f"Always {report['baseline']}":
        print(f"RESULT: no strategy did better. Keep using {report['baseline']} for everything.")
    else:
        print("RESULT: PASSED, this strategy is ready to review" if f["passed"] else f"RESULT: KEEP USING {report['baseline']}: " + "; ".join(f["broken_rules"]))
    a = report["judge_agreement"]
    print(f"\nJudge {report['judge']}: " + (f"gave the same mark as you {a['same_mark']:.0%} of the time, and scored {100 * a['judge_minus_person']:+.0f} points against you, on {a['answers']} answers"
                                          if a else "not checked against a person yet. Run: python -m exam human"))
    if report["judge_related_to"]:
        print(f"Caution: the judge comes from the same maker as {', '.join(report['judge_related_to'])}.")
    if uses > 1:
        print(f"Caution: the unseen prompts have now been used {uses} times. Each reuse makes them a weaker check.")


def with_list_prices(preset, answers):
    """A free or discounted model is compared at what it would really cost a company."""
    out = {}
    for (name, model), row in answers.items():
        spec = preset.models.get(model, {})
        if "list_price_out" in spec:
            tokens = (row.get("tokens_in"), row.get("tokens_out"))
            row = row | {"cost": None if None in tokens else (tokens[0] * spec["list_price_in"] + tokens[1] * spec["list_price_out"]) / 1e6}
        out[name, model] = row
    return out


def compare(preset, budget=None, within=None, against=None):
    preset.freeze()
    answers = with_list_prices(preset, load(preset.out / "answers.jsonl"))
    scores = all_scores(preset, answers)
    judge = preset.settings["judge"]
    report = build(preset, scores, answers, budget, within, against) | {
        "judge_agreement": judge_agreement(preset, answers),
        "judge_related_to": [m for m, s in preset.models.items() if s["maker"] == judge["maker"]]}
    # A new check is counted when something that affects it changes, not when the same report is shown again.
    labels = {n: sorted(l.items()) for n, (l, _) in label_sets(preset).items()}
    setup = hashlib.sha256(json.dumps([preset.key, preset.settings, budget, within, against, labels, sorted((k, v[0]) for k, v in scores.items())], sort_keys=True).encode()).hexdigest()
    history = preset.out / "checks.jsonl"
    past = [json.loads(line)["setup"] for line in history.read_text().splitlines()] if history.exists() else []
    if setup not in past and report["final"]:
        with history.open("a") as f:
            f.write(json.dumps({"setup": setup, "strategy": report["recommended"], "passed": report["final"]["passed"]}) + "\n")
        past.append(setup)
    preset.reports.mkdir(parents=True, exist_ok=True)
    (preset.reports / "report.json").write_text(json.dumps(report | {"times_unseen_used": len(past)}, indent=2) + "\n")
    (preset.reports / "scores.json").write_text(json.dumps([{"prompt": p, "model": m, "score": s, "reason": why} for (p, m), (s, why) in scores.items()], indent=1) + "\n")
    show(report, len(past))
    return report


def publish(root=None, out=None, path=whatif.SAVED):
    """Every preset whose tasks are all answered and graded goes into the table the app reads."""
    table = {}
    for name in names(root):
        preset = Preset(name, root, out)
        try:
            answers = with_list_prices(preset, load(preset.out / "answers.jsonl"))
            scores = all_scores(preset, answers)
        except SystemExit:
            table = whatif.add_waiting(table, preset)
            print(f"{preset.name}: not ready, some answers are missing")
            continue
        table = whatif.add(table, preset, scores, answers, label_sets(preset))
        print(f"{preset.name}: ready, with {len(label_sets(preset))} ways to label")
    path.write_text(json.dumps(table, indent=1) + "\n")


def status(preset):
    """What has been collected so far, what it cost, and what the rest should cost."""
    answers, total = load(preset.out / "answers.jsonl"), len(preset.all())
    if not answers:
        return print("No answers collected yet.")
    print(f"{'':<24}{'answers':>9}{'cut off':>9}{'no reply':>10}{'typical wait':>14}{'per answer':>12}{'all ' + str(total):>9}")
    for model in preset.models:
        rows = [r for (_, m), r in answers.items() if m == model]
        costs = [r["cost"] for r in rows if r.get("cost") is not None]
        waits = sorted(r["seconds"] for r in rows)
        each = average(costs) if costs else None
        print(f"{model:<24}{len(rows):>9}{sum(r['status'] == 'cut_off' for r in rows):>9}{sum(r['status'] == 'failed' for r in rows):>10}"
              + (f"{waits[len(waits) // 2]:>13.0f}s" if waits else f"{'':>14}") + (f"{'$' + format(each, '.5f'):>12}{'$' + format(each * total, '.2f'):>9}" if costs else ""))
    print(f"Used so far ${budget_for(preset).spent:.4f} of ${preset.settings['spending_cap']:.2f}")


def main():
    parser = argparse.ArgumentParser(prog="python -m exam", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=["check", "plan", "answers", "status", "judge", "human", "labels", "compare", "publish"])
    parser.add_argument("--preset", default="software", choices=names())
    parser.add_argument("--neat", action="store_true", help="use the tidy wording of the prompts")
    parser.add_argument("--go", action="store_true", help="make the paid calls")
    parser.add_argument("--first", type=int, help="with plan or answers: only this many prompts per task")
    parser.add_argument("--only", help="with answers: just these models, separated by commas")
    parser.add_argument("--budget", type=float, help="with compare: dollars per 1,000 prompts")
    parser.add_argument("--within", type=float, help="with compare: points of quality you would give up")
    parser.add_argument("--against", help="with --within: the model to measure from, GPT-5 unless you say")
    args = parser.parse_args()
    if (args.first is not None and args.first < 1) or (args.budget is not None and not 0 < args.budget < float("inf")):
        parser.error("--first and --budget must be above 0")
    if args.within is not None and not 0 <= args.within <= 100:
        parser.error("--within must be from 0 to 100")
    if args.step == "publish":
        return publish()
    preset = Preset(args.preset, neat=args.neat)
    only = args.only.split(",") if args.only else None
    if only and not set(only) <= set(preset.models):
        parser.error(f"--only must be from: {', '.join(preset.models)}")
    if args.against and args.against not in preset.models:
        parser.error(f"--against must be one of: {', '.join(preset.models)}")
    try:
        if args.step in ("answers", "judge", "labels"):
            if not args.go:
                plan(preset, args.first)
                return print("Nothing was sent. Add --go to make the calls.")
            if args.step == "answers":
                check(preset)
                return collect_answers(preset, read_key(), first=args.first, only=only)
            return {"judge": run_judge, "labels": run_labels}[args.step](preset, read_key())
        if args.step == "plan":
            return plan(preset, args.first)
        if args.step == "compare":
            return compare(preset, args.budget, args.within, args.against) and None
        {"check": check, "status": status, "human": human}[args.step](preset)
    except (BadKey, BudgetExceeded, sandbox.SandboxProblem) as stop:
        raise SystemExit(str(stop))


if __name__ == "__main__":
    main()
