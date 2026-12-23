"""Read a preset: its settings, and its prompts from one Markdown file per task.

Each prompt looks like this. Code tasks have solution and tests, debug adds broken,
and judged tasks have key point instead. messy asks for the same thing the way people
really type. Any code is pasted after it, or where it says [code].

    ## write-01
    ### messy
    ### prompt
    ### solution
    ### tests
"""
import hashlib
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEEDS = {"tests": {"prompt", "solution", "tests"}, "judge": {"prompt", "key point"}}
CODE_ONLY = "\n\nReply with the complete code in one Python code block. Use only the standard library."


def unfence(text):
    found = re.fullmatch(r"```\w*\n(.*?)\n?```", text.strip(), re.DOTALL)
    return found.group(1) if found else text.strip()


def read_prompts(text):
    prompts = {}
    for block in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
        name, _, rest = block.partition("\n")
        parts = re.split(r"^### (.+)$", rest, flags=re.MULTILINE)
        if name.strip() in prompts:
            raise ValueError(f"{name.strip()} appears twice")
        prompts[name.strip()] = {parts[i].strip(): unfence(parts[i + 1]) for i in range(1, len(parts), 2)}
    return prompts


class Preset:
    def __init__(self, name, folder=None, out=None, neat=False):
        self.name, self.neat = name + (" (neat wording)" if neat else ""), neat
        self.folder = Path(folder or ROOT / "presets" / name)
        base = Path(out or ROOT / "results" / "exam" / name)
        self.ledger = base / "spending.jsonl"  # both wordings share one spending cap
        self.out = base / "neat" if neat else base
        self.settings = json.loads((self.folder / "preset.json").read_text())
        self.models, self.tasks = self.settings["models"], self.settings["tasks"]
        self.prompts = {t: read_prompts((self.folder / f"{t}.md").read_text()) for t in self.tasks}
        self.check()

    def check(self):
        if self.settings["baseline"] not in self.models:
            raise ValueError("The baseline must be one of the models")
        if self.settings["labeller"] not in self.models:
            raise ValueError("The labeller must be one of the models")
        if "unsure" in self.tasks:
            raise ValueError("'unsure' is reserved for prompts that fit no task")
        for name, plan in self.settings.get("my_routes", {}).items():
            if set(plan) != set(self.tasks) or not set(plan.values()) <= set(self.models):
                raise ValueError(f"my_routes {name}: give every task one of the models")
        for task, rules in self.tasks.items():
            if not rules.get("share", 1) > 0:
                raise ValueError(f"{task}: share must be above 0")
            if rules["graded_by"] not in NEEDS:
                raise ValueError(f"{task}: graded_by must be tests or judge")
            for name, p in self.prompts[task].items():
                needs = NEEDS[rules["graded_by"]] | (set() if self.neat else {"messy"})
                missing = {k for k in needs if not p.get(k)}
                if missing:
                    raise ValueError(f"{name} has no {', '.join(sorted(missing))}")
            if len(self.prompts[task]) <= self.settings["prompts_for_choosing"]:
                raise ValueError(f"{task} has no prompts left over for the final check")
        names = [n for p in self.prompts.values() for n in p]
        if len(set(names)) != len(names):
            raise ValueError("Two tasks share a prompt name")

    def all(self):
        return [(task, name, p) for task, prompts in self.prompts.items() for name, p in prompts.items()]

    def split(self, task):
        """The same random split every time: (prompts for choosing routes, unseen prompts)."""
        names = sorted(self.prompts[task])
        random.Random(f"exam-v1 {task}").shuffle(names)
        n = self.settings["prompts_for_choosing"]
        return names[:n], names[n:]

    def ask(self, task, p):
        """Exactly what a model is sent. Solutions, tests and key points are never included."""
        return self.said(p) + (CODE_ONLY if self.tasks[task]["graded_by"] == "tests" else "")

    def said(self, p):
        """The person's own words and code. A labeller sees only this: the added code instruction would give the task away."""
        if self.neat:
            return p["prompt"] + (f"\n\n```python\n{p['broken']}\n```" if "broken" in p else "")
        pasted = re.search(r"```\w*\n(.*?)\n```", p["prompt"], re.DOTALL)
        code = p.get("broken") or (pasted.group(1) if pasted else "")
        if "[code]" in p["messy"]:
            return p["messy"].replace("[code]", code)
        return p["messy"] + (f"\n\n{code}" if code else "")

    def fingerprint(self):
        """Changes if any prompt, test or checklist changes. Models, definitions, keywords and shares may change freely."""
        graded = {t: [rules["graded_by"], rules.get("checklist")] for t, rules in self.tasks.items()}
        parts = [self.neat, self.prompts, graded, self.settings["prompts_for_choosing"], self.settings["max_output_tokens"]]
        return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()

    def freeze(self):
        lock, now = self.out / "frozen.json", self.fingerprint()
        if lock.exists():
            if json.loads(lock.read_text())["prompts"] != now:
                raise SystemExit("The prompts, tests or checklist changed after answers were collected. Undo that, or move the results folder away and start again.")
        else:
            self.out.mkdir(parents=True, exist_ok=True)
            lock.write_text(json.dumps({"prompts": now}) + "\n")
