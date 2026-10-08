"""Shared helpers for the Halara -> Matrixify pipeline.

Stdlib only. UTF-8 everywhere. Import this first in every script.
"""
import sys
import os
import io
import json
import re
import logging
from pathlib import Path

# --- Force UTF-8 on stdout/stderr (Windows console defaults to cp1252) -------
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

import shutil

# --- Project paths -----------------------------------------------------------
ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config"           # SHARED across runs (template, field-map, pairing)
SCREENSHOTS = ROOT / "screenshots"  # shared
RUNS = ROOT / "runs"               # each named run = its own data/output/logs
ENV_FILE = ROOT / ".env"
ACTIVE_RUN_FILE = CONFIG / "active_run"   # plaintext: name of the active run


def load_env(path=ENV_FILE):
    """Parse KEY=VALUE lines from .env into os.environ (without overriding
    values already set in the real environment). Ignores blanks/# comments and
    strips surrounding quotes. Safe to call repeatedly."""
    p = Path(path)
    if not p.exists():
        return {}
    loaded = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        loaded[key] = val
        os.environ.setdefault(key, val)   # real env wins over .env
    return loaded


# auto-load on import (so HALARA_RUN / creds from .env are visible below)
load_env()


# --- Run (named attempt) resolution ------------------------------------------
def active_run_name():
    """Active run = env HALARA_RUN > config/active_run file > 'main'."""
    n = os.environ.get("HALARA_RUN", "").strip()
    if n:
        return n
    if ACTIVE_RUN_FILE.exists():
        t = ACTIVE_RUN_FILE.read_text(encoding="utf-8").strip()
        if t:
            return t
    return "main"


def list_runs():
    return sorted(p.name for p in RUNS.iterdir() if p.is_dir()) if RUNS.exists() else []


def set_active_run(name):
    CONFIG.mkdir(parents=True, exist_ok=True)
    ACTIVE_RUN_FILE.write_text(name.strip() + "\n", encoding="utf-8")


def create_run(name, branch_from=None):
    """Create runs/<name>/{data,output,logs}. If branch_from is given, copy that
    run's data/ so you continue from that attempt (output starts empty)."""
    name = name.strip()
    dest = RUNS / name
    if dest.exists():
        raise FileExistsError("run '%s' already exists" % name)
    for sub in ("data", "data/raw", "data/reviews", "output", "logs"):
        (dest / sub).mkdir(parents=True, exist_ok=True)
    if branch_from:
        srcdata = RUNS / branch_from / "data"
        if srcdata.exists():
            shutil.rmtree(dest / "data")
            shutil.copytree(srcdata, dest / "data")
    return dest


RUN = active_run_name()
RUN_DIR = RUNS / RUN
DATA = RUN_DIR / "data"
RAW = DATA / "raw"
REVIEWS = DATA / "reviews"
OUTPUT = RUN_DIR / "output"
LOGS = RUN_DIR / "logs"

SOURCE_TEMPLATE = CONFIG / "source-template.xlsx"
FIELD_MAP = CONFIG / "field-map.yaml"
PAIRING = CONFIG / "pairing.yaml"
COLLECTIONS = CONFIG / "collections.txt"
HALARA_PRODUCTS = DATA / "halara-products.json"
VARIANT_IMAGES = DATA / "variant-images.json"

for d in (CONFIG, DATA, RAW, REVIEWS, SCREENSHOTS, OUTPUT, LOGS):
    d.mkdir(parents=True, exist_ok=True)


def require_env(*keys):
    """Return the requested env values; if any are missing, print a precise
    'add it to .env' prompt and exit. If running in an interactive terminal,
    prompt for the value and offer to append it to .env instead of exiting."""
    missing = [k for k in keys if not os.environ.get(k, "").strip()]
    if missing and sys.stdin.isatty():
        for k in missing:
            try:
                val = input("Enter value for %s (saved to .env): " % k).strip()
            except EOFError:
                val = ""
            if val:
                os.environ[k] = val
                with ENV_FILE.open("a", encoding="utf-8") as fh:
                    fh.write("%s=%s\n" % (k, val))
        missing = [k for k in keys if not os.environ.get(k, "").strip()]
    if missing:
        print("\nMISSING REQUIRED CONFIG: %s" % ", ".join(missing))
        print("Add the following line(s) to %s and re-run:" % ENV_FILE)
        for k in missing:
            print("  %s=<your value>" % k)
        print("(.env is git-ignored; values are read automatically on every run.)")
        sys.exit(2)
    return tuple(os.environ[k].strip() for k in keys)

# Existing 6,299 images were downloaded into the PARENT folder before this
# pipeline was formalized. Resolve the image root to the first that exists so
# we reuse them and never re-download.
_IMG_CANDIDATES = [ROOT / "images", ROOT.parent / "images"]
def images_root():
    for c in _IMG_CANDIDATES:
        if c.exists() and any(c.iterdir()):
            return c
    return ROOT / "images"

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif")


