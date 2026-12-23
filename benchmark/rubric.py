"""Turn a judge's marks into one score. The judge never does the maths."""

# A full fail costs three times as much as a mediocre mark (1.5 against 0.5).
POINTS = {"good": 1.0, "mediocre": 0.5, "fail": -0.5}


def rubric_score(weights, marks):
    """Weighted points earned, divided by the total weight. Never below 0.

    weights: {item: 0 to 3}, fixed before any answer is read
    marks:   {item: "good", "mediocre" or "fail"}, one for every item
    """
    if set(weights) != set(marks):
        raise ValueError(f"Marks and weights differ: {sorted(set(weights) ^ set(marks))}")
    if any(type(w) is not int or not 0 <= w <= 3 for w in weights.values()):
        raise ValueError("Weights must be whole numbers from 0 to 3")
    if any(m not in POINTS for m in marks.values()):
        raise ValueError(f"Marks must be one of {list(POINTS)}")
    total = sum(weights.values())
    if total == 0:
        raise ValueError("At least one item must matter")
    return max(0.0, sum(w * POINTS[marks[item]] for item, w in weights.items()) / total)
