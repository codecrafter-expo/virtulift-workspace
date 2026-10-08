"""Dry-run audit/patch_v3_images.py on a COPY of theme/snippets/clx-pack.next.liquid (the real file is never written),
then check what it produced:
  1. every edit matches exactly once; a second run skips them all (idempotent);
  2. both products' defaults parse as JSON once Liquid renders them, each photo on the kit job with the same colours,
     custom_image / custom_image6 on the product's Custom Pack photo;
  3. every asset the patch references is one of the 24 tile JPEGs uploaded to the dev theme;
  4. the <script> passes `node --check` (the lead's check: {{ pk_sid | json }} -> "x"), before and after;
  5. the <style> block's braces still balance.
Writes heroimg/clx-pack.next.dryrun.liquid, heroimg/patch_v3_images.diff, heroimg/_check_images*.js.
"""
import contextlib, difflib, io, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(HERE)
ROOT = os.path.dirname(AUDIT)
SRC = os.path.join(ROOT, "theme", "snippets", "clx-pack.next.liquid")
COPY = os.path.join(HERE, "clx-pack.next.dryrun.liquid")
KIT = "C:/Users/keita/OneDrive/Desktop/celeste-pack-hero-kit"
TAG = re.compile(r"\{\{ '([^']+)' \| asset_url \| json \}\}")
HANDLES = {"ultrasculpt-everyday-legging-b2g1f-49-95": ("ultrasculpt", "us"),
           "lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings": ("scrunch", "sc")}
sys.path.insert(0, AUDIT)


def run_patch():
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            P.main()
    except SystemExit as e:
        print(buf.getvalue()); raise SystemExit("PATCH FAILED: %s" % e)
    return buf.getvalue()


def js_check(text, name):
    s = text.index("\n<script>\n") + len("\n<script>\n")
    js = text[s:text.rindex("</script>")].replace("{{ pk_sid | json }}", '"x"')
    left = re.findall(r"\{\{.*?\}\}|\{%.*?%\}", js)
    path = os.path.join(HERE, name)
    open(path, "w", encoding="utf-8", newline="").write(js)
    r = subprocess.run(["node", "--check", path], capture_output=True, text=True)
    return r.returncode, (r.stderr or "").strip()[:400], left


def braces(text):
    css = text[text.index("\n<style>") : text.index("</style>")]
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return css.count("{"), css.count("}")


shutil.copyfile(SRC, COPY)
import patch_v3 as P            # noqa: E402
import patch_v3_images          # noqa: E402,F401  (registers its edits in P.E)
P.F = COPY
edits = list(P.E)
print("target copy:", COPY, "(%d bytes, same as %s)" % (os.path.getsize(COPY), os.path.relpath(SRC, ROOT)))

out1 = run_patch(); print(out1.rstrip())
assert out1.count("  ok   ") == len(edits), "not every edit applied"
out2 = run_patch()
assert out2.count("skip (already applied)") == len(edits), "second run was not a no-op:\n" + out2
print("second run: all %d edits skip (already applied) - idempotent" % len(edits))

before = open(SRC, encoding="utf-8").read()
after = open(COPY, encoding="utf-8").read()
open(os.path.join(HERE, "patch_v3_images.diff"), "w", encoding="utf-8", newline="").write(
    "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), "clx-pack.next.liquid", "clx-pack.next.liquid (patched)", n=1)))

# 2 + 3: the defaults, as Liquid will render them
jobs = [j for j in json.load(open(os.path.join(KIT, "jobs.json"), encoding="utf-8"))["jobs"] if j.get("phase") == 1]
uploaded = {f for f in os.listdir(os.path.join(KIT, "outputs", "tiles")) if f.endswith(".jpg")}
blk = after[after.index('"defaults": {%- case pk_p.handle -%}'):after.index("{%- else -%}null")]
parts = re.split(r"\{%- when '([^']+)' -%\}", blk)[1:]
refs = []
for handle, body in zip(parts[0::2], parts[1::2]):
    prod, short = HANDLES[handle]
    refs += TAG.findall(body)
    rendered = TAG.sub(lambda m: json.dumps("//celestelamour.com/cdn/shop/t/68/assets/" + m.group(1) + "?v=1"), body)
    assert "{{" not in rendered and "{%" not in rendered, "unrendered Liquid left in the defaults"
    d = json.loads(rendered.strip())
    for key, n, chat in (("presets", 3, "3PACK"), ("presets6", 6, "6PACK")):
        kj = [j for j in jobs if j["product"] == prod and j["chat"].endswith(chat)]
        assert len(kj) == len(d[key])
        for i, (e, j) in enumerate(zip(d[key], kj)):
            want = "clx-pack-%s-%s.jpg" % (short, os.path.basename(j["output"])[:-4].split("-", 2)[2])
            got = e["image"].split("/assets/")[1].split("?")[0]
            cyc = [e["colours"][k % len(e["colours"])] for k in range(n)]
            assert got == want and cyc == j["colours_back_to_front"], (prod, key, i, got, want)
            print("  %-2s %-8s #%d %-34s = %-12s %s" % (short, key, i, got, j["job"], ", ".join(e["colours"])))
    for k in ("custom_image", "custom_image6"):
        assert d[k].split("/assets/")[1].split("?")[0] == "clx-pack-%s-custom.jpg" % short
    print("  %-2s custom_image = custom_image6 = clx-pack-%s-custom.jpg" % (short, short))
missing = sorted(set(refs) - uploaded)
print("asset references: %d (%d distinct), all among the 24 uploaded: %s" % (len(refs), len(set(refs)), not missing))
assert not missing, missing
assert len(set(refs)) == 24

# 4 + 5
for label, text, name in (("before", before, "_check_images_before.js"), ("after", after, "_check_images.js")):
    rc, err, left = js_check(text, name)
    ob, cb = braces(text)
    print("node --check %-6s: %s%s | leftover Liquid in JS: %s | <style> braces %d/%d" % (
        label, "PASS" if rc == 0 else "FAIL", (" " + err) if rc else "", left or "none", ob, cb))
    assert rc == 0 and not left and ob == cb
print("\nDRY RUN OK - %d edits; the real clx-pack.next.liquid was not touched." % len(edits))
