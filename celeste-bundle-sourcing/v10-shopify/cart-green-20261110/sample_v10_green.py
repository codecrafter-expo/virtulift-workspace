# -*- coding: utf-8 -*-
"""Read the greens the V10 page actually RENDERS, not the ones its stylesheet declares."""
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
    out = pg.evaluate("""()=>{
      const hex=c=>{const m=(c||'').match(/\d+/g);
        return m&&m.length>=3 ? '#'+m.slice(0,3).map(n=>(+n).toString(16)
          .padStart(2,'0')).join('').toUpperCase() : c;};
      const root=document.querySelector('.clx-v10.clx-sqp');
      const cs=root?getComputedStyle(root):null;
      const pick=(sel,prop)=>{const e=document.querySelector(sel);
        return e?hex(getComputedStyle(e)[prop]):null;};
      return {
        varAccent: cs?cs.getPropertyValue('--v10-accent').trim():null,
        varBright: cs?cs.getPropertyValue('--v10-bright').trim():null,
        varSoft:   cs?cs.getPropertyValue('--v10-soft').trim():null,
        bannerBg:  pick('.clx-annc','backgroundColor'),
        atcBg:     pick('[data-clx-atc]','backgroundColor'),
        offerPill: pick('.clx-pair__offer','backgroundColor'),
        pairNum:   pick('.clx-pair__num','backgroundColor'),
        headingFg: pick('.clx-sq-t2','color'),
      };}""")
    for k, v in out.items():
        print("  %-11s %s" % (k, v))
    br.close()
