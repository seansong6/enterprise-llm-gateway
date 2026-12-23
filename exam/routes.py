"""Build routes from scores, then check them on prompts that were not used to choose."""
import random
from functools import lru_cache

DRAWS = 2000


def average(values):
    return sum(values) / len(values)


def likely_range(differences, share=0.90, cautious=False):
    """How much the average difference could move with other prompts like these.

    cautious adds one imaginary prompt that the cheaper model gets completely wrong. Without
    it, 20 equal results would look like proof that two models can never differ.
    """
    return _likely_range(tuple(differences) + ((-1.0,) if cautious else ()), share)


@lru_cache(maxsize=None)
def _likely_range(values, share):
    rng = random.Random("exam-range-v1")
    draws = sorted(average(rng.choices(values, k=len(values))) for _ in range(DRAWS))
    edge = (1 - share) / 2
    return draws[int(edge * DRAWS)], draws[int((1 - edge) * DRAWS) - 1]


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


def cheapest_close_enough(scores, costs, weights, limit):
    """Like choose, for whole strategies. weights: how much each prompt counts, adding up to 1.

    Differences are grouped by prompt, and one imaginary bad prompt is added as in choose.
    """
    def quality(n):
        return sum(w * s for w, s in zip(weights, scores[n]))
    best = min(scores, key=lambda n: (-round(quality(n), 9), costs[n], n))
    count, close = len(weights), []
    for n in scores:
        gaps = [w * count * (a - b) for w, a, b in zip(weights, scores[n], scores[best])]
        if n == best or likely_range(gaps, cautious=True)[0] >= -limit:
            close.append(n)
    return min(close, key=lambda n: (costs[n], -quality(n), n))


def final_check(new, old, new_cost, old_cost, rules, share=None, budget=None):
    """new and old: {task: [scores on unseen prompts, same order]}. Returns the result and every broken rule."""
    share = share or {t: 1 / len(new) for t in new}
    drops = {t: average(old[t]) - average(new[t]) for t in new}
    overall = sum(share[t] * d for t, d in drops.items())
    broken = [f"{t} is {100 * d:.0f} points lower (limit {100 * rules['task_drop']:.0f})" for t, d in drops.items() if d > rules["task_drop"] + 1e-9]
    if overall > rules["average_drop"] + 1e-9:
        broken.append(f"average is {100 * overall:.1f} points lower (limit {100 * rules['average_drop']:.0f})")
    if new_cost is None or old_cost is None:
        broken.append("the cost is unknown")
    elif new_cost >= old_cost and overall >= 0:
        broken.append("it is neither cheaper nor better")
    if budget is not None and new_cost is not None and new_cost > budget + 1e-12:
        broken.append("it went over the budget")
    rng = random.Random("exam-final-v1")
    pairs = {t: [a - b for a, b in zip(new[t], old[t])] for t in new}
    draws = sorted(sum(share[t] * average(rng.choices(d, k=len(d))) for t, d in pairs.items()) for _ in range(DRAWS))
    return {"passed": not broken, "broken_rules": broken, "average_drop": overall, "task_drops": drops,
            "likely_difference": [draws[int(0.05 * DRAWS)], draws[int(0.95 * DRAWS) - 1]]}
