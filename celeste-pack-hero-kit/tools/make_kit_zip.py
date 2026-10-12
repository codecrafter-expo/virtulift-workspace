"""Build the ChatGPT image-kit ZIP - the hand-off artefact for a Claude-in-Chrome run.

This is the step the kit never had: jobs.json, prompts/ and refs/ were authored in place and the
zip was made by hand, so a kit could ship with a prompt referencing a reference photo that was
never exported. That failure is silent in ChatGPT - the model simply invents the colour.

What it does

  1. reads a jobs file (jobs.json by default; phase3_jobs.json / phase4_jobs.json / phase5_jobs.json
     / retry.json all share the shape: {kit, built, background, max_files_per_message, chats[], jobs[]})
  2. filters chats + jobs by --product / --phase / --chat / --job
  3. resolves EVERY referenced path (chats[].setup_attach, chats[].setup_prompt_file,
     jobs[].attach, jobs[].prompt_file) and REFUSES to build if one is missing
  4. prunes refs/ to exactly the files the selection references - nothing else travels
  5. rewrites jobs.json and tracker.csv for the selection, in run order, with a -SETUP row at the
     head of each chat (the run must start a new ChatGPT chat there)
  6. copies the fixed crew: START-HERE.md, RUNBOOK-FOR-CLAUDE.md, docs/, helpers/, and the
     finishing tools
  7. writes MANIFEST.txt (counts, bytes, the attachment-message math against the ChatGPT cap)
  8. zips it deterministically - sorted names, fixed timestamp - so the same selection always
     produces the same bytes

Never included: outputs/, other jobs files, tracker-*.csv, refs the selection does not reference,
__pycache__, anything outside the kit root.

Usage

    python tools/make_kit_zip.py                                  # dry run, whole kit
    python tools/make_kit_zip.py --product ultrasculpt --phase 1   # dry run, one slice
    python tools/make_kit_zip.py --product ultrasculpt --phase 1 --write
    python tools/make_kit_zip.py --jobs phase5_jobs.json --name celeste-plus-p5 --write

Dry run prints exactly what would travel and the message count. Nothing is written without --write.
"""
import argparse
import csv
import io
import json
import os
import sys
import zipfile

KIT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Shipped whole, when present. These are the run instructions and the finishing steps; a kit
# without them cannot be run by a fresh Claude or finished by hand.
FIXED_FILES = [
    "START-HERE.md",
    "RUNBOOK-FOR-CLAUDE.md",
    "helpers/chatgpt-helpers.js",
    "docs/WHY-AND-HOW.md",
    "tools/fit_to_site.py",
    "tools/contact_sheet.py",
    # phase 1 attaches phase 2's anchors through setup_attach_if_present, which is silent when they
    # are absent - this refuses to start until they are on disk. It must travel with every kit.
    "tools/check_phase1_ready.py",
    "tools/make_tiles.py",
    "tools/callout_overlay.py",
    "tools/compare_overlay.py",
]
# Per-chat START-HERE variants: shipped only when a selected chat belongs to that phase.
PHASE_DOCS = {3: "P3-START-HERE.md", 4: "P4-START-HERE.md", 5: "P5-START-HERE.md"}
# Per-product START-HERE variants: shipped only when a selected job belongs to that product.
# A product whose kit needs its own operator page (a different garment, a different phase order)
# names it here, or the zip ships the UltraSculpt START-HERE and the operator runs the wrong plan.
PRODUCT_DOCS = {"plus": "PLUS-START-HERE.md"}
JOB_PATH_KEYS = ("attach", "setup_attach")
PROMPT_KEYS = ("prompt_file", "setup_prompt_file")
ZIP_DATE = (2026, 1, 1, 0, 0, 0)   # fixed, so the archive is reproducible


def die(msg):
    raise SystemExit("make_kit_zip: " + msg)


def load_jobs(path):
    p = path if os.path.isabs(path) else os.path.join(KIT_ROOT, path)
    if not os.path.exists(p):
        die("jobs file not found: " + p)
    with open(p, encoding="utf-8") as fh:
        d = json.load(fh)
    for key in ("chats", "jobs"):
        if not isinstance(d.get(key), list):
            die("%s has no %r list - is it a jobs file?" % (path, key))
    return d


