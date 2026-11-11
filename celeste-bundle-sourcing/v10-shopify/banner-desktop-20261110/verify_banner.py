# -*- coding: utf-8 -*-
"""Does the promo bar still float on desktop, and is the phone untouched?

The real claim is behavioural, so this scrolls the page and checks whether the bar MOVES
with it rather than only reading a computed style.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0?no_popup=1")
PROBE = """()=>{
  const b=document.querySelector('.clx-annc');
  if(!b) return {found:false};
  const r=b.getBoundingClientRect(), cs=getComputedStyle(b);
  const sec=b.closest('.clx-sqp');
  return {found:true, position:cs.position, top:Math.round(r.top),
          width:Math.round(r.width), vw:innerWidth,
          fullBleed: Math.round(r.width)>=innerWidth-2,
          secPadTop: sec?getComputedStyle(sec).paddingTop:null,
          scrollY:Math.round(scrollY)};}"""

with sync_playwright() as p:
    br = p.chromium.launch()
    for label, vp, mobile in (("desktop 1440", {"width": 1440, "height": 900}, False),
                              ("phone 390", {"width": 390, "height": 844}, True)):
        ctx = br.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile)
        pg = ctx.new_page()
        r = pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        if r.status != 200:
            print("%-13s page HTTP %s - NO RESULT" % (label, r.status))
            ctx.close()
            continue
        pg.wait_for_timeout(4000)
        a = pg.evaluate(PROBE)
        if not a["found"]:
            print("%-13s no .clx-annc on the page" % label)
            ctx.close()
            continue
        pg.evaluate("scrollTo(0,900)")
        pg.wait_for_timeout(900)
        b = pg.evaluate(PROBE)
        moved = a["top"] - b["top"]          # how far the bar travelled with the page
        print("\n%s  (scrolled %dpx)" % (label, b["scrollY"]))
        print("   position   : %s" % b["position"])
        print("   top        : %d -> %d   (bar moved %dpx with the page)"
              % (a["top"], b["top"], moved))
        print("   width      : %d of %d viewport   full-bleed=%s"
              % (b["width"], b["vw"], b["fullBleed"]))
        print("   section pad-top: %s" % b["secPadTop"])
        if not mobile:
            ok = b["position"] == "static" and moved >= 800
            print("   => %s" % ("PASS - in the flow, scrolls away with the page" if ok
                                else "FAIL - still pinned"))
        else:
            ok = b["position"] == "fixed" and abs(moved) < 20
            print("   => %s" % ("PASS - phone unchanged, still pinned" if ok
                                else "FAIL - phone changed"))
        pg.screenshot(path="banner-%s.png" % label.split()[0])
        ctx.close()
    br.close()
