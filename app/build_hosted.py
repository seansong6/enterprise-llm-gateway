"""Build the copy that GitHub Pages hosts: the planner, report, benchmark and results, with no server.

Usage: python -m app.build_hosted FOLDER
"""
import json
import shutil
import sys
from pathlib import Path

from .server import RESULTS, STATIC, App

LOCAL_ONLY = ('<a href="#try">Try it</a>', '<a href="#rules">Rules</a>')


def build(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    saved = {"/api/benchmark": App(folder, demo=True).benchmark(), "/api/results": json.loads(RESULTS.read_text())}
    (folder / "saved.json").write_text(json.dumps(saved, separators=(",", ":")))
    page = (STATIC / "index.html").read_text().replace('<html lang="en">', '<html lang="en" data-hosted>')
    for link in LOCAL_ONLY:
        assert link in page
        page = page.replace(link, "")
    for name in ("tokens.css", "app.css", "app.js"):
        assert f'"/{name}"' in page
        page = page.replace(f'"/{name}"', f'"{name}"')
        shutil.copy(STATIC / name, folder / name)
    page = page.replace("Runs on this computer only. Prompts and answers are never saved.",
                        'Real results, saved from the benchmark. Nothing you choose here is sent anywhere. <a href="https://github.com/seansong6/enterprise-llm-gateway">Code on GitHub</a>')
    shutil.copy(STATIC / "planner.js", folder / "planner.js")  # app.js imports it by a relative path
    (folder / "index.html").write_text(page)


if __name__ == "__main__":
    build(sys.argv[1])
