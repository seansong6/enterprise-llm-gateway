"""The players. Each one gets a question and returns the name of a model.

A question looks like {"id": "code-106", "task": "code"}.
It never contains scores or costs: a player must choose before seeing results.
"""
import json
import random
from pathlib import Path

STRONG = "gpt-5"
MIDDLE = "deepseek-r1-0528"
CHEAP = "qwen3-235b-a22b-2507"
MODELS = [STRONG, MIDDLE, CHEAP]


def random_pick(question):
    """Picks any model. Seeded by the question id, so every run gives the same result."""
    return random.Random(question["id"]).choice(MODELS)


def cheapskate(question):
    """Always picks the cheapest model."""
    return CHEAP


def big_spender(question):
    """Always picks the strongest model."""
    return STRONG


ROUTES = json.loads((Path(__file__).resolve().parents[1] / "config" / "routes.json").read_text())["routes"]


def starting_routes(question):
    """Uses the same routes as the dry run (first choice for each task)."""
    return ROUTES[question["task"]][0]


PLAYERS = {"Random": random_pick, "Cheapskate": cheapskate, "Big Spender": big_spender,
           "Starting routes": starting_routes}
