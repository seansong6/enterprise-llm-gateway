"""Compare whole routing strategies by looking up answers that are already paid for.

A strategy is a choice of model for every prompt, plus what it costs to make that choice.
"""
from .labeller import UNSURE, keyword_label
from .routes import average, cheapest_close_enough, choose, likely_range

FITS_LIMIT = 1e-12


def shares(preset):
    """How common each task is at this company. Equal unless the preset says otherwise."""
    raw = {t: rules.get("share", 1) for t, rules in preset.tasks.items()}
    return {t: v / sum(raw.values()) for t, v in raw.items()}


def best_within_budget(options, budget):
    """options: {task: {model: (quality, cost)}}, already multiplied by each task's share.

    Returns the best {task: model} whose total cost fits, or None. It looks at every
    combination, dropping any that another one beats on both quality and cost.
    """
    kept = [(0.0, 0.0, {})]
    for task, models in options.items():
        combined = [(cost + c, quality + q, {**picks, task: m}) for cost, quality, picks in kept
                    for m, (q, c) in models.items() if c is not None and cost + c <= budget + FITS_LIMIT]
        kept, best = [], -1.0
        for row in sorted(combined, key=lambda r: (r[0], -r[1])):
            if row[1] > best + 1e-12:
                kept.append(row)
                best = row[1]
    return max(kept, key=lambda r: (r[1], -r[0]))[2] if kept else None


class Table:
    """Scores and costs for one group of prompts."""
    def __init__(self, preset, scores, answers, which):
        self.preset, self.scores, self.answers, self.share = preset, scores, answers, shares(preset)
        self.prompts = {t: preset.split(t)[which] for t in preset.tasks}

    def task_scores(self, task, model):
        return [self.scores[p, model][0] for p in self.prompts[task]]

    def task_cost(self, task, model):
        costs = [self.answers[p, model].get("cost") for p in self.prompts[task]]
        return None if None in costs else average(costs)

    def play(self, picks, extra_cost=0.0):
        """picks: {prompt: model}. extra_cost: dollars per prompt spent on choosing."""
        per_task, cost = {}, extra_cost
        for task, prompts in self.prompts.items():
            per_task[task] = [self.scores[p, picks[p]][0] for p in prompts]
            costs = [self.answers[p, picks[p]].get("cost") for p in prompts]
            cost = None if cost is None or None in costs else cost + self.share[task] * average(costs)
        return {"scores": per_task, "tasks": {t: average(v) for t, v in per_task.items()},
                "quality": sum(self.share[t] * average(v) for t, v in per_task.items()), "cost": cost}

    def always(self, model):
        return {p: model for prompts in self.prompts.values() for p in prompts}

    def by_label(self, labels, routes, fallback):
        return {p: routes[labels[p]][0] if labels[p] != UNSURE else fallback for prompts in self.prompts.values() for p in prompts}


def exam_routes(table, models, limit, budget):
    """{task: [first choice, fallbacks...]} and the reasons, from the choosing prompts only."""
    routes, reasons = {}, {}
    for task in table.prompts:
        routes[task], reasons[task] = choose({m: table.task_scores(task, m) for m in models},
                                             {m: table.task_cost(task, m) for m in models}, limit)
    if budget is not None:
        options = {t: {m: (table.share[t] * average(table.task_scores(t, m)),
                           None if table.task_cost(t, m) is None else table.share[t] * table.task_cost(t, m)) for m in models} for t in table.prompts}
        picks = best_within_budget(options, budget)
        if picks is None:
            return None, reasons
        for task, first in picks.items():
            rest = sorted((m for m in models if m != first), key=lambda m: -average(table.task_scores(task, m)))
            routes[task] = [first] + rest
    return routes, reasons


def strategies(table, routes, label_sets, fallback):
    """{name: (picks, dollars per prompt for labelling, can it be used for real?)}

    label_sets: {name: ({prompt: label}, dollars per prompt)}
    """
    preset = table.preset
    out = {f"Always {m}": (table.always(m), 0.0, True) for m in preset.models}
    plans = {"exam routes": routes} if routes else {}
    plans |= {name: {t: [m] for t, m in plan.items()} for name, plan in preset.settings.get("my_routes", {}).items()}
    truth = {p: t for t, prompts in table.prompts.items() for p in prompts}
    for plan_name, plan in plans.items():
        for label_name, (labels, cost) in label_sets.items():
            out[f"{label_name} + {plan_name}"] = (table.by_label(labels, plan, fallback), cost, True)
        out[f"Perfect labels + {plan_name}"] = (table.by_label(truth, plan, fallback), 0.0, False)
    out["Perfect pick"] = ({p: min(preset.models, key=lambda m: (-table.scores[p, m][0], _price(table.answers[p, m]), m))
                            for p in truth}, 0.0, False)
    return out


def _price(answer):
    return float("inf") if answer.get("cost") is None else answer["cost"]


def keyword_labels(preset):
    return {name: keyword_label(preset.said(p), preset.tasks) for _, name, p in preset.all()}


def recommend(results, table, limit, budget):
    """The strategy to test on unseen prompts. results: {name: (played, usable)}.

    With a budget: the best quality that fits it. Without one: the cheapest that is very
    unlikely to be more than `limit` worse than the best strategy.
    """
    usable = {n: r for n, (r, ok) in results.items() if ok and r["cost"] is not None}
    if budget is not None:
        fits = {n: r for n, r in usable.items() if r["cost"] <= budget + FITS_LIMIT}
        return min(fits, key=lambda n: (-round(fits[n]["quality"], 9), fits[n]["cost"], n)) if fits else None
    if not usable:
        return None
    order = list(table.prompts)
    flat = {n: [s for t in order for s in r["scores"][t]] for n, r in usable.items()}
    weights = [table.share[t] / len(table.prompts[t]) for t in order for _ in table.prompts[t]]
    return cheapest_close_enough(flat, {n: r["cost"] for n, r in usable.items()}, weights, limit)
