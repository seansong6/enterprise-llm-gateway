"""Read a preset, and the tasks it uses from the library in tasks/.

Each prompt looks like this. Code tasks have solution and tests, debug adds broken,
judged tasks have key point instead, and tasks with one right answer have answer, usually
with data and a solution that works it out. messy asks the way people really type. Any code
or data is pasted after it, or where it says [code]. prompt is the neat wording, if there is one.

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
NEEDS = {"tests": {"solution", "tests"}, "judge": {"key point"}, "answer": {"answer"}}
ENDINGS = {
    "tests": "\n\nReply with the complete code in one Python code block. Use only the standard library.",
    "answer": "\n\nFinish with one line that starts with ANSWER: and has only the final answer. If the information isn't there, write ANSWER: not stated",
}


def names(root=None):
    return sorted(p.stem for p in (Path(root or ROOT) / "presets").glob("*.json"))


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
    """What one kind of company needs: some tasks from the library, and how common each one is.

    Answers, marks and spending are shared by every preset, so a task is only ever paid for once.
    """
    def __init__(self, name, root=None, out=None, neat=False):
        root = Path(root or ROOT)
        if not re.fullmatch(r"[a-z0-9-]+", name) or not (root / "presets" / f"{name}.json").exists():
            raise ValueError(f"There is no preset called {name}. Choose from: {', '.join(names(root))}")
        chosen = json.loads((root / "presets" / f"{name}.json").read_text())
        self.settings = json.loads((root / "config" / "exam.json").read_text()) | {k: v for k, v in chosen.items() if k != "tasks"}
        self.key, self.name, self.neat = name, chosen["name"] + (" (neat wording)" if neat else ""), neat
        base = Path(out or ROOT / "results" / "exam")
        self.ledger = base / "spending.jsonl"  # everything shares one spending cap
        self.out = base / "neat" if neat else base
        self.reports = self.out / name
        self.models, self.tasks, self.prompts = self.settings["models"], {}, {}
        for task, share in chosen["tasks"].items():
            folder = root / "tasks" / task
            self.tasks[task] = json.loads((folder / "task.json").read_text()) | {"share": share}
            self.prompts[task] = read_prompts((folder / "prompts.md").read_text())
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
            if not rules["share"] > 0:
                raise ValueError(f"{task}: share must be above 0")
            if rules["graded_by"] not in NEEDS:
                raise ValueError(f"{task}: graded_by must be one of {', '.join(NEEDS)}")
            for name, p in self.prompts[task].items():
                missing = {k for k in NEEDS[rules["graded_by"]] | {"messy"} if not p.get(k)}
                if missing:
                    raise ValueError(f"{name} has no {', '.join(sorted(missing))}")
            if len(self.prompts[task]) <= self.settings["prompts_for_choosing"]:
                raise ValueError(f"{task} has no prompts left over for the final check")
        found = [n for p in self.prompts.values() for n in p]
        if len(set(found)) != len(found):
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
        """Exactly what a model is sent. Solutions, tests, answers and key points are never included."""
        return self.said(p) + ENDINGS.get(self.tasks[task]["graded_by"], "")

    def said(self, p):
        """The person's own words, code and data. A labeller sees only this: the added ending would give the task away."""
        if self.neat and "prompt" in p:
            return p["prompt"] + (f"\n\n```python\n{p['broken']}\n```" if "broken" in p else "")
        pasted = re.search(r"```\w*\n(.*?)\n```", p.get("prompt", ""), re.DOTALL)
        code = p.get("broken") or p.get("data") or (pasted.group(1) if pasted else "")
        if "[code]" in p["messy"]:
            return p["messy"].replace("[code]", code)
        return p["messy"] + (f"\n\n{code}" if code else "")

    def fingerprint(self, task):
        """Changes if the task's prompts, tests or checklist change. Models, definitions and keywords may change freely."""
        rules = self.tasks[task]
        parts = [self.neat, self.prompts[task], rules["graded_by"], rules.get("checklist"),
                 self.settings["prompts_for_choosing"], self.settings["max_output_tokens"]]
        return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()

    def freeze(self):
        """Each task is frozen by its first answer. Adding another task changes nothing for the rest."""
        lock = self.out / "frozen.json"
        saved = json.loads(lock.read_text()) if lock.exists() else {"tasks": {}}
        changed = [t for t in self.tasks if saved["tasks"].get(t, self.fingerprint(t)) != self.fingerprint(t)]
        if changed:
            raise SystemExit(f"Changed after answers were collected: {', '.join(changed)}. Undo that, or add the new version as a new task.")
        saved["tasks"] |= {t: self.fingerprint(t) for t in self.tasks}
        self.out.mkdir(parents=True, exist_ok=True)
        lock.write_text(json.dumps(saved, indent=2) + "\n")
