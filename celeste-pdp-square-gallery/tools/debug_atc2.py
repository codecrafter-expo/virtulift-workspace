# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "?preview_theme_id=146535022643&no_popup=1")

CHECK = r"""() => {
  const root = document.querySelector('[data-clx-pair]');
  const sid = root.getAttribute('data-section-id');
  const atc = document.getElementById('pdp-add-to-bag-' + sid);
  let selOk = null, escErr = null;
  try { selOk = !!atc.closest('#pdp-add-to-bag-' + CSS.escape(sid)); }
  catch (e) { escErr = String(e); }
  const form = atc ? atc.closest('form') : null;
  return {
    sid: sid,
    atcTag: atc ? atc.tagName + '.' + atc.className.slice(0, 60) : null,
    atcType: atc ? atc.getAttribute('type') : null,
    atcDisabled: atc ? atc.disabled : null,
    closestWorks: selOk, escapeError: escErr,
    escaped: CSS.escape(sid),
    inForm: !!form, formAction: form ? form.getAttribute('action') : null,
    readyFlag: root.getAttribute('data-clx-ready'),
  };
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
        await pg.wait_for_timeout(4000)
        print(json.dumps(await pg.evaluate(CHECK), indent=1))
        # does a document-capture listener registered NOW see the click?
        await pg.evaluate("window.__saw=[];document.addEventListener('click',"
                          "function(e){window.__saw.push(e.target.id||e.target.className);},true)")
        sid = await pg.evaluate("document.querySelector('[data-clx-pair]').getAttribute('data-section-id')")
        await pg.locator("#pdp-add-to-bag-" + sid).click()
        await pg.wait_for_timeout(1500)
        print("document-capture saw:", await pg.evaluate("window.__saw"))
        await br.close()

asyncio.run(main())
