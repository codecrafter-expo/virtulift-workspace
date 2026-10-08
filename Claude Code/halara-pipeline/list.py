#!/usr/bin/env python3
"""list.py -- interactive pipeline menu.

Type `list` (via list.bat) or `python list.py`. Pick a numbered action; it runs the
right script with the active run pinned. Loops until you quit. Safe defaults on EOF.
"""
import os
import sys
import subprocess
import halara_common as hc

PY = sys.executable
RUN = hc.active_run_name()


def ask(prompt, default=""):
    try:
        s = input("%s%s: " % (prompt, (" [%s]" % default) if default else "")).strip()
    except EOFError:
        s = ""
    return s or default


def yesno(prompt, default=False):
    return ask("%s (y/N)" % prompt, "y" if default else "N").lower().startswith("y")


def run(script, args=None, confirm=None):
    if confirm and not yesno(confirm):
        print("  cancelled."); return
    env = dict(os.environ, HALARA_RUN=RUN, PYTHONUTF8="1")
    cmd = [PY, script] + (args or [])
    print("\n>>> %s %s\n" % (script, " ".join(args or [])))
    subprocess.call(cmd, env=env)


MENU = [
    ("Status (collections table + overall)", lambda: run("status.py")),
    ("Status incl. live Shopify store", lambda: run("status.py", ["--store"])),
    ("Which collections are NEW vs scraped", lambda: run("status.py", ["--new"])),
    ("Runs: list / switch workspace", action_runs := None),
    ("Scrape a collection page (URL/handle)", action_scrape := None),
    ("Scrape reviews (a collection)", lambda: run("scrape_reviews_api.py", _coll_args("--collection"))),
    ("Resolve swatch colors (sample)", lambda: run("resolve_swatch_map.py", ["--sample"])),
    ("Build Matrixify import", action_build := None),
    ("Build per-product review CSVs", lambda: run("build_reviews.py", _coll_args("--collection"))),
    ("Audit / validate", lambda: run("audit.py")),
    ("Push to Shopify (upload drafts)", action_upload := None),
    ("Assign references (run AFTER Matrixify import)", lambda: run(
        "assign_references.py", [] if yesno("run for real? (N = dry-run)") else ["--dry-run"])),
    ("Guided pipeline (full gates)", lambda: run("pipeline.py")),
]


def _coll_args(flag):
    c = ask("  collection (blank = all)")
    return [flag, c] if c else []


def action_runs_fn():
    run("runs.py", ["list"])
    name = ask("  switch to run (blank = keep)")
    if name:
        run("runs.py", ["use", name])
        global RUN
        RUN = name


def action_scrape_fn():
    url = ask("  collection URL or handle")
    if not url:
        print("  (nothing entered)"); return
    run("scrape_collection.py", [url])      # auto-skips if already scraped
    handle = url.rstrip("/").split("/")[-1].split("?")[0]
    if yesno("  scrape that collection's products now?", True):
        run("scrape_products.py", ["--collection", handle])
    if yesno("  scrape its reviews too?", False):
        run("scrape_reviews_api.py", ["--collection", handle])


def action_build_fn():
    c = ask("  collection (blank = all)")
    draft = yesno("  drafts only?", True)
    args = (["--collection", c] if c else []) + (["--draft"] if draft else [])
    run("build_import.py", args)


def action_upload_fn():
    xlsx = ask("  xlsx path", "runs/%s/output/batch120/batch120-import.xlsx" % RUN)
    run("upload_shopify_draft.py", ["--xlsx", xlsx, "--dry-run"])
    if yesno("  proceed with REAL upload (drafts)?"):
        mx = ask("  max products", "5")
        run("upload_shopify_draft.py", ["--xlsx", xlsx, "--max", mx])


# wire the deferred actions
MENU[3] = (MENU[3][0], action_runs_fn)
MENU[4] = (MENU[4][0], action_scrape_fn)
MENU[7] = (MENU[7][0], action_build_fn)
MENU[10] = (MENU[10][0], action_upload_fn)


def main():
    while True:
        print("\n" + "=" * 56)
        print("HALARA -> CELESTE PIPELINE   (active run: %s)" % RUN)
        print("=" * 56)
        for i, (label, _fn) in enumerate(MENU, 1):
            print("  %2d) %s" % (i, label))
        print("   0) quit")
        choice = ask("Choose")
        if choice in ("0", "q", "quit", ""):
            print("bye."); return 0
        try:
            idx = int(choice) - 1
            assert 0 <= idx < len(MENU)
        except (ValueError, AssertionError):
            print("  invalid choice."); continue
        MENU[idx][1]()


if __name__ == "__main__":
    sys.exit(main())
