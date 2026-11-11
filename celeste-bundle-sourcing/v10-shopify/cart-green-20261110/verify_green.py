# -*- coding: utf-8 -*-
"""Do the bag and the V10 page now compute the SAME green?

Cart writes are 429d, but the bag's markup and stylesheet are present on the product page,
so the token can be read where it actually resolves - in the browser - rather than trusted
from the file.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0?no_popup=1")
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_context(viewport={"width": 1440, "height": 900}).new_page()
    pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
    pg.wait_for_timeout(4500)
    r = pg.evaluate("""()=>{
      const hex=c=>{const m=(c||'').match(/[\d.]+/g);
        return m&&m.length>=3?'#'+m.slice(0,3).map(n=>Math.round(+n).toString(16)
          .padStart(2,'0')).join('').toUpperCase():(c||'').trim().toUpperCase();};
      const bag=document.querySelector('.sb-cart');
      const v10=document.querySelector('.clx-v10.clx-sqp');
      const sheet=[...document.styleSheets].map(s=>s.href||'').filter(h=>h.includes('sb-cart.css'))[0]||null;
      return {
        bagFound: !!bag,
        bagGreen: bag?hex(getComputedStyle(bag).getPropertyValue('--sb-green')):null,
        v10Green: v10?hex(getComputedStyle(v10).getPropertyValue('--v10-accent')):null,
        bannerBg: hex(getComputedStyle(document.querySelector('.clx-annc')).backgroundColor),
        sheetUrl: sheet};}""")
    for k, v in r.items():
        print("  %-9s %s" % (k, v))
    same = r["bagGreen"] and r["bagGreen"] == r["v10Green"] == r["bannerBg"]
    print("\n  %s" % ("PASS - the bag, the V10 token and the rendered banner are all %s"
                      % r["bagGreen"] if same else "FAIL - they differ"))
    br.close()
