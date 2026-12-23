import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from benchmark import final_test
from benchmark.final_test import evaluate, verdict
from benchmark.scoreboard import load
from benchmark.strategies import MODELS, ROUTES


def scores(average, **tasks):
    return {"quality": average, "tasks": {t: {"quality": q} for t, q in tasks.items()}}


class FinalTestTests(unittest.TestCase):
    def test_rule(self):
        strong = scores(.80, code=.80, knowledge=.80)
        self.assertEqual(verdict(scores(.77, code=.79, knowledge=.75), strong), [])
        self.assertEqual(len(verdict(scores(.769, code=.80, knowledge=.80), strong)), 1)
        self.assertIn("knowledge", verdict(scores(.80, code=.90, knowledge=.74), strong)[0])

    def test_hidden_stays_locked_elsewhere(self):
        with self.assertRaises(PermissionError):
            load("hidden")

    def test_labels_choose_the_model_and_labelling_is_charged(self):
        prompts = [{"question": t, "task": t, "prompt": "x"} for t in ("code", "knowledge", "factual")]
        table = {p["question"]: {m: {"task": p["task"], "score": float(m == ROUTES[p["task"]][0]), "cost": 0.01}
                                 for m in MODELS} for p in prompts}
        good = evaluate(prompts, {t: t for t in table}, table, 0.003)
        self.assertEqual(good["players"]["Our gateway"]["quality"], 1)
        self.assertAlmostEqual(good["players"]["Our gateway"]["cost_per_1000"], 11)
        self.assertAlmostEqual(good["players"]["Always GPT-5"]["cost_per_1000"], 10)
        bad = evaluate(prompts, {"code": "factual", "knowledge": "knowledge", "factual": "factual"}, table, 0)
        self.assertFalse(bad["passed"])

    def test_failed_labels_mean_no_score(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(final_test, "OUT", Path(folder)), \
                patch.object(final_test, "ROOT", Path(folder)), \
                patch.object(final_test, "check_lock"), patch.object(sys, "argv", ["x", "--go"]), \
                patch.object(final_test, "collect", return_value={"a": {"status": "failed", "llm": "unsure"}}), \
                patch.object(final_test, "load") as load_hidden, redirect_stdout(io.StringIO()):
            for name, text in {"data/prompts/hidden.jsonl": '{"question": "a", "task": "code", "prompt": "x"}\n',
                               "config/live_models.json": json.dumps({"models": {final_test.MODEL: {}}})}.items():
                (Path(folder) / name).parent.mkdir(parents=True, exist_ok=True)
                (Path(folder) / name).write_text(text)
            with self.assertRaises(SystemExit):
                final_test.main()
            load_hidden.assert_not_called()
            self.assertFalse((Path(folder) / "result.json").exists())

    def test_changed_setup_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            lock = Path(folder) / "locked.json"
            lock.write_text(json.dumps({"sha256": {"config/routes.json": "different"}}))
            with patch.object(final_test, "LOCK", lock), patch.object(final_test, "fingerprints", return_value={"config/routes.json": "now"}):
                with self.assertRaises(SystemExit):
                    final_test.check_lock()


if __name__ == "__main__":
    unittest.main()
