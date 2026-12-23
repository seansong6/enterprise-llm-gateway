import json
import random
import shutil
import subprocess
import unittest
from pathlib import Path

from exam import whatif
from exam.labeller import UNSURE

PLANNER = Path(__file__).resolve().parents[1] / "app" / "static" / "planner.js"
RUN = """
import {planFor} from %s;
let text = ''; for await (const part of process.stdin) text += part;
const {data, asks} = JSON.parse(text);
console.log(JSON.stringify(asks.map(a => { const r = planFor(data, a); return r && {best: r.best && {cost: r.best.cost, quality: r.best.quality, kind: r.best.kind}, unsure: r.unsure}; })));
"""


def in_python(table, ask):
    """The same question, answered by the engine behind the report."""
    mix = {t: s for t, s in ask["mix"].items() if s}
    key = min((k for k, p in table["presets"].items() if p["ready"] and set(mix) <= set(p["shares"])), key=lambda k: len(table["presets"][k]["shares"]))
    chosen = table["presets"][key]
    labels = {n: l | {"labels": {p: x if x in mix else UNSURE for p, x in l["labels"].items()}} for n, l in chosen["labels"].items()}
    shares = {t: mix[t] for t in table["tasks"] if t in mix}
    data = table | {"presets": {"mix": chosen | {"shares": shares, "labels": labels}}}
    return whatif.what_if(data, "mix", ask["models"], ask["budget"], ask["within"], ask["against"])


@unittest.skipUnless(shutil.which("node"), "needs Node to run the page's planner")
class PlannerTests(unittest.TestCase):
    """The page works plans out in JavaScript. They must match the Python engine."""
    @classmethod
    def setUpClass(cls):
        cls.table = whatif.load()

    def plans(self, asks):
        sent = json.dumps({"data": whatif.planner_data(self.table), "asks": asks})
        done = subprocess.run(["node", "--input-type=module", "-e", RUN % json.dumps(PLANNER.as_uri())], input=sent, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_any_mix_matches_the_python_engine(self):
        rng, tasks, models = random.Random(2), list(self.table["tasks"]), list(self.table["scores"])
        asks = []
        while len(asks) < 300:
            ask = {"mix": {t: rng.randint(1, 3) for t in rng.sample(tasks, rng.randint(1, 6))}, "models": rng.sample(models, rng.randint(1, 3)),
                   "budget": rng.choice(whatif.BUDGETS), "within": rng.choice(whatif.DROPS), "against": rng.choice(models)}
            if ask["budget"] is not None or ask["within"] is not None:  # with no limits the two have different rules
                asks.append(ask)
        found = 0
        for ask, page in zip(asks, self.plans(asks)):
            engine = in_python(self.table, ask)["recommended"]
            self.assertEqual(page["best"] is None, engine is None, ask)
            if engine:
                found += 1
                self.assertAlmostEqual(page["best"]["quality"], engine["quality"], places=8, msg=ask)
                self.assertAlmostEqual(1000 * page["best"]["cost"], engine["cost_per_1000"], places=6, msg=ask)
                self.assertEqual(page["best"]["kind"] == "single", engine["name"].startswith("Always "), ask)
        self.assertGreater(found, 100)

    def test_no_limits_gives_the_best_score(self):
        ask = {"mix": {"write": 1, "debug": 1, "explain": 1}, "models": list(self.table["scores"]), "budget": None, "within": None, "against": "gpt-5"}
        free, limited = self.plans([ask, ask | {"within": 5}])
        self.assertGreater(free["best"]["quality"], limited["best"]["quality"])

    def test_nothing_chosen_gives_no_plan(self):
        ask = {"mix": {}, "models": ["gpt-5"], "budget": None, "within": 2, "against": "gpt-5"}
        self.assertEqual(self.plans([ask, ask | {"mix": {"write": 1}, "models": []}]), [None, None])


if __name__ == "__main__":
    unittest.main()