def csvlist(s):
    return [x.strip() for x in s.split(",") if x.strip()] if s else []


def select(data, products, phases, chats, jobs_wanted):
    """Keep the jobs that match every filter given, then the chats those jobs need."""
    out = []
    for j in data["jobs"]:
        if products and j.get("product") not in products:
            continue
        if phases and j.get("phase") not in phases:
            continue
        if chats and j.get("chat") not in chats:
            continue
        if jobs_wanted and j.get("job") not in jobs_wanted:
            continue
        out.append(j)
    if not out:
        die("no jobs matched the filters - nothing to build")
    keep = {j["chat"] for j in out}
    kept_chats = [c for c in data["chats"] if c.get("chat") in keep]
    missing = keep - {c.get("chat") for c in kept_chats}
    if missing:
        # A job whose chat is absent has no setup message, so the style anchors never get sent and
        # every image in that chat comes back in the wrong style. Refuse rather than ship it.
        die("jobs reference chats that are not defined: " + ", ".join(sorted(missing)))
    order = {c["chat"]: i for i, c in enumerate(kept_chats)}
    out.sort(key=lambda j: (order[j["chat"]], str(j.get("job"))))
    return kept_chats, out


def referenced(kept_chats, kept_jobs):
    """Every kit-relative path the selection needs, and where each one was named."""
    refs = {}
    for c in kept_chats:
        for k in JOB_PATH_KEYS + PROMPT_KEYS:
            v = c.get(k)
            for p in (v if isinstance(v, list) else [v] if v else []):
                refs.setdefault(p, []).append("chat %s.%s" % (c.get("chat"), k))
    for j in kept_jobs:
        for k in JOB_PATH_KEYS + PROMPT_KEYS:
            v = j.get(k)
            for p in (v if isinstance(v, list) else [v] if v else []):
                refs.setdefault(p, []).append("job %s.%s" % (j.get("job"), k))
    return refs


def check(refs):
    missing, outside, ok = [], [], []
    root = os.path.realpath(KIT_ROOT)
    for rel, who in sorted(refs.items()):
        if os.path.isabs(rel):
            outside.append((rel, who))
            continue
        full = os.path.realpath(os.path.join(KIT_ROOT, rel))
        if os.path.commonpath([root, full]) != root:
            outside.append((rel, who))
        elif not os.path.isfile(full):
            missing.append((rel, who))
        else:
            ok.append(rel)
    return ok, missing, outside


def tracker_rows(kept_chats, kept_jobs):
    """The run order: a -SETUP row at the head of each chat, then that chat's jobs."""
    rows, n = [], 0
    by_chat = {}
    for j in kept_jobs:
        by_chat.setdefault(j["chat"], []).append(j)
    for c in kept_chats:
        cid = c["chat"]
        n += 1
        rows.append({
            "order": n, "phase": c.get("phase", (by_chat[cid][0].get("phase") if by_chat.get(cid) else "")),
            "chat": cid, "job": cid + "-SETUP", "pack": "setup message",
            "colours (back->front)": "", "attach_count": len(c.get("setup_attach") or []),
            "output": "", "status": "todo", "notes": "",
        })
        for j in by_chat.get(cid, []):
            n += 1
            rows.append({
                "order": n, "phase": j.get("phase", ""), "chat": cid, "job": j.get("job", ""),
                "pack": j.get("pack", ""),
                "colours (back->front)": ", ".join(j.get("colours_back_to_front") or []),
                "attach_count": len(j.get("attach") or []),
                "output": j.get("output", ""), "status": "todo", "notes": "",
            })
    return rows


