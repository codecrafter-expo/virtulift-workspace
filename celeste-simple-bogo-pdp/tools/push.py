"""Push the Simple BOGO PDP build to a Shopify theme.

Refuses to write to the published theme. This repo's standing order is that a
Celeste theme is built in a copy and never published without the owner saying
so, and a token with write_themes will happily overwrite the live one, so the
guard is here rather than in the operator's memory.

    python tools/push.py <theme_id>            # push every file in theme/
    python tools/push.py <theme_id> --dry      # list what would be written
    python tools/push.py <theme_id> <path...>  # push named files only

Credentials come from Claude Code/halara-pipeline/.env:
SHOPIFY_SHOP, SHOPIFY_ADMIN_TOKEN, SHOPIFY_API_VERSION.
"""
import base64
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "theme"

# The .env is never committed, so a git worktree of this repo does not carry a
# copy of it: fall back to the one on the Desktop checkout. $CELESTE_ENV wins
# over both for anyone running this somewhere else.
ENV_CANDIDATES = [
    pathlib.Path(os.environ["CELESTE_ENV"]) if os.environ.get("CELESTE_ENV") else None,
    ROOT.parent / "Claude Code" / "halara-pipeline" / ".env",
    pathlib.Path.home() / "OneDrive" / "Desktop" / "Claude Code" / "halara-pipeline" / ".env",
]
ENV = next((p for p in ENV_CANDIDATES if p and p.exists()), ENV_CANDIDATES[1])

# Written last: the layout is what switches the template on, so every section
# and asset it references already exists by the time it lands. Pushed first,
# a half-finished push would leave the suffix live against missing files.
LAST = "layout/theme.liquid"

# Uploaded as base64 rather than read as text.
BINARY_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".ico",
                   ".woff", ".woff2", ".ttf", ".eot", ".otf", ".mp4", ".pdf"}


def env():
    out = {}
    if ENV.exists():
        for line in ENV.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    for k in ("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN", "SHOPIFY_API_VERSION"):
        if os.environ.get(k):
            out[k] = os.environ[k]
    missing = [k for k in ("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN") if not out.get(k)]
    if missing:
        raise SystemExit("missing %s (looked in %s)" % (", ".join(missing), ENV))
    out.setdefault("SHOPIFY_API_VERSION", "2024-10")
    return out


E = env()
BASE = "https://%s/admin/api/%s" % (E["SHOPIFY_SHOP"], E["SHOPIFY_API_VERSION"])
HEAD = {
    "X-Shopify-Access-Token": E["SHOPIFY_ADMIN_TOKEN"],
    "Content-Type": "application/json",
    # Required by this workspace: anything automated that touches the store
    # names itself so Shopify does not count the run as a real shopper.
    "User-Agent": "CelesteQAbot/1.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)",
}


def call(method, path, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, headers=HEAD, method=method)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                time.sleep(0.3)
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as ex:
            if ex.code == 429 or ex.code >= 500:
                time.sleep(2 * (attempt + 1))
                continue
            raise SystemExit("%s %s -> %s: %s" % (method, path, ex.code, ex.read().decode("utf-8")[:600]))
    raise SystemExit("%s %s: out of retries" % (method, path))


def guard(theme_id):
    for t in call("GET", "/themes.json")["themes"]:
        if t["id"] == theme_id:
            if t["role"] == "main":
                raise SystemExit(
                    "REFUSING: theme %s is the PUBLISHED theme (%r).\n"
                    "Build in a copy. Publishing is the owner's call, not this script's." % (theme_id, t["name"])
                )
            return t
    raise SystemExit("theme %s not found on %s" % (theme_id, E["SHOPIFY_SHOP"]))


def files(only):
    out = []
    for p in sorted(SRC.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(SRC).as_posix()
        if only and rel not in only:
            continue
        out.append((rel, p))
    out.sort(key=lambda rp: rp[0] == LAST)
    return out


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    theme_id = int(sys.argv[1])
    rest = sys.argv[2:]
    dry = "--dry" in rest
    only = set(a for a in rest if not a.startswith("--"))

    theme = guard(theme_id)
    todo = files(only)
    if not todo:
        raise SystemExit("nothing to push (looked in %s)" % SRC)

    print("theme %s  %s  %r" % (theme_id, theme["role"], theme["name"]))
    for rel, p in todo:
        # An image is sent base64 as `attachment`; everything else as `value`.
        # Reading a .jpg as UTF-8 text does not fail cleanly, it mangles the
        # bytes and uploads a corrupt file, so the branch is on the extension.
        binary = p.suffix.lower() in BINARY_SUFFIXES
        if binary:
            raw = p.read_bytes()
            asset = {"key": rel, "attachment": base64.b64encode(raw).decode("ascii")}
            size = len(raw)
        else:
            body = p.read_text(encoding="utf-8")
            asset = {"key": rel, "value": body}
            size = len(body.encode("utf-8"))
        if dry:
            print("  would write %-46s %6d bytes%s" % (rel, size, "  (binary)" if binary else ""))
            continue
        call("PUT", "/themes/%d/assets.json" % theme_id, {"asset": asset})
        print("  wrote       %-46s %6d bytes%s" % (rel, size, "  (binary)" if binary else ""))

    if not dry:
        print("\npreview: https://%s/products/%s?preview_theme_id=%d"
              % (E["SHOPIFY_SHOP"], os.environ.get("SB_HANDLE", "<handle>"), theme_id))


if __name__ == "__main__":
    main()
