# -*- coding: utf-8 -*-
"""Is the purple shell suppressed from the FIRST paint on V10 now?

Samples at commit - the moment the first bytes land, before the page has parsed - which is
the window the flash lived in. Throttles the network so that window is wide enough to catch
rather than hoping to be lucky. V3 is the control: it was always correct.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

URLS = [
    ("V10 (was flashing)", "https://celestelamour.com/products/"
                           "ultrasculpt-high-waisted-tummy-control-leggings-v10-0"),
    ("V3  (control)",      "https://celestelamour.com/products/"
                           "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"),
]
PROBE = """()=>{
  const hex=c=>{const m=(c||'').match(/[\d.]+/g);
    return m&&m.length>=3?'#'+m.slice(0,3).map(n=>Math.round(+n).toString(16)
      .padStart(2,'0')).join('').toUpperCase():c;};
  const g=document.querySelector('.shopify-section-group-header-group');
  return {guard: !!document.getElementById('hl-first-paint'),
          groupPresent: !!g,
          groupDisplay: g?getComputedStyle(g).display:null,
          groupHeight: g?Math.round(g.getBoundingClientRect().height):null,
          bodyBg: document.body?hex(getComputedStyle(document.body).backgroundColor):'(no body yet)'};}"""

with sync_playwright() as p:
    br = p.chromium.launch()
    for label, url in URLS:
        ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                             has_touch=True)
        pg = ctx.new_page()
        cdp = ctx.new_cdp_session(pg)
        cdp.send("Network.emulateNetworkConditions", {   # widen the flash window
            "offline": False, "latency": 150,
            "downloadThroughput": 400 * 1024 / 8, "uploadThroughput": 400 * 1024 / 8})
        pg.goto(url, wait_until="commit", timeout=120000)
        early = pg.evaluate(PROBE)
        try:
            pg.wait_for_selector("body", timeout=15000)
        except Exception:
            pass
        firstPaint = pg.evaluate(PROBE)
        pg.screenshot(path="flash-%s-early.png" % label.split()[0])
        pg.wait_for_timeout(6000)
        late = pg.evaluate(PROBE)
        print("\n%s" % label)
        for when, s in (("at commit", early), ("body exists", firstPaint),
                        ("after 6s", late)):
            print("   %-10s guard=%-5s group=%-5s display=%-6s h=%-5s body=%s"
                  % (when, s["guard"], s["groupPresent"], s["groupDisplay"],
                     s["groupHeight"], s["bodyBg"]))
        ok = firstPaint["guard"] and (firstPaint["groupDisplay"] in (None, "none")
                                      or not firstPaint["groupPresent"]
                                      or firstPaint["groupHeight"] == 0)
        print("   => %s" % ("PASS - no purple shell at first paint"
                            if ok else "FAIL - the shell can still paint"))
        ctx.close()
    br.close()
