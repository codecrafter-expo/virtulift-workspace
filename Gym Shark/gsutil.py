import json
import os

LONG_PREFIX = "\\\\?\\"


def lp(path):
    """Long-path-safe absolute path on Windows (workspace paths exceed MAX_PATH)."""
    path = os.path.abspath(path)
    if os.name == "nt" and not path.startswith(LONG_PREFIX):
        path = LONG_PREFIX + path
    return path


def load_json(path):
    with open(lp(path), encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data, indent=None):
    path = lp(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)
