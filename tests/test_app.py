import http.client
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from app.server import App, check_rules, default_rules, make_handler


def reply(text, cost=0.001):
    return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}], "usage": {"cost": cost}}


class AppTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup)
        self.folder, self.sent, self.replies = folder.name, [], []
        self.app = App(self.folder, send=self.send)

    def send(self, body, key):
        self.sent.append(body["model"]); return self.replies.pop(0)

    def turn_off(self, *models):
        rules = default_rules(); rules["enabled"] = [m for m in rules["enabled"] if m not in models]
        self.app.save_rules(rules)

    def test_keyword_route_sends_nothing(self):
        d = self.app.route({"prompt": "Fix this Python function"})["decision"]
        self.assertEqual((d["label"], d["chosen"], self.sent), ("code", "gpt-5", []))

    def test_answer_uses_the_label_on_screen(self):
        self.replies = [reply("hi")]
        body = self.app.answer({"prompt": "anything", "label": "factual"})
        self.assertEqual((body["answer"]["text"], len(self.sent)), ("hi", 1))
        self.assertIn("qwen", self.sent[0])

    def test_turned_off_model_is_skipped_and_never_called(self):
        self.turn_off("gpt-5"); self.replies = [reply("hi")]
        body = self.app.answer({"prompt": "Fix this", "label": "code"})
        self.assertEqual(body["decision"]["chosen"], "deepseek-r1-0528")
        self.assertEqual(self.sent, ["deepseek/deepseek-r1-0528"])

    def test_turned_off_labeller_does_not_see_the_prompt(self):
        self.turn_off("qwen3-235b-a22b-2507")
        self.app.route({"prompt": "Fix this Python function", "labeller": "llm"})
        self.assertEqual(self.sent, [])

    def test_restricted_or_private_is_never_sent(self):
        for data in ({"prompt": "What is our plan?", "restricted": True}, {"prompt": "Should I email jo@example.com?"}):
            self.app.route(data | {"labeller": "llm"})
            self.assertIsNone(self.app.answer(data | {"label": "code"})["decision"]["chosen"])
        self.assertEqual(self.sent, [])

    def test_failed_labelling_is_reported(self):
        self.replies = [{"error": {"code": 429}, "not_run": True}]
        body = self.app.route({"prompt": "hello", "labeller": "llm"})
        self.assertTrue(body["labeller_failed"]); self.assertEqual(body["decision"]["label"], "unsure")

    def test_new_order_is_used_and_kept(self):
        rules = default_rules(); rules["routes"]["code"].reverse(); self.app.save_rules(rules)
        self.assertEqual(App(self.folder, send=self.send).route({"prompt": "Fix this Python function"})["decision"]["chosen"], "qwen3-235b-a22b-2507")
        self.assertEqual(default_rules()["routes"]["code"][0], "gpt-5")

    def test_bad_rules_are_refused(self):
        good = default_rules()
        for bad in ({}, good | {"enabled": ["other"]}, good | {"routes": {}}, good | {"routes": good["routes"] | {"code": ["gpt-5"]}},
                    good | {"routes": good["routes"] | {"code": [1, 2, 3]}}, good | {"enabled": [["gpt-5"]]}):
            with self.assertRaises(ValueError): check_rules(bad)

    def test_what_if_sends_nothing(self):
        everything = self.app.exam()
        self.assertIn("software", [p["id"] for p in everything["presets"] if p["ready"]])
        self.assertIsNotNone(self.app.what_if({"preset": "software", "models": ["gpt-5"], "within": 5})["recommended"])
        for data in ({}, {"preset": "software", "models": ["gpt-5"], "budget": -1}, {"preset": "software", "models": "gpt-5"}, {"preset": "software", "models": ["gpt-5"], "within": "5"}):
            with self.assertRaises(ValueError): self.app.what_if(data)
        self.assertEqual(self.sent, [])

    def test_published_results_have_a_source_and_stay_out_of_recommendations(self):
        exam = self.app.exam()
        ours = {p["id"] for p in exam["presets"]}
        for p in exam["published"]:
            self.assertTrue(p["source"]["url"].startswith("https://") and p["source"]["licence"] and p["warning"])
            self.assertTrue(all(len(r) == len(p["columns"]) and all(0 <= v <= 100 for v in r[1:]) for r in p["rows"]))
            self.assertNotIn(p["id"], ours)
            with self.assertRaises(ValueError):
                self.app.what_if({"preset": p["id"], "models": ["gpt-5"]})

    def test_bad_input_is_refused(self):
        for data in ({"prompt": " "}, {"prompt": 5}, {"prompt": "x", "label": "poem"}, {"prompt": "x", "max_cost": -1}, {"prompt": "x", "max_cost": "1"}):
            with self.assertRaises(ValueError): self.app.route(data)


class WebTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), None)
        self.port = self.server.server_address[1]
        self.server.RequestHandlerClass = make_handler(App(folder.name, demo=True), self.port)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close); self.addCleanup(self.server.shutdown)

    def post(self, body='{"prompt": "hi"}', **headers):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5); self.addCleanup(c.close)
        c.request("POST", "/api/route", body, {"Content-Type": "application/json"} | {k.replace("_", "-"): v for k, v in headers.items()})
        r = c.getresponse(); return r.status, json.loads(r.read())

    def test_our_page_works(self):
        self.assertEqual(self.post(Origin=f"http://localhost:{self.port}")[0], 200)

    def get(self, path, **headers):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5); self.addCleanup(c.close)
        c.request("GET", path, headers=headers); r = c.getresponse()
        return r.status, r.getheader("Content-Type"), r.read()

    def test_pages_and_results_are_served(self):
        for path, kind in (("/", "text/html"), ("/tokens.css", "text/css"), ("/app.css", "text/css"), ("/app.js", "text/javascript")):
            status, sent, body = self.get(path)
            self.assertEqual((status, sent.split(";")[0], bool(body)), (200, kind, True))
        self.assertIn("Our gateway", json.loads(self.get("/api/results")[2])["players"])

    def test_no_other_file_is_served(self):
        for path in ("/.env", "/../.env", "/static/../../.env", "/server.py", "/app.js/../server.py", "/%2e%2e/.env"):
            self.assertEqual(self.get(path)[0], 404)
        self.assertEqual(self.get("/", Host="evil.example")[0], 403)

    def test_other_websites_are_refused(self):
        self.assertEqual(self.post(Origin="https://evil.example")[0], 403)
        self.assertEqual(self.post(Host="evil.example")[0], 403)
        self.assertEqual(self.post(Content_Type="text/plain")[0], 403)

    def test_broken_request(self):
        self.assertEqual(self.post("[1]")[0], 400)
        self.assertEqual(self.post("nope")[0], 400)


if __name__ == "__main__":
    unittest.main()
