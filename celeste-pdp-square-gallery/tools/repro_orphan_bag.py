# -*- coding: utf-8 -*-
"""Build the bag from the owner's screenshot - one real pair plus two ORPHAN free lines -
and compare what the bag DISPLAYS against what checkout CHARGES.

An orphan is a `_sb_free` line whose `_sb_set` holds no `_sb_pair:1` partner, which is
what you get by removing the paid half of a pair, or by adding from a page that only ever
wrote the free line.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json, time  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

import os
THEME = os.environ.get("CLX_THEME", "")
PV = ("&preview_theme_id=" + THEME) if THEME else ""
URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v3-0?no_popup=1&cb=%d" + PV)

BUILD = """async () => {
  await fetch('/cart/clear.js', {method:'POST'});
  var vs = JSON.parse(document.getElementById(
    'ProductJson-' + document.querySelector('[data-clx-pair]')
      .getAttribute('data-section-id')).textContent);
  var pick = function (colour) {
    return (vs.find(function (v) {
      return v.available && (v.option1 === colour || (v.title||'').indexOf(colour) === 0);
    }) || vs.find(function (v) { return v.available; })).id;
  };
  var items = [
    {id: pick('Black'), quantity: 1,
     properties: {_sb_set:'setA', _sb_pair:'1', _sb_offer:'b1g1f'}},
    {id: pick('Black'), quantity: 1,
     properties: {_sb_set:'setA', _sb_pair:'2', _sb_free:'1', _sb_offer:'b1g1f'}},
    {id: pick('Volcanic Ash'), quantity: 1,
     properties: {_sb_set:'setB', _sb_pair:'2', _sb_free:'1', _sb_offer:'b1g1f'}},
    {id: pick('Carbon'), quantity: 1,
     properties: {_sb_set:'setC', _sb_pair:'2', _sb_free:'1', _sb_offer:'b1g1f'}}
  ];
  await fetch('/cart/add.js', {method:'POST',
    headers:{'Content-Type':'application/json'}, body: JSON.stringify({items: items})});
  var c = await (await fetch('/cart.js')).json();
  return {count: c.item_count, total: c.total_price,
          lines: c.items.map(function (i) {
            var p = i.properties || {};
            return {t: i.variant_title, line: i.final_line_price,
                    set: p._sb_set, pair: p._sb_pair, free: p._sb_free || ''}; })};
}"""

SHOWN = """() => {
  var t = (document.body.innerText || '');
  var free = t.split('FREE').length - 1;
  var i = t.indexOf('Total');
  var area = i > -1 ? t.slice(i, i + 40).split(String.fromCharCode(10)).join(' ') : null;
  return {freeBadges: free, totalArea: area};
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL % int(time.time()), wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=60000)
        await pg.wait_for_timeout(7000)
        c = await pg.evaluate(BUILD)
        print("bag built: %d items, Shopify cart.js total $%.2f"
              % (c["count"], c["total"] / 100.0))
        for l in c["lines"]:
            print("   %-28s $%6.2f  set=%s pair=%s free=%s"
                  % ((l["t"] or "")[:28], l["line"] / 100.0, l["set"], l["pair"], l["free"]))

        await pg.goto("https://celestelamour.com/cart?no_popup=1" + PV,
                      wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(7000)
        s = await pg.evaluate(SHOWN)
        print("\nwhat the BAG shows : %s   (%d FREE badges)"
              % (s["totalArea"], s["freeBadges"]))
        await pg.screenshot(path="shots/orphan_bag.png")

        await pg.goto("https://celestelamour.com/checkout",
                      wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(9000)
        t = [x.strip() for x in (await pg.evaluate("() => document.body.innerText")).split("\n")
             if x.strip() and ("Total" in x or "$" in x or "Discount" in x)]
        print("what CHECKOUT charges:")
        for x in t[:8]:
            print("   ", x)
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await br.close()


asyncio.run(main())
