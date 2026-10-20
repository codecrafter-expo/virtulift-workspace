# -*- coding: utf-8 -*-
"""Reproduce the misalignment with the longest colour names, and check the
installment line and the delivery-date strip."""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "-v3-0?preview_theme_id=146535022643&no_popup=1")

PICK = ("() => { ['paid','free'].forEach(function (role, i) {"
        " var want = i ? 'Grass Grey Green' : 'Volcanic Ash';"
        " var b = document.querySelector('[data-clx-card=\"' + role + '\"]"
        "[data-clx-colour=\"' + want + '\"]'); if (b) b.click(); }); }")

PROBE = ("() => {"
         " var r = function (e) { if (!e) return null; var b = e.getBoundingClientRect();"
         "   return {y: Math.round(b.top), h: Math.round(b.height), w: Math.round(b.width)}; };"
         " var labs = Array.prototype.slice.call("
         "   document.querySelectorAll('.clx-pair--alo .clx-pair__lab'));"
         " var stages = Array.prototype.slice.call("
         "   document.querySelectorAll('.clx-pair--alo .clx-alo__stage'));"
         " var inst = document.querySelector('.clx-instal');"
         " var eta = document.querySelector('.clx-ship__eta');"
         " return {"
         "  labels: labs.map(function (l) { return {"
         "    text: l.textContent.split(String.fromCharCode(10)).join(' ').trim(),"
         "    y: r(l).y, h: r(l).h, ws: getComputedStyle(l).whiteSpace,"
         "    scrollW: l.scrollWidth, clientW: l.clientWidth}; }),"
         "  stages: stages.map(r),"
         "  level: stages.length === 2 && Math.abs(r(stages[0]).y - r(stages[1]).y) < 2,"
         "  installments: inst ? {text: inst.textContent.trim(), y: r(inst).y} : 'MISSING',"
         "  eta: eta ? {text: eta.textContent.split(String.fromCharCode(10)).join(' ').trim(),"
         "    h: r(eta).h, bg: getComputedStyle(eta).backgroundColor,"
         "    justify: getComputedStyle(eta).justifyContent,"
         "    fs: getComputedStyle(eta).fontSize} : 'MISSING'}; }")


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
        await pg.wait_for_timeout(5500)
        await pg.evaluate(PICK)
        await pg.wait_for_timeout(2500)
        print(json.dumps(await pg.evaluate(PROBE), indent=1, ensure_ascii=False))
        await br.close()

asyncio.run(main())
