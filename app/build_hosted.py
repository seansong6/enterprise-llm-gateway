"""Build the copy that GitHub Pages hosts: What if, Design and Results, with no server.

Usage: python -m app.build_hosted FOLDER

Every answer the What if page can show is worked out here by the same code the local app uses.
"""
import itertools
import json
import shutil
import sys
from pathlib import Path

from exam import whatif

from .server import RESULTS, STATIC, App

LOCAL_ONLY = ('<a href="#try">Try it</a>', '<a href="#rules">Rules</a>')


def answers(data):
    models, out = list(data["scores"]), {}
    drops = [d for d in whatif.DROPS if d is not None]
    for name, preset in data["presets"].items():
        if not preset["ready"]:
            continue
        found, against = {}, [whatif.what_if(data, name, models, None, 0, m)["against"] for m in models]
        for size in range(1, len(models) + 1):
            for some in itertools.combinations(range(len(models)), size):
                allowed, bodies, index = [models[i] for i in some], [], []
                for budget in whatif.BUDGETS:
                    row = []
                    for within, yard in [(None, None)] + [(d, m) for m in models for d in drops]:
                        body = whatif.what_if(data, name, allowed, budget, within, yard)
                        body = {k: v for k, v in body.items() if k not in ("against", "floor")}
                        if body not in bodies:
                            bodies.append(body)
                        row.append(bodies.index(body))
                    index.append(row)
                found[sum(2 ** i for i in some)] = {"bodies": bodies, "index": index}
        out[name] = {"against": against, "answers": found}
    return out


def build(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    data = whatif.load()
    saved = {"/api/exam": App(folder, demo=True).exam(), "/api/results": json.loads(RESULTS.read_text()), "whatif": answers(data)}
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
                        'Real results, saved from the exam. Nothing you choose here is sent anywhere. <a href="https://github.com/seansong6/enterprise-llm-gateway">Code on GitHub</a>')
    (folder / "index.html").write_text(page)


if __name__ == "__main__":
    build(sys.argv[1])
