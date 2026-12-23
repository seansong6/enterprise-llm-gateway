"""What would the exam recommend with other models or another budget? Free: it only looks up saved scores.

The saved table holds scores, costs and labels for the choosing prompts. It has no prompt text
and no unseen prompts, so trying many situations can't wear out the final check.
"""
import json
from pathlib import Path

from .routes import average
from .strategies import Table, advise, strategies

SAVED = Path(__file__).resolve().parents[1] / "docs" / "results-exam" / "table.json"


def export(preset, scores, answers, label_sets):
    names = {t: preset.split(t)[0] for t in preset.tasks}
    keep = [n for prompts in names.values() for n in prompts]
    return {
        "preset": preset.settings["name"], "tasks": names, "shares": {t: r.get("share", 1) for t, r in preset.tasks.items()},
        "models": {m: {n: [round(scores[n, m][0], 4), answers[n, m].get("cost")] for n in keep} for m in preset.models},
        "labels": {name: {"by": None if name == "Keywords" else preset.settings["labeller"], "cost": cost, "labels": {n: labels[n] for n in keep}}
                   for name, (labels, cost) in label_sets.items()},
        "settings": {k: preset.settings[k] for k in ("baseline", "route_limit", "strategy_limit")}}


class Saved:
    """Just enough of a preset for the strategy code, limited to some of the models."""
    def __init__(self, data, models):
        self.models, self.settings, self.names = models, data["settings"], data["tasks"]
        self.tasks = {t: {"share": s} for t, s in data["shares"].items()}

    def split(self, task):
        return self.names[task], []


def load(path=SAVED):
    return json.loads(Path(path).read_text())


def what_if(data, models, budget_per_1000=None):
    """models: the ones this company allows. Raises ValueError for anything that makes no sense."""
    if not isinstance(models, list) or not models or not all(isinstance(m, str) and m in data["models"] for m in models):
        raise ValueError("Choose at least one model from the exam.")
    if budget_per_1000 is not None and (isinstance(budget_per_1000, bool) or not isinstance(budget_per_1000, (int, float)) or not 0 < budget_per_1000 < 1e6):
        raise ValueError("The budget must be above 0.")
    models = [m for m in data["models"] if m in models]
    scores = {(n, m): (s, "") for m in models for n, (s, _) in data["models"][m].items()}
    answers = {(n, m): {"cost": c} for m in models for n, (_, c) in data["models"][m].items()}
    # A labelling model reads every prompt too, so it has to be allowed.
    labels = {name: (l["labels"], l["cost"]) for name, l in data["labels"].items() if l["by"] is None or l["by"] in models}
    table = Table(Saved(data, models), scores, answers, 0)
    single = {m: table.play(table.always(m)) for m in models}
    baseline = data["settings"]["baseline"]
    fallback = baseline if baseline in models else max(models, key=lambda m: (single[m]["quality"], m))
    advice = advise(table, labels, fallback, None if budget_per_1000 is None else budget_per_1000 / 1000)
    pick, routes = advice["pick"], advice["routes"]

    def row(name):
        r, usable = advice["plays"][name]
        return {"name": name, "usable": usable, "quality": r["quality"], "tasks": r["tasks"], "cost_per_1000": None if r["cost"] is None else 1000 * r["cost"]}

    use, sent = None, {}
    if pick:
        picks = strategies(table, routes, labels, fallback)[pick][0]
        sent = {m: sum(table.share[t] * average([float(picks[n] == m) for n in names]) for t, names in table.prompts.items()) for m in models}
        only = next((m for m in models if pick == f"Always {m}"), None)
        use = {t: only or routes[t][0] for t in data["tasks"]}
    return {"recommended": pick and row(pick), "use": use, "sent": {m: s for m, s in sent.items() if s}, "unsure_goes_to": fallback, "labels": next((n for n in labels if pick and pick.startswith(n + " + ")), None),
            "strategies": [row(n) for n in advice["plays"]]}
