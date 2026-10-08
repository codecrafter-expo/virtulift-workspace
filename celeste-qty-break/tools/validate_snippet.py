# -*- coding: utf-8 -*-
"""Static checks on clx-qty-break.liquid before it is pushed anywhere.

Liquid tag balance has to be counted in TWO syntaxes, and a checker that knows
only one is worse than none:

  * the tag form, {% if %} ... {% endif %}
  * the bare form used inside a {%- liquid -%} block, where `if` is a line

and the file also contains ~400 lines of JavaScript, so any checker that greps
for a bare `if` at the start of a line counts every JS conditional and reports a
mismatch that is not real. (That exact false alarm cost a round trip on
2026-10-07.) So: liquid blocks are counted on their own, the tag form is counted
with liquid blocks and script/style removed, and the JS goes to `node --check`.

    python tools/validate_snippet.py [path]
"""
import os
import re
import subprocess
import sys
import tempfile

DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "..", "theme", "snippets", "clx-qty-break.liquid")

PAIRS = ["if", "unless", "for", "case", "comment", "raw", "capture", "form", "tablerow"]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    src = open(path, encoding="utf-8").read()
    print("%s  %d B" % (os.path.abspath(path), len(src.encode())))

    bad = []

    # --- 1. bare form, inside {%- liquid -%} blocks only ---
    blocks = re.findall(r"\{%-?\s*liquid\b(.*?)-?%\}", src, re.S)
    bare = {}
    for k in PAIRS:
        bare[k] = bare.get(k, 0)
        bare["end" + k] = bare.get("end" + k, 0)
    for blk in blocks:
        for line in blk.splitlines():
            w = re.split(r"[\s]", line.strip(), 1)[0]
            if w in bare:
                bare[w] += 1

    # --- 2. tag form, with liquid blocks AND script/style stripped ---
    stripped = re.sub(r"\{%-?\s*liquid\b.*?-?%\}", "", src, flags=re.S)
    stripped = re.sub(r"<script>.*?</script>", "", stripped, flags=re.S)
    stripped = re.sub(r"<style>.*?</style>", "", stripped, flags=re.S)
    tag = {}
    for k in PAIRS:
        tag[k] = len(re.findall(r"\{%-?\s*" + k + r"\b", stripped))
        tag["end" + k] = len(re.findall(r"\{%-?\s*end" + k + r"\b", stripped))

    print("\nLiquid balance            tag form    bare form     total")
    for k in PAIRS:
        o, c = tag[k], tag["end" + k]
        bo, bc = bare[k], bare["end" + k]
        if not (o or c or bo or bc):
            continue
        to, tc = o + bo, c + bc
        ok = to == tc
        if not ok:
            bad.append("liquid:" + k)
        print("  %-10s %12s %12s %9s   %s"
              % (k, "%d/%d" % (o, c), "%d/%d" % (bo, bc), "%d/%d" % (to, tc),
                 "OK" if ok else "MISMATCH"))
    print("  %-10s %d blocks" % ("liquid", len(blocks)))

    # --- 3. every script block through node --check ---
    scripts = re.findall(r"<script>\n(.*?)\n</script>", src, re.S)
    print("\nnode --check (%d script blocks):" % len(scripts))
    for i, js in enumerate(scripts):
        # Liquid output inside JS has to become valid JS first
        clean = re.sub(r"\{\{\s*qb_sid\s*\|\s*json\s*\}\}", '"SID"', js)
        clean = re.sub(r"\{\{.*?\}\}", "0", clean)
        fd, f = tempfile.mkstemp(suffix=".js")
        os.close(fd)
        open(f, "w", encoding="utf-8").write(clean)
        r = subprocess.run(["node", "--check", f], capture_output=True, text=True)
        os.unlink(f)
        print("  block %d  %s" % (i + 1, "OK" if r.returncode == 0
                                  else "FAIL\n" + r.stdout + r.stderr))
        if r.returncode != 0:
            bad.append("js:%d" % (i + 1))

    # --- 4. invariants the owner has asked for in writing ---
    inv = [
        ("never renders on the packs PDP",
         "ultrasculpt-high-rise-pocket-legging-packs" in src),
        ("pack-template guard present", "qb_ts contains 'pack'" in src),
        ("deny check gates qb_show", "qb_denied == false" in src),
        ("no stale 2-handle allowlist",
         "ultrasculpt-everyday-legging-b2g1f-49-95" not in src),
    ]
    print("\ninvariants:")
    for name, ok in inv:
        print("  %-34s %s" % (name, "OK" if ok else "FAIL"))
        if not ok:
            bad.append(name)

    if bad:
        print("\nFAILED: " + ", ".join(bad))
        sys.exit(1)
    print("\nall static checks passed")


if __name__ == "__main__":
    main()
