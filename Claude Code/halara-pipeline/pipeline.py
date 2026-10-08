"""Interactive pipeline orchestrator with control gates.

Run:  python pipeline.py

It asks you, at strategic points:
  1. RUN GATE     -- continue the active run, pick a prior run by name, start a
                     fresh run, or branch a new run from a prior one (keeps the old).
  2. STAGE GATE   -- which stages to execute (scrape/build/audit/upload), or all.
  3. SCOPE GATE   -- all collections or a single one (for scrape/build).
  4. UPLOAD GATE  -- which collection to push to Shopify, how many, DRAFT confirm.

Every stage shells out to the existing scripts with the chosen run pinned via the
HALARA_RUN env var, so nothing here re-implements pipeline logic. Non-interactive
(piped) input falls back to safe defaults shown in [brackets].
"""
import os
import sys
import subprocess
import halara_common as hc

PY = sys.executable
STAGES = [
    ("collection", "Scrape collection product lists", "scrape_collection.py"),
    ("products", "Scrape product data + CDN images", "scrape_products.py"),
    ("reviews", "Scrape real reviews (API)", "scrape_reviews_api.py"),
    ("swatch", "Resolve measured swatch hexes (PDP batch)", "resolve_swatch_map.py"),
    ("build", "Build Matrixify import xlsx", "build_import.py"),
    ("pdp", "Build PDP metafield sheet (reads resolved swatches)", "build_pdp_metafields.py"),
    ("reviewscsv", "Build per-product review CSVs", "build_reviews.py"),
    ("audit", "Validate / fallback+gap audit", "audit.py"),
    ("upload", "Upload drafts to Shopify", "upload_shopify_draft.py"),
]


# --------------------------- prompt helpers ---------------------------------
def ask(prompt, default=""):
    try:
        s = input("%s [%s]: " % (prompt, default)).strip()
    except EOFError:
        s = ""
    return s or default


def choose(prompt, options, default_idx=0):
    print("\n" + prompt)
    for i, o in enumerate(options, 1):
        print("  %d) %s" % (i, o))
    raw = ask("Choose 1-%d" % len(options), str(default_idx + 1))
    try:
        i = int(raw) - 1
        if 0 <= i < len(options):
            return i
    except ValueError:
        pass
    return default_idx


def yesno(prompt, default=False):
    d = "y" if default else "N"
    return ask(prompt + " (y/N)", d).lower().startswith("y")


def run_step(script, args, run):
    env = dict(os.environ, HALARA_RUN=run, PYTHONUTF8="1")
    cmd = [PY, script] + args
    print("\n>>> [run=%s] %s %s" % (run, script, " ".join(args)))
    return subprocess.call(cmd, env=env)


# --------------------------- gates ------------------------------------------
def run_gate():
    runs = hc.list_runs() or ["main"]
    active = hc.active_run_name()
    opts = [
        "Continue ACTIVE run  -> '%s'" % active,
        "Pick a prior run by name (%s)" % ", ".join(runs),
        "Start a FRESH run (empty data/output)",
        "Branch a NEW run from a prior one (copies its data; original untouched)",
    ]
    i = choose("RUN GATE -- which workspace?", opts, 0)
    if i == 0:
        return active
    if i == 1:
        name = ask("Enter existing run name", active)
        if name in runs:
            hc.set_active_run(name)
            return name
        print("(no such run; staying on %s)" % active)
        return active
    if i == 2:
        name = ask("New run name", "run2")
        try:
            hc.create_run(name)
        except FileExistsError:
            print("(exists; switching to it)")
        hc.set_active_run(name)
        return name
    if i == 3:
        src = ask("Branch FROM which run", active)
        name = ask("New run name", src + "-copy")
        try:
            hc.create_run(name, branch_from=src)
        except FileExistsError:
            print("(exists; switching to it)")
        hc.set_active_run(name)
        return name
    return active


def collections_available(run):
    d = hc.RUNS / run / "data"
    return sorted(p.stem[len("collection-"):] for p in d.glob("collection-*.json"))


def scope_gate(run, label):
    cols = collections_available(run) or ["(none scraped yet)"]
    opts = ["ALL collections"] + cols
    i = choose("SCOPE GATE -- %s: all or one collection?" % label, opts, 0)
    if i == 0:
        return None
    return opts[i]


