import json
import os

from notecli.config import STORE_PATH


def load(path=STORE_PATH):
    """Return the list of notes, each {"id": int, "text": str, "created": "YYYY-MM-DD"}."""
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return json.load(f)


def save(notes, path=STORE_PATH):
    with open(path, "w") as f:
        json.dump(notes, f, indent=2)


def newest_first(notes):
    """Notes sorted newest first by `created`."""
    return sorted(notes, key=lambda n: n["created"], reverse=True)
