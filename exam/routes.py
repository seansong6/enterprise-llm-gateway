"""Build routes from scores, then check them on prompts that were not used to choose."""
import random

DRAWS = 2000


def average(values):
    return sum(values) / len(values)


def likely_range(differences, share=0.90, cautious=False):
    """How much the average difference could move with other prompts like these.

    cautious adds one imaginary prompt that the cheaper model gets completely wrong. Without
    it, 20 equal results would look like proof that two models can never differ.
    """
    values = list(differences) + ([-1.0] if cautious else [])
    rng = random.Random("exam-range-v1")
    draws = sorted(average(rng.choices(values, k=len(values))) for _ in range(DRAWS))
    edge = (1 - share) / 2
    return draws[int(edge * DRAWS)], draws[int((1 - edge) * DRAWS) - 1]


def model_costs(answers, prompts, model):
    """Average cost per prompt, or None if any cost is unknown."""
    costs = [answers[p, model].get("cost") for p in prompts]
    return None if None in costs else average(costs)


def choose(scores, costs, limit):
    """The cheapest model that is very unlikely to be more than `limit` worse than the best one.

    scores: {model: [score for each prompt, same order]}, costs: {model: dollars or None}
    """
    def price(m):
        return float("inf") if costs[m] is None else costs[m]
    best = min(scores, key=lambda m: (-average(scores[m]), price(m), m))
    table, close_enough = [], [best]
    for m in scores:
        if m == best:
            verdict, low = "best score", 0.0
        else:
            low, _ = likely_range([a - b for a, b in zip(scores[m], scores[best])], cautious=True)
            gap = average(scores[best]) - average(scores[m])
            if low >= -limit:
                verdict = "close enough"
                close_enough.append(m)
            else:
                verdict = "worse" if gap > limit else "can't tell"
        table.append({"model": m, "score": average(scores[m]), "cost": costs[m], "worst_likely_gap": low, "verdict": verdict})
    first = min(close_enough, key=lambda m: (price(m), -average(scores[m]), m))
    rest = sorted((m for m in scores if m != first), key=lambda m: (-average(scores[m]), price(m), m))
    return [first] + rest, sorted(table, key=lambda r: (-r["score"], r["model"]))


def final_check(new, old, new_cost, old_cost, rules):
    """new and old: {task: [scores on unseen prompts, same order]}. Returns the result and every broken rule."""
    drops = {t: average(old[t]) - average(new[t]) for t in new}
    overall = average(list(drops.values()))
    broken = [f"{t} is {100 * d:.0f} points lower (limit {100 * rules['task_drop']:.0f})" for t, d in drops.items() if d > rules["task_drop"] + 1e-9]
    if overall > rules["average_drop"] + 1e-9:
        broken.append(f"average is {100 * overall:.1f} points lower (limit {100 * rules['average_drop']:.0f})")
    if new_cost is None or old_cost is None:
        broken.append("the cost is unknown")
    elif new_cost >= old_cost and overall >= 0:
        broken.append("it is neither cheaper nor better")
    rng = random.Random("exam-final-v1")
    pairs = [[a - b for a, b in zip(new[t], old[t])] for t in new]
    draws = sorted(average([average(rng.choices(d, k=len(d))) for d in pairs]) for _ in range(DRAWS))
    return {"passed": not broken, "broken_rules": broken, "average_drop": overall, "task_drops": drops,
            "likely_difference": [draws[int(0.05 * DRAWS)], draws[int(0.95 * DRAWS) - 1]]}
