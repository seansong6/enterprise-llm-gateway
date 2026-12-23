"""What would the exam recommend with other models, another budget or another quality? Free: it only looks up saved scores.

The saved table holds scores, costs and labels for the choosing prompts. It has no prompt text
and no unseen prompts, so trying many situations can't wear out the final check.
"""
import json
from pathlib import Path

from .routes import average
from .strategies import Table, advise, strategies

BUDGETS = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, None]  # dollars per 1,000 prompts, as offered in the app. None: no limit
DROPS = [0, 1, 2, 3, 4, 5, 7, 10, 15, None]  # points of quality to give up
# Tested, but not offered in the app: some companies restrict DeepSeek models. Its scores stay in the saved table. See docs/adr/007.
LEFT_OUT = ("deepseek-v4.1-flash",)
SAVED = Path(__file__).resolve().parents[1] / "docs" / "results-exam" / "table.json"


def start(table, preset):
    return table or {"settings": {k: preset.settings[k] for k in ("baseline", "route_limit", "strategy_limit")}, "tasks": {}, "scores": {m: {} for m in preset.models}, "presets": {}}


def add_waiting(table, preset):
    """A preset that still needs answers: the app lists it, but can't choose it."""
    table = start(table, preset)
    table["presets"][preset.key] = {"name": preset.settings["name"], "about": preset.settings["about"], "ready": False, "shares": {t: r["share"] for t, r in preset.tasks.items()}}
    return table


def add(table, preset, scores, answers, label_sets):
    table = add_waiting(table, preset)
    keep = {t: preset.split(t)[0] for t in preset.tasks}
    table["tasks"] |= keep
    prompts = [n for found in keep.values() for n in found]
    for m in preset.models:
        table["scores"][m] |= {n: [round(scores[n, m][0], 4), answers[n, m].get("cost")] for n in prompts}
    table["presets"][preset.key] |= {"ready": True, "labels": {
        name: {"by": None if name == "Keywords" else preset.settings["labeller"], "cost": cost, "labels": {n: labels[n] for n in prompts}}
        for name, (labels, cost) in label_sets.items()}}
    return table


class Saved:
    """Just enough of a preset for the strategy code, limited to some of the models."""
    def __init__(self, data, chosen, models):
        self.models, self.settings, self.names = models, data["settings"], data["tasks"]
        self.tasks = {t: {"share": s} for t, s in chosen["shares"].items()}

    def split(self, task):
        return self.names[task], []


def load(path=SAVED, everything=False):
    """The saved table, without the models in LEFT_OUT unless everything is asked for."""
    data = json.loads(Path(path).read_text())
    if not everything:
        data["scores"] = {m: s for m, s in data["scores"].items() if m not in LEFT_OUT}
    return data


def number(value, name, low, high):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise ValueError(f"The {name} is not a sensible number.")
    return value


def what_if(data, preset, models, budget_per_1000=None, within=None, against=None):
    """models: the ones this company allows. within: how many points below `against` is still acceptable.

    `against` is only a yardstick, so it doesn't have to be allowed. Raises ValueError for anything that makes no sense.
    """
    chosen = data["presets"].get(preset) if isinstance(preset, str) else None
    if not chosen or not chosen["ready"]:
        raise ValueError("That preset has no exam results yet.")
    if not isinstance(models, list) or not models or not all(isinstance(m, str) and m in data["scores"] for m in models):
        raise ValueError("Choose at least one model from the exam.")
    budget, within = number(budget_per_1000, "budget", 1e-9, 1e6), number(within, "quality", 0, 100)
    against = against or data["settings"]["baseline"]
    if not isinstance(against, str) or against not in data["scores"]:
        raise ValueError("Compare with a model from the exam.")

    everyone = list(data["scores"])
    models = [m for m in everyone if m in models]
    scores = {(n, m): (s, "") for m in everyone for n, (s, _) in data["scores"][m].items()}
    answers = {(n, m): {"cost": c} for m in everyone for n, (_, c) in data["scores"][m].items()}
    # A labelling model reads every prompt too, so it has to be allowed.
    labels = {name: (l["labels"], l["cost"]) for name, l in chosen["labels"].items() if l["by"] is None or l["by"] in models}
    table = Table(Saved(data, chosen, models), scores, answers, 0)
    single = {m: table.play(table.always(m)) for m in everyone}
    floor = None if within is None else single[against]["quality"] - within / 100
    baseline = data["settings"]["baseline"]
    fallback = baseline if baseline in models else max(models, key=lambda m: (single[m]["quality"], m))
    advice = advise(table, labels, fallback, None if budget is None else budget / 1000, floor)
    pick, routes = advice["pick"], advice["routes"]

    def row(name):
        r, usable = advice["plays"][name]
        return {"name": name, "usable": usable, "quality": r["quality"], "tasks": r["tasks"], "cost_per_1000": None if r["cost"] is None else 1000 * r["cost"]}

    use, sent = None, {}
    if pick:
        only = next((m for m in models if pick == f"Always {m}"), None)
        use = {t: only or routes[t][0] for t in table.prompts}
        picks = strategies(table, routes, labels, fallback)[pick][0]
        sent = {m: sum(table.share[t] * average([float(picks[n] == m) for n in names]) for t, names in table.prompts.items()) for m in models}
    return {"recommended": pick and row(pick), "use": use, "sent": {m: s for m, s in sent.items() if s}, "unsure_goes_to": fallback,
            "against": {"model": against, "quality": single[against]["quality"], "cost_per_1000": single[against]["cost"] and 1000 * single[against]["cost"]},
            "floor": floor, "strategies": [row(n) for n in advice["plays"]]}


def planner_data(data):
    """What the page's planner needs. It works out any mix of tasks itself: see app/static/planner.js."""
    ready = {k: p for k, p in data["presets"].items() if p["ready"]}
    return {"baseline": data["settings"]["baseline"], "budgets": BUDGETS, "drops": DROPS, "tasks": data["tasks"], "scores": data["scores"],
            "teams": [{"name": p["name"], "shares": p["shares"]} for k, p in ready.items() if k != "all"],
            "label_sets": [{"tasks": list(p["shares"]), "labels": p["labels"]} for p in ready.values()]}
