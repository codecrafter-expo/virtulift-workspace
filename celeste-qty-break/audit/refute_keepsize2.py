# Case B re-test with time sampling: does the form input actually become the TARGET variant id?
# trueclassictees.com only - no Celeste request, so no CelesteQAbot tag needed.
import asyncio, json, re
from playwright.async_api import async_playwright

URL = "https://www.trueclassictees.com/products/the-staple-6-pack"
DESKTOP = dict(viewport={"width": 1440, "height": 900}, device_scale_factor=1,
               user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36")

SWEEP = """() => {
  for (const s of ['#shopify-pc__banner__btn-decline','button[data-testid="decline-button"]']) {
    const b = document.querySelector(s); if (b) { try { b.click(); } catch (e) {} }
  }
  const vw = innerWidth, vh = innerHeight;
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (cs.position !== 'fixed' && cs.position !== 'sticky') continue;
    const z = parseInt(cs.zIndex) || 0, r = el.getBoundingClientRect();
    const cls = (el.id || '') + ' ' + ((el.className && el.className.baseVal === undefined) ? el.className : '');
    if (((r.width * r.height > vw * vh * 0.25) && z >= 10) ||
        (/klaviyo|attentive|postscript|privy|popup|gorgias|chat|userway|wheel/i.test(cls) && z >= 10)) {
      el.style.setProperty('display', 'none', 'important');
    }
  }
  document.documentElement.style.overflow = ''; document.body.style.overflow = '';
}"""

STATE = """() => {
  const pi = document.querySelector('product-info');
  const forms = Array.from(document.querySelectorAll('product-form form'));
  const disp = pi.querySelector('.js-selected-size-display');
  return {
    dsSize: pi.dataset.selectedSize,
    dsProductId: pi.dataset.productId,
    dsHandle: pi.dataset.productHandle,
    dsVariantId: pi.dataset.variantId,
    dsUrl: pi.dataset.url,
    formIds: forms.map(f => (f.querySelector('input[name="id"]') || {}).value),
    atcDisabled: Array.from(document.querySelectorAll('product-form button[type="submit"]')).map(b => b.disabled),
    atcText: Array.from(document.querySelectorAll('product-form button[type="submit"] .js-button-text')).map(b => b.textContent.trim()),
    display: disp ? disp.textContent.trim() : null,
    checked: Array.from(pi.querySelectorAll('variant-selects input:checked')).map(i => i.value),
    lengthChecked: Array.from(document.querySelectorAll('input[name="product-style-alternative_length_family"]'))
                        .filter(i => i.checked).map(i => i.value),
    href: location.href,
  };
}"""


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch(headless=True)
        ctx = await br.new_context(**DESKTOP)
        pg = await ctx.new_page()
        reqs = []
        pg.on("request", lambda r: reqs.append(r.url) if "section_id=" in r.url else None)
        await pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_timeout(6000)
        await pg.evaluate(SWEEP)
        await pg.wait_for_timeout(500)

        res = {}
        await pg.evaluate("""(sz) => {
          const pi = document.querySelector('product-info');
          for (const vs of Array.from(pi.querySelectorAll('variant-selects')).filter(e => !e.closest('t-custom-pack'))) {
            for (const inp of vs.querySelectorAll('.liquid-pdp__variant-selector-buttons input')) {
              if (inp.value === sz) { (inp.closest('label') || inp).click(); }
            }
          }
        }""", "3XL")
        await pg.wait_for_timeout(4000)
        res["before"] = await pg.evaluate(STATE)

        reqs.clear()
        res["clicked"] = await pg.evaluate("""() => {
          for (const i of document.querySelectorAll('input[name="product-style-alternative_length_family"]')) {
            const lb = i.closest('label');
            if ((((lb && lb.innerText) || '') + ' ' + i.value).toLowerCase().indexOf('short') !== -1 && !i.checked) {
              (lb || i).click(); return i.value;
            }
          }
          return null;
        }""")

        res["samples"] = []
        for t in (2, 4, 7, 11, 16, 22):
            await pg.wait_for_timeout((t - (res["samples"][-1]["t"] if res["samples"] else 0)) * 1000)
            s = await pg.evaluate(STATE)
            s["t"] = t
            res["samples"].append(s)
        res["requests"] = list(reqs)
        res["variant_params"] = [re.search(r"variant=(\d+)", u).group(1) for u in reqs if "variant=" in u]

        json.dump(res, open("refute_keepsize2.json", "w", encoding="utf-8"), indent=1)
        b = res["before"]
        print("clicked length ->", res["clicked"])
        print("requests:", res["requests"])
        print("variant params:", res["variant_params"])
        print("BEFORE: dsSize=%r dsPid=%s dsHandle=%s dsVariantId=%s formIds=%s atcDis=%s disp=%r checked=%s lenChecked=%s"
              % (b["dsSize"], b["dsProductId"], b["dsHandle"], b["dsVariantId"], b["formIds"],
                 b["atcDisabled"], b["display"], b["checked"], b["lengthChecked"]))
        for s in res["samples"]:
            print("t=%2ds dsSize=%r dsPid=%s dsHandle=%-34s dsVariantId=%-16s formIds=%s atcDis=%s atcText=%s disp=%r checked=%s lenChecked=%s href=%s"
                  % (s["t"], s["dsSize"], s["dsProductId"], s["dsHandle"], s["dsVariantId"], s["formIds"],
                     s["atcDisabled"], s["atcText"], s["display"], s["checked"], s["lengthChecked"], s["href"]))
        await br.close()

asyncio.run(main())
