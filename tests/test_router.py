import json, unittest
from pathlib import Path
from gateway.router import compile_settings, route

ROOT=Path(__file__).resolve().parents[1]
POLICY=json.loads((ROOT/"config/policy.json").read_text())
MODELS=json.loads((ROOT/"config/models.json").read_text())["models"]
REQUESTS=json.loads((ROOT/"examples/requests.json").read_text())

class RouterTests(unittest.TestCase):
    def settings(self, i, **overrides):
        r=REQUESTS[i] | overrides
        return compile_settings(POLICY["organization"],POLICY["projects"][r["project"]],r)
    def test_confidential_cannot_downgrade(self):
        s=self.settings(0,data_class="public")
        self.assertEqual(s.data_class,"restricted")
        self.assertEqual(route(s,MODELS)["selected_model"],"private-local")
    def test_budget_cannot_expand(self):
        self.assertEqual(self.settings(3,max_cost=500).max_cost,.015)
    def test_no_model_fails_closed(self):
        self.assertIsNone(route(self.settings(5),MODELS)["selected_model"])
    def test_tools_required(self):
        r=route(self.settings(4),MODELS)
        c=next(x for x in r["candidates"] if x["model"]=="fast-hosted")
        self.assertIn("capability",c["reasons"])
    def test_no_profile_excludes(self):
        m=[dict(MODELS[0],quality_by_task={})]
        self.assertIn("missing_profile",route(self.settings(3),m)["candidates"][0]["reasons"])
    def test_no_privileged_override(self):
        s=self.settings(0,allowed_models=["strong-hosted"])
        self.assertEqual(s.allowed_models,("private-local",))
    def test_invalid_budget(self):
        with self.assertRaises(ValueError): self.settings(3,max_cost=-1)
    def test_all_baselines_respect_policy(self):
        for strategy in ("weighted","cheapest","strongest"):
            self.assertEqual(route(self.settings(0),MODELS,strategy)["selected_model"],"private-local")
    def test_token_reservation(self):
        self.assertIsNone(route(self.settings(0,max_output_tokens=3000),MODELS)["selected_model"])
    def test_unknown_data_class(self):
        with self.assertRaises(ValueError): self.settings(0,data_class="secret-ish")

if __name__=="__main__":
    unittest.main()
