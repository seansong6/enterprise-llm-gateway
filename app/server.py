"""The local app: try a prompt, change the rules, ask "what if", and see the results.

Usage: python -m app.server           real answers need an OpenRouter key in .env
       python -m app.server --demo    made-up answers, no key, nothing leaves this computer

Runs on this computer only. Prompts and answers are never saved.
"""
import argparse
import json
import os
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from exam import whatif
from gateway.ask import LIVE_CAP, ask_live, decide, read
from gateway.labeller import label
from gateway.llm_labeller import MODEL as LABEL_MODEL, llm_label
from gateway.openrouter import BadKey, Budget, BudgetExceeded, read_key

ROOT = Path(__file__).resolve().parents[1]
STATIC = Path(__file__).with_name("static")
FILES = {"/": ("index.html", "text/html"), "/tokens.css": ("tokens.css", "text/css"), "/app.css": ("app.css", "text/css"),
         "/app.js": ("app.js", "text/javascript")}  # nothing else on this computer is served
RESULTS = ROOT / "docs" / "results-v1" / "final-result.json"
PUBLISHED = ROOT / "docs" / "published"  # other people's results: shown with their source, never used in a recommendation
MAX_BODY = 200_000
POLICY = "live_policy.json"


def default_rules():
    routes = read("routes.json")["routes"]
    return {"enabled": list(read("model_profiles.json")["models"]), "routes": routes}


def check_rules(rules):
    """Every label must list every model once. Raises ValueError otherwise."""
    start = default_rules()
    models = set(start["enabled"])
    if not isinstance(rules, dict) or not isinstance(rules.get("enabled"), list) or not isinstance(rules.get("routes"), dict):
        raise ValueError("The rules are incomplete.")
    enabled, routes = rules["enabled"], rules["routes"]
    if not all(isinstance(m, str) and m in models for m in enabled) or len(set(enabled)) != len(enabled):
        raise ValueError("Unknown or repeated model.")
    if set(routes) != set(start["routes"]):
        raise ValueError("Every label needs a model order.")
    for order in routes.values():
        if not isinstance(order, list) or not all(isinstance(m, str) for m in order) or sorted(order) != sorted(models):
            raise ValueError("Each order must list every model once.")
    return {"enabled": enabled, "routes": routes}


def demo_send(body, key):
    """Stands in for OpenRouter. Never contacts anything."""
    prompt = body["messages"][0]["content"]
    labelling = "<prompt>" in prompt and body.get("max_tokens") == 10
    text = label(prompt.split("<prompt>")[1].split("</prompt>")[0])[0] if labelling else (
        f"Demo answer. No model was called.\n\nIn real use, {body['model']} would answer here.")
    return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}], "usage": {"cost": 0.0}}


