#!/usr/bin/env python
"""
batch_render.py - render every clip listed in manifest.json, then emit a post sheet.

    python batch_render.py                 # render everything present in footage/
    python batch_render.py --dry-run       # show what would happen, render nothing
    python batch_render.py --only lacy     # substring filter on the filename

Input : footage/<file>          (drop your cleared clips here, exact names from manifest.json)
Output: out/<account>/<file>    (1080x1920, hook burned inside the safe box)
        out/POST-SHEET.md       (captions + tags, in posting order, per account)

Missing footage is skipped and reported - partial drops are fine, run it again as more arrives.
"""

import argparse
import json
import os
import subprocess
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
FOOTAGE = os.path.join(ROOT, "footage")
OUT = os.path.join(ROOT, "out")
RENDERER = os.path.join(ROOT, "render_clip.py")
MANIFEST = os.path.join(ROOT, "manifest.json")

ACCOUNTS = {
    "neonclips": "Neon clips (TikTok) - N3on only",
    "shortlife": "Shortlife (TikTok) - Lacy + N3on overflow",
    "mtrendyclips": "mtrendyclips (Instagram) - max 5 tags",
    "offdaklock": "OffdaKlock (YouTube) - tags in DESCRIPTION, add commentary",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default="", help="substring filter on filename")
    ap.add_argument("--fontsize", type=int, default=64)
    a = ap.parse_args()

    if not os.path.exists(MANIFEST):
        sys.exit(f"no manifest at {MANIFEST}")
    clips = json.load(open(MANIFEST, encoding="utf-8"))["clips"]
    if a.only:
        clips = [c for c in clips if a.only.lower() in c["file"].lower()]

    os.makedirs(FOOTAGE, exist_ok=True)
    rendered, missing, failed = [], [], []

    for c in clips:
        src = os.path.join(FOOTAGE, c["file"])
        if not os.path.exists(src):
            missing.append(c)
            continue

        dstdir = os.path.join(OUT, c["account"])
        os.makedirs(dstdir, exist_ok=True)
        dst = os.path.join(dstdir, c["file"])

        cmd = [sys.executable, RENDERER, src, dst,
               "--hook", c["hook"], "--dur", str(c["dur"]),
               "--fontsize", str(a.fontsize)]
        if c.get("start"):
            cmd += ["--start", str(c["start"])]
        if c.get("fps"):
            cmd += ["--fps", str(c["fps"])]      # preserve 60fps sources
        if a.dry_run:
            cmd.append("--dry-run")

        print(f"[{c['score']}/10] {c['file']} -> {c['account']}")
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            failed.append((c, (r.stderr or r.stdout).strip().splitlines()[-1:] or ["?"]))
            print("      FAILED")
        else:
            rendered.append(c)

    # ---- post sheet -------------------------------------------------------------------
    by_acct = defaultdict(list)
    for c in rendered:
        by_acct[c["account"]].append(c)

    if rendered and not a.dry_run:
        os.makedirs(OUT, exist_ok=True)
        lines = ["# POST SHEET", "",
                 "Rendered 1080x1920, hook burned inside the safe box.",
                 "Post highest score first. **Minimum 15 minutes between posts on the same account.**",
                 "", "---", ""]
        for acct, items in by_acct.items():
            lines += [f"## {ACCOUNTS.get(acct, acct)}", ""]
            for i, c in enumerate(sorted(items, key=lambda x: -x["score"]), 1):
                lines += [
                    f"### Post {i} - `{c['file']}`  ·  rubric {c['score']}/10",
                    f"> {c['caption']}", "",
                    f"`{c['tags']}`", "",
                    f"**Sound:** {c['sound']}",
                ]
                if c.get("note"):
                    lines.append(f"**Edit note:** {c['note']}")
                lines.append("")
            lines += ["---", ""]
        lines += [
            "## Before you post",
            "- [ ] No source watermark anywhere in frame (TikTok flags it unoriginal)",
            "- [ ] Ends ON the reaction, not 2s after it",
            "- [ ] Same moment is NOT going to both TikTok accounts",
            "- [ ] Instagram: 5 hashtags max, hard-enforced at publish",
            "- [ ] YouTube: hashtags in the DESCRIPTION, not the title. No #shorts.",
            "",
        ]
        sheet = os.path.join(OUT, "POST-SHEET.md")
        open(sheet, "w", encoding="utf-8").write("\n".join(lines))

    # ---- report -----------------------------------------------------------------------
    print("\n" + "=" * 62)
    print(f"rendered {len(rendered)}   missing {len(missing)}   failed {len(failed)}")
    if missing:
        print("\nDrop these into footage/ (exact names):")
        for c in sorted(missing, key=lambda x: -x["score"]):
            print(f"   [{c['score']}/10]  {c['file']:32}  {c['hook']}")
    for c, err in failed:
        print(f"\nFAILED {c['file']}: {err[0][:120]}")
    if rendered and not a.dry_run:
        print(f"\n-> out/POST-SHEET.md  ({len(rendered)} posts)")


if __name__ == "__main__":
    main()