def pick_top_slugs(run, collection, n):
    """Top-N well-populated slugs (most images, must have reviews) for a collection."""
    import re
    hc_data = hc.RUNS / run / "data"
    prods = hc.read_json(hc_data / "halara-products.json", {}) or {}
    vi = hc.read_json(hc_data / "variant-images.json", {}) or {}

    def safe(s):
        return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", str(s)).strip()[:120]
    cand = []
    for s, r in prods.items():
        if r.get("collection") != collection:
            continue
        nimg = sum(len(v) for v in (vi.get(s, {}) or {}).values())
        d = hc.read_json(hc_data / "reviews" / (safe(s) + ".json"), {}) or {}
        nrev = d.get("migrated_count", 0)
        if nimg > 0 and nrev > 0:
            cand.append((nimg, nrev, s))
    cand.sort(reverse=True)
    return [s for _, _, s in cand[:n]]


def upload_gate(run):
    cols = collections_available(run)
    if not cols:
        print("No collections in this run yet; scrape+build first.")
        return
    i = choose("UPLOAD GATE -- which collection to push to Shopify?", cols, 0)
    collection = cols[i]
    n = int(ask("How many products (top by images+reviews)", "5") or "5")
    print("\nSAFETY: every product uploads as STATUS=DRAFT (never published).")
    if not yesno("Proceed to build + upload %d DRAFT %s products?" % (n, collection)):
        print("cancelled.")
        return
    slugs = pick_top_slugs(run, collection, n)
    if not slugs:
        print("No well-populated %s products (need images+reviews)." % collection)
        return
    name = "%s-DRAFT-%d" % (collection, n)
    outdir = "runs/%s/output/pilot" % run
    run_step("build_import.py",
             ["--collection", collection, "--slugs", ",".join(slugs),
              "--draft", "--outdir", outdir, "--name", name], run)
    xlsx = "%s/%s.xlsx" % (outdir, name)
    run_step("upload_shopify_draft.py", ["--xlsx", xlsx, "--max", str(n)], run)


# --------------------------- main -------------------------------------------
def main():
    print("=" * 70)
    print("HALARA PIPELINE -- interactive control")
    print("=" * 70)
    run = run_gate()
    print("\nActive run: %s" % run)

    # stage selection
    labels = ["%s -- %s" % (k, desc) for (k, desc, _s) in STAGES]
    print("\nSTAGE GATE -- choose stages to run:")
    print("  a) ALL core stages (collection->products->reviews->build->reviewscsv->audit)")
    for i, l in enumerate(labels, 1):
        print("  %d) %s" % (i, l))
    raw = ask("Enter 'a' or comma list (e.g. 4,6) or single number", "a")

    if raw.lower() == "a":
        chosen = ["collection", "products", "reviews", "build", "reviewscsv", "audit"]
    else:
        chosen = []
        for tok in raw.split(","):
            tok = tok.strip()
            if tok.isdigit() and 1 <= int(tok) <= len(STAGES):
                chosen.append(STAGES[int(tok) - 1][0])

    scope = None
    if any(c in chosen for c in ("collection", "products", "reviews", "build")):
        scope = scope_gate(run, "scrape/build")

    for key in chosen:
        script = dict((k, s) for (k, _d, s) in STAGES)[key]
        if key == "upload":
            continue  # handled once, after the loop
        elif key == "collection":
            args = [scope] if scope else []
            run_step(script, args, run)
        elif key in ("products", "reviews", "reviewscsv"):
            args = ["--collection", scope] if scope else []
            run_step(script, args, run)
        elif key == "build":
            if scope:
                run_step(script, ["--collection", scope, "--outdir",
                                  "runs/%s/output" % run, "--name", scope + "-import"], run)
            else:
                run_step(script, [], run)
        elif key == "swatch":
            # measured-first swatch resolution; degrades to interpreted if no net
            run_step(script, ["--sample"], run)
        elif key == "pdp":
            run_step(script, [], run)
        elif key == "audit":
            run_step(script, [], run)

    if "upload" in chosen:
        upload_gate(run)
    elif yesno("\nUpload some products to Shopify as drafts now?", False):
        upload_gate(run)

    print("\nDone. Active run = %s  (python runs.py list to see all)." % run)


if __name__ == "__main__":
    main()