class App:
    """What the pages can do, kept apart from the web server so it can be tested."""
    def __init__(self, folder, demo=False, send=None):
        self.folder, self.demo = Path(folder), demo
        self.extra = {"send": send or demo_send} if (demo or send) else {}
        self.budget = Budget(self.folder / "spending.jsonl", LIVE_CAP)
        self.rules_file = self.folder / "rules.json"

    def key(self):
        return "demo" if self.extra else read_key()

    def rules(self):
        return check_rules(json.loads(self.rules_file.read_text())) if self.rules_file.exists() else default_rules()

    def state(self, _=None):
        return {"rules": self.rules(), "default_rules": default_rules(), "demo": self.demo,
                "profiles": read("model_profiles.json")["models"], "label_model": LABEL_MODEL, **self.money()}

    def results(self, _=None):
        return json.loads(RESULTS.read_text())

    def exam(self, _=None):
        data = whatif.load()
        return {"models": list(data["scores"]), "baseline": data["settings"]["baseline"],
                "presets": [{"id": k, **{x: p[x] for x in ("name", "about", "ready", "shares")}} for k, p in sorted(data["presets"].items(), key=lambda kp: not kp[1]["ready"])],
                "published": [{"id": p.stem, **json.loads(p.read_text())} for p in sorted(PUBLISHED.glob("*.json"))],
                "prompts_each": {t: len(n) for t, n in data["tasks"].items()}}

    def what_if(self, data):
        """Free: looks up saved exam scores. Nothing is sent."""
        return whatif.what_if(whatif.load(), data.get("preset"), data.get("models"), data.get("budget"), data.get("within"), data.get("against"))

    def money(self):
        return {"spent": self.budget.spent, "cap": self.budget.cap}

    def save_rules(self, data):
        rules = check_rules(data)
        self.folder.mkdir(parents=True, exist_ok=True)
        draft = self.rules_file.with_suffix(".tmp")
        draft.write_text(json.dumps(rules, indent=2) + "\n")
        os.replace(draft, self.rules_file)
        return {"rules": rules}

    def options(self, data):
        prompt = data.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Type a prompt first.")
        return prompt, "restricted" if data.get("restricted") else None, data.get("max_cost")

    def route(self, data):
        """Show where a prompt would go. Only the Qwen3 labeller option sends anything."""
        prompt, data_class, max_cost = self.options(data)
        failed = []

        def smart(text):
            spec = read("live_models.json")["models"][LABEL_MODEL]
            name, result = llm_label(text, spec, self.budget, self.key(), **self.extra)
            if result["status"] == "failed":
                failed.append(result.get("error", "empty reply"))
            return name

        d = decide(prompt, data_class, max_cost, POLICY, smart if data.get("labeller") == "llm" else None,
                   self.rules(), data.get("label"))
        return {"decision": d, "labeller_failed": bool(failed), **self.money()}

    def answer(self, data):
        prompt, data_class, max_cost = self.options(data)
        if not data.get("label"):
            raise ValueError("Show the route first.")
        d, result = ask_live(prompt, self.budget, self.key(), data_class, max_cost, self.rules(), data["label"], **self.extra)
        return {"decision": d, "answer": result, **self.money()}


# The only outside request is for the Manrope font, as on the portfolio. Offline, the page uses a system font.
PAGE_RULES = ("default-src 'none'; script-src 'self'; connect-src 'self'; img-src data:; style-src 'self' https://fonts.googleapis.com; "
              "font-src https://fonts.gstatic.com; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")


def make_handler(app, port):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    actions = {"/api/route": app.route, "/api/answer": app.answer, "/api/rules": app.save_rules, "/api/whatif": app.what_if}
    pages = {"/api/state": app.state, "/api/results": app.results, "/api/exam": app.exam}

    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, body, kind="application/json"):
            body = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            for name, value in {"Content-Type": f"{kind}; charset=utf-8", "Content-Length": str(len(body)),
                                "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY",
                                "Content-Security-Policy": PAGE_RULES, "Referrer-Policy": "no-referrer"}.items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        def from_our_page(self):
            """Other websites open in the same browser must not be able to spend money or change rules."""
            origin = self.headers.get("Origin")
            return self.headers.get("Host") in hosts and (origin is None or origin in {f"http://{h}" for h in hosts})

        def do_GET(self):
            if not self.from_our_page():
                return self.reply(403, {"error": "Not allowed."})
            if self.path in FILES:
                name, kind = FILES[self.path]
                return self.reply(200, (STATIC / name).read_bytes(), kind)
            if self.path in pages:
                return self.run(pages[self.path], None)
            self.reply(404, {"error": "Not found."})

        def do_POST(self):
            if not self.from_our_page() or self.headers.get_content_type() != "application/json":
                return self.reply(403, {"error": "Not allowed."})
            if self.path not in actions:
                return self.reply(404, {"error": "Not found."})
            try:
                size = int(self.headers.get("Content-Length", ""))
                if not 0 < size <= MAX_BODY:
                    return self.reply(413, {"error": "That prompt is too long."})
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict):
                    raise ValueError
            except ValueError:
                return self.reply(400, {"error": "Could not read that request."})
            self.run(actions[self.path], data)

        def run(self, action, data):
            try:
                self.reply(200, action(data))
            except (ValueError, BadKey, BudgetExceeded) as problem:
                self.reply(400, {"error": str(problem)})

        def log_message(self, *args):
            pass  # prompts and addresses stay out of the terminal

    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="made-up answers, no key needed")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    folder = tempfile.mkdtemp() if args.demo else ROOT / "results" / "ask"
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(App(folder, args.demo), args.port))
    print(f"Open http://localhost:{args.port}   (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
