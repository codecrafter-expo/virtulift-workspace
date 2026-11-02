"""Phase 6 - compare the shipped offer module against the approved local reference.

Measures the same boxes in both and reports the deltas, so "it looks like the mockup" is
a number rather than an impression. The reference is served from the packaged frozen copy
on port 8772 (8770 and 8771 are the owner's and are never touched).

The storefront side is tagged CelesteQAbot and is read-only.
"""
import json
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
EV = ROOT / "build" / "evidence"
REF_DIR = ROOT / "package" / "offer-reference"
if not REF_DIR.exists():
    REF_DIR = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing"
                           r"\v6-claude-handoff\package\offer-reference")

HOST = "https://5k20rb-1r.myshopify.com"
THEME = "146906644531"
PRODUCT = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
PORT = 8772

IPHONE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
             "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")
DESKTOP_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/140.0.0.0 Safari/537.36")

# reference selector -> shipped selector
PAIRS = [
    ("art", ".bundle-art", ".usv6-art"),
    ("paid_stack", ".paid-stack", ".usv6-stack--paid"),
    ("paid_img", ".paid-stack img", ".usv6-stack--paid img"),
    ("paid_caption", ".paid-stack small", ".usv6-stack--paid small"),
    ("free_stack", ".free-stack", ".usv6-stack--free"),
    ("plus", ".offer-plus", ".usv6-plus"),
    ("title", ".offercopy strong", ".usv6-copy strong"),
    ("unit", ".unitprice", ".usv6-unit"),
    ("total", ".offerprice", ".usv6-total"),
    ("badge", ".badge", ".usv6-badge"),
]

MEASURE = """
(sel) => {
  const e = document.querySelector(sel);
  if (!e) return null;
  const c = getComputedStyle(e), r = e.getBoundingClientRect();
  return {w: +r.width.toFixed(1), h: +r.height.toFixed(1),
          fs: parseFloat(c.fontSize), fw: c.fontWeight, of: c.objectFit};
}
"""


def measure(page, selectors):
    return {name: page.evaluate(MEASURE, sel) for name, sel in selectors}


def main():
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1",
         "--directory", str(REF_DIR)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2.5)
    out = {}
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            for label, (w, h, mob, ua) in {
                "390": (390, 844, True, IPHONE_UA),
                "1440": (1440, 1000, False, DESKTOP_UA),
            }.items():
                ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=mob,
                                    has_touch=mob, user_agent=celeste_qa_ua.tag(ua))
                page = ctx.new_page()

                page.goto(f"http://127.0.0.1:{PORT}/" + ("?view=mobile" if mob else ""),
                          wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(2500)
                ref = measure(page, [(n, s) for n, s, _ in PAIRS])
                page.locator(".offer").first.screenshot(path=str(EV / "screens" / f"reference-card-{w}.png"))

                page.goto(f"{HOST}/?preview_theme_id={THEME}", wait_until="domcontentloaded", timeout=120000)
                # Shopify edge-caches the product HTML, which can still point at a previous
                # version of the asset; a unique query parameter forces a fresh render.
                page.goto(f"{HOST}/products/{PRODUCT}?view=square-hero-v6&_cb={int(time.time())}",
                          wait_until="domcontentloaded", timeout=120000)
                page.wait_for_timeout(5000)
                env = page.evaluate(
                    "() => ({root: getComputedStyle(document.getElementById('usv6')).fontSize,"
                    " col: Math.round(document.getElementById('usv6').getBoundingClientRect().width),"
                    " css: [...document.styleSheets].map(s => s.href || '')"
                    "        .filter(h => h.includes('us-v6-offer.css'))[0] || null})")
                print(f"   [{label}px] module column={env['col']}px root font={env['root']} "
                      f"css={(env['css'] or '').split('/')[-1]}")
                got = measure(page, [(n, s) for n, _, s in PAIRS])
                page.locator(".usv6-offer").first.screenshot(path=str(EV / "screens" / f"shipped-card-{w}.png"))

                rows = {}
                for name, _, _ in PAIRS:
                    a, bb = ref.get(name), got.get(name)
                    if not a or not bb:
                        rows[name] = {"reference": a, "shipped": bb, "note": "missing on one side"}
                        continue
                    rows[name] = {
                        "reference": a, "shipped": bb,
                        "dw": round(bb["w"] - a["w"], 1),
                        "dh": round(bb["h"] - a["h"], 1),
                        "dfs": round(bb["fs"] - a["fs"], 1),
                        "object_fit_match": a["of"] == bb["of"],
                    }
                out[label] = rows
                ctx.close()
            b.close()
    finally:
        server.terminate()

    (EV / "reference-diff.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for label, rows in out.items():
        print(f"== {label}px  (shipped minus reference)")
        for name, r in rows.items():
            if "dw" not in r:
                print(f"   {name:14} {r['note']}")
                continue
            print(f"   {name:14} dw={r['dw']:>7} dh={r['dh']:>6} dfont={r['dfs']:>5} "
                  f"object-fit={'same' if r['object_fit_match'] else 'DIFFERS'}")
    print("wrote", EV / "reference-diff.json")


if __name__ == "__main__":
    main()