# --- IO helpers --------------------------------------------------------------
def read_json(path, default=None):
    p = Path(path)
    if not p.exists():
        return default
    with p.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, obj):
    import time as _t
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
    # OneDrive may briefly lock the target during sync -> retry the atomic
    # replace a few times before giving up (fixed transient WinError 5 last run).
    for attempt in range(6):
        try:
            tmp.replace(p)
            return
        except PermissionError:
            _t.sleep(0.4 * (attempt + 1))
    tmp.replace(p)  # final attempt; let it raise if still locked


def setup_logger(name):
    LOGS.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    fh = logging.FileHandler(LOGS / f"{name}.log", encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(sh)
    return logger


# --- Minimal YAML reader (stdlib only) ---------------------------------------
# We are constrained to stdlib + openpyxl + playwright (no PyYAML). Our config
# files use a small, well-defined subset of YAML, so a focused parser is enough.
def load_simple_yaml(path):
    """Parse the limited YAML subset used by pairing.yaml.

    Supports: top-level scalars (key: value), nested mappings (one level via
    indentation), block lists of scalars ("- item"), block lists of mappings
    ("- key: value"), inline comments, and quoted strings. Good enough for
    pairing.yaml; field-map.yaml is consumed via load_field_map below.
    """
    text = Path(path).read_text(encoding="utf-8")
    root = {}
    stack = [(-1, root)]  # (indent, container)
    pending_list_key = None

    def coerce(v):
        v = v.strip()
        if not v:
            return None
        if (v[0] == v[-1]) and v[0] in ("'", '"') and len(v) >= 2:
            return v[1:-1]
        low = v.lower()
        if low in ("true", "yes"):
            return True
        if low in ("false", "no"):
            return False
        if low in ("null", "~"):
            return None
        if re.fullmatch(r"-?\d+", v):
            return int(v)
        if re.fullmatch(r"-?\d+\.\d+", v):
            return float(v)
        return v

    for raw in text.splitlines():
        # strip full-line and trailing comments (naive but fine for our files)
        if "#" in raw:
            # don't strip inside quotes; our configs avoid '#' inside values
            raw = raw.split("#", 1)[0]
        if not raw.strip():
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()

        while stack and indent <= stack[-1][0] and len(stack) > 1:
            stack.pop()
        container = stack[-1][1]

        if line.startswith("- "):
            item = line[2:].strip()
            if pending_list_key is not None:
                lst = container.setdefault(pending_list_key, [])
            else:
                lst = container if isinstance(container, list) else None
                if lst is None:
                    continue
            if ":" in item:
                k, _, v = item.partition(":")
                d = {k.strip(): coerce(v)}
                lst.append(d)
            else:
                lst.append(coerce(item))
            continue

        if ":" in line:
            k, _, v = line.partition(":")
            k = k.strip()
            v = v.strip()
            if v == "":
                # could open a nested map or a list
                new_map = {}
                container[k] = new_map
                pending_list_key = k
                stack.append((indent, new_map))
            else:
                container[k] = coerce(v)
                pending_list_key = None
    return root


def _coerce_scalar(v):
    v = v.strip()
    if not v:
        return None
    if (v[0] == v[-1]) and v[0] in ("'", '"') and len(v) >= 2:
        return v[1:-1]
    low = v.lower()
    if low in ("true",):
        return True
    if low in ("false",):
        return False
    if low in ("null", "~", ""):
        return None
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def load_field_map(path=FIELD_MAP):
    """Parse field-map.yaml: a top-level mapping that contains a ``columns:``
    block list of flat mappings (every value quoted or scalar). Returns
    {'classes': {...}, 'columns': [ {name, class, subclass, next_data_path,
    record_key, notes}, ... ], ...}.
    """
    text = Path(path).read_text(encoding="utf-8")
    top = {}
    columns = []
    cur = None
    in_columns = False
    classes = {}
    in_classes = False
    for raw in text.splitlines():
        if raw.strip().startswith("#") or not raw.strip():
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        if indent == 0:
            in_columns = (line.rstrip() == "columns:")
            in_classes = (line.rstrip() == "classes:")
            cur = None
            if not in_columns and not in_classes and ":" in line:
                k, _, v = line.partition(":")
                top[k.strip()] = _coerce_scalar(v)
            continue
        if in_classes and ":" in line:
            k, _, v = line.partition(":")
            classes[k.strip()] = _coerce_scalar(v)
            continue
        if in_columns:
            if line.startswith("- "):
                cur = {}
                columns.append(cur)
                line = line[2:].strip()
            if cur is not None and ":" in line:
                k, _, v = line.partition(":")
                cur[k.strip()] = _coerce_scalar(v)
    top["classes"] = classes
    top["columns"] = columns
    return top


def slugify(text):
    text = (text or "").strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")
