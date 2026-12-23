"""Offline demo. Request records contain metadata, not actual prompts."""
import json
from pathlib import Path
from .router import compile_settings, route

def main():
    root = Path(__file__).resolve().parents[1]
    policy = json.loads((root/"config/policy.json").read_text())
    models = json.loads((root/"config/models.json").read_text())["models"]
    requests = json.loads((root/"examples/requests.json").read_text())
    for r in requests:
        s = compile_settings(policy["organization"], policy["projects"][r["project"]], r)
        decisions = {method:route(s, models, method) for method in ("weighted","cheapest","strongest")}
        print(json.dumps({"request_id":r["id"], "decisions":decisions}))

if __name__ == "__main__":
    main()