def render_tracker(rows):
    buf = io.StringIO(newline="")
    cols = ["order", "phase", "chat", "job", "pack", "colours (back->front)",
            "attach_count", "output", "status", "notes"]
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def render_manifest(name, jobs_file, data, kept_chats, kept_jobs, ref_ok, fixed, sizes, with_att, cap):
    L = []
    L.append("Celeste image kit - " + name)
    L.append("built from   : %s (kit %r, authored %s)" % (jobs_file, data.get("kit"), data.get("built")))
    L.append("chats        : %d  (%s)" % (len(kept_chats), ", ".join(c["chat"] for c in kept_chats)))
    L.append("image jobs   : %d" % len(kept_jobs))
    L.append("phases       : %s" % ", ".join(str(p) for p in sorted({j.get("phase") for j in kept_jobs if j.get("phase") is not None})))
    L.append("products     : %s" % ", ".join(sorted({str(j.get("product")) for j in kept_jobs})))
    L.append("reference files: %d" % len(ref_ok))
    L.append("fixed files  : %d" % len(fixed))
    L.append("payload bytes: %d (%.1f MB)" % (sizes, sizes / 1048576.0))
    L.append("")
    L.append("Messages that carry attachments: %d of %d total messages." % (with_att, len(kept_chats) + len(kept_jobs)))
    L.append("ChatGPT Plus allows about %d attachment messages a day, so plan on %d day(s)."
             % (cap, (with_att + cap - 1) // cap if cap else 1))
    L.append("tracker.csv records progress - a stopped run picks up where it left off.")
    L.append("")
    L.append("Every path named by jobs.json was resolved against the kit before zipping; a kit that")
    L.append("reached this file has no dangling reference. Start a NEW ChatGPT chat at every -SETUP row.")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Build a ChatGPT image-kit zip from a jobs file.")
    ap.add_argument("--jobs", default="jobs.json", help="jobs file inside the kit (default jobs.json)")
    ap.add_argument("--product", default="", help="comma list, e.g. ultrasculpt,scrunch")
    ap.add_argument("--phase", default="", help="comma list of phase numbers, e.g. 1 or 1,2")
    ap.add_argument("--chat", default="", help="comma list of chat ids, e.g. US-3PACK,US-6PACK")
    ap.add_argument("--job", default="", help="comma list of job ids")
    ap.add_argument("--name", default="", help="zip base name (default derived from the filters)")
    ap.add_argument("--out", default="", help="output directory (default <kit>/dist)")
    ap.add_argument("--write", action="store_true", help="actually write the zip")
    a = ap.parse_args()

    try:
        phases = [int(x) for x in csvlist(a.phase)]
    except ValueError:
        die("--phase takes numbers, e.g. --phase 1,2")
    products, chats, jobs_wanted = csvlist(a.product), csvlist(a.chat), csvlist(a.job)

    data = load_jobs(a.jobs)
    kept_chats, kept_jobs = select(data, products, phases, chats, jobs_wanted)
    refs = referenced(kept_chats, kept_jobs)
    ref_ok, missing, outside = check(refs)

    if outside:
        for rel, who in outside:
            print("  OUTSIDE KIT %s  <- %s" % (rel, ", ".join(who)))
        die("%d path(s) point outside the kit root - refusing" % len(outside))
    if missing:
        for rel, who in missing:
            print("  MISSING     %s  <- %s" % (rel, ", ".join(who)))
        die("%d referenced file(s) do not exist. Export them, or drop those jobs, then re-run.\n"
            "            A kit shipped with a dangling reference fails silently: ChatGPT invents the colour."
            % len(missing))

    fixed = [f for f in FIXED_FILES if os.path.isfile(os.path.join(KIT_ROOT, f))]
    sel_phases = {j.get("phase") for j in kept_jobs}
    for ph, doc in PHASE_DOCS.items():
        if ph in sel_phases and os.path.isfile(os.path.join(KIT_ROOT, doc)):
            fixed.append(doc)
    sel_products = {j.get("product") for j in kept_jobs}
    # A kit is per-garment: its START-HERE carries one product's phase order, colours and warnings.
    # Dropping the generic page for the WHOLE zip as soon as one plus job was selected let a mixed
    # UltraSculpt + plus selection ship the plus operator page, so a mixed selection is now refused.
    doc_products = sorted(p for p in sel_products if p in PRODUCT_DOCS)
    if doc_products and len(sel_products) > 1:
        die("selection spans %d products (%s) and %r has its own operator page.\n"
            "            A kit carries exactly one START-HERE, so build one product at a time:\n"
            "            --product %s" % (len(sel_products), ", ".join(sorted(str(p) for p in sel_products)),
                                          doc_products[0], doc_products[0]))
    for prod in doc_products:
        doc = PRODUCT_DOCS[prod]
        if not os.path.isfile(os.path.join(KIT_ROOT, doc)):
            die("product %r needs %s and it is missing - write it, or drop it from PRODUCT_DOCS.\n"
                "            Without it the zip ships the UltraSculpt START-HERE and the operator\n"
                "            runs the wrong plan on the wrong garment." % (prod, doc))
        fixed.append(doc)
        # the generic one goes: two START-HERE pages in one folder, one of them describing a
        # different garment and a different phase order, is how an operator runs the wrong plan.
        fixed = [f for f in fixed if f != "START-HERE.md"]

    out_jobs = dict(data)
    out_jobs["chats"] = kept_chats
    out_jobs["jobs"] = kept_jobs
    out_jobs["selection"] = {"source_jobs_file": a.jobs, "product": products or "all",
                             "phase": phases or "all", "chat": chats or "all", "job": jobs_wanted or "all"}
    jobs_text = json.dumps(out_jobs, indent=1, ensure_ascii=False) + "\n"
    tracker_text = render_tracker(tracker_rows(kept_chats, kept_jobs))

    payload = sorted(set(ref_ok) | set(fixed))
    sizes = sum(os.path.getsize(os.path.join(KIT_ROOT, p)) for p in payload)
    with_att = sum(1 for c in kept_chats if c.get("setup_attach")) + sum(1 for j in kept_jobs if j.get("attach"))
    cap = int(data.get("max_attachment_messages_per_day") or 18)

    base = a.name or "-".join(["celeste-kit"] + (products or []) + (["p" + "".join(str(p) for p in phases)] if phases else []) + (chats or []))
    name = base if base.endswith(".zip") else base + ".zip"
    out_dir = a.out or os.path.join(KIT_ROOT, "dist")
    zip_path = os.path.join(out_dir, name)

    manifest = render_manifest(base, a.jobs, data, kept_chats, kept_jobs, ref_ok, fixed, sizes, with_att, cap)
    print(manifest)
    print("payload: %d reference files + %d fixed files + jobs.json + tracker.csv + MANIFEST.txt" % (len(ref_ok), len(fixed)))
    for p in payload[:12]:
        print("    " + p)
    if len(payload) > 12:
        print("    ... %d more" % (len(payload) - 12))
    print("\nzip: " + zip_path)
    if not a.write:
        print("DRY RUN - nothing written. Re-run with --write.")
        return 0

    os.makedirs(out_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in payload:
            zi = zipfile.ZipInfo(rel.replace("\\", "/"), date_time=ZIP_DATE)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            with open(os.path.join(KIT_ROOT, rel), "rb") as fh:
                z.writestr(zi, fh.read())
        for rel, text in (("jobs.json", jobs_text), ("tracker.csv", tracker_text), ("MANIFEST.txt", manifest)):
            zi = zipfile.ZipInfo(rel, date_time=ZIP_DATE)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, text.encode("utf-8"))

    # Read the archive back: a zip that cannot be reopened, or that lost a file, is worse than none.
    with zipfile.ZipFile(zip_path) as z:
        bad = z.testzip()
        if bad:
            die("archive is corrupt at " + bad)
        got = set(z.namelist())
    want = {p.replace("\\", "/") for p in payload} | {"jobs.json", "tracker.csv", "MANIFEST.txt"}
    if got != want:
        die("read-back mismatch: missing %s extra %s" % (sorted(want - got)[:5], sorted(got - want)[:5]))
    print("WROTE %s  (%d entries, %.1f MB on disk)" % (zip_path, len(got), os.path.getsize(zip_path) / 1048576.0))
    print("Read-back OK. Hand this zip to the ChatGPT run; start a new chat at every -SETUP row.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
