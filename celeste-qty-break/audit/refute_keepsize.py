# Adversarial check of the "SIZE is preserved across the switch" claim.
# trueclassictees.com is not a Celeste store, so no CelesteQAbot tag is required.
# No request to celestelamour.com / 5k20rb-1r.myshopify.com is made by this script.
import asyncio, json, re
from playwright.async_api import async_playwright

URL = "https://www.trueclassictees.com/products/the-staple-6-pack"
VPS = {
    "d": dict(viewport={"width": 1440, "height": 900}, device_scale_factor=1,
              user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"),
    "m": dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
              user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
                         "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"),
}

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
  const form = pi && pi.querySelector('product-form form');
  const vsAll = Array.from(pi.querySelectorAll('variant-selects'));
  const disp = pi.querySelector('.js-selected-size-display');
  return {
    datasetSelectedSize: pi.dataset.selectedSize,
    getterSelectedSize: Array.from(pi.querySelectorAll('variant-selects input:checked')).map(i => i.value).join(' / ') || null,
    productId: pi.dataset.productId,
    productHandle: pi.dataset.productHandle,
    datasetVariantId: pi.dataset.variantId,
    formVariantInput: form ? (form.querySelector('input[name="id"]') || {}).value : null,
    sizeDisplay: disp ? disp.textContent.trim() : null,
    variantSelectsCount: vsAll.length,
    checkedPerVS: vsAll.map(vs => Array.from(vs.querySelectorAll('input:checked')).map(i => i.value)),
  };
}"""

RAIL = """() => {
  const pi = document.querySelector('product-info');
  const vs = Array.from(pi.querySelectorAll('variant-selects')).filter(el => !el.closest('t-custom-pack'))[0];
  if (!vs) return [];
  return Array.from(vs.querySelectorAll('.liquid-pdp__variant-selector-buttons input')).map(i => ({
    v: i.value,
    disabled: i.disabled || i.getAttribute('aria-disabled') === 'true' || i.classList.contains('disabled')
  }));
}"""

LENGTHS = """() => Array.from(document.querySelectorAll('input[name="product-style-alternative_length_family"]')).map(i => {
  const lb = i.closest('label');
  return { pid: i.dataset.productId, value: i.value, checked: i.checked,
           label: lb ? lb.innerText.trim().split('\\n')[0] : null };
})"""

PICK = """(sz) => {
  const pi = document.querySelector('product-info');
  const vss = Array.from(pi.querySelectorAll('variant-selects')).filter(el => !el.closest('t-custom-pack'));
  let n = 0;
  for (const vs of vss) {
    for (const inp of vs.querySelectorAll('.liquid-pdp__variant-selector-buttons input')) {
      if (inp.value === sz) { const lb = inp.closest('label') || inp; lb.click(); n++; }
    }
  }
  return n;
}"""

SWITCH = """(sub) => {
  const ins = Array.from(document.querySelectorAll('input[name="product-style-alternative_length_family"]'));
  for (const i of ins) {
    const lb = i.closest('label');
    const txt = ((lb && lb.innerText) || '') + ' ' + (i.value || '');
    if (txt.toLowerCase().indexOf(sub.toLowerCase()) !== -1 && !i.checked) {
      (lb || i).click();
      return { pid: i.dataset.productId, value: i.value };
    }
  }
  return null;
}"""


async def run(vp, size_to_pick, target_substr, out):
    async with async_playwright() as pw:
        br = await pw.chromium.launch(headless=True)
        ctx = await br.new_context(**VPS[vp])
        pg = await ctx.new_page()
        reqs = []
        pg.on("request", lambda r: reqs.append(r.url) if "section_id=" in r.url else None)
        await pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_timeout(5000)
        await pg.evaluate(SWEEP)
        await pg.wait_for_timeout(500)

        rec = {"viewport": vp, "size_picked": size_to_pick, "target": target_substr}
        rec["size_rail"] = await pg.evaluate(RAIL)
        rec["length_options"] = await pg.evaluate(LENGTHS)
        rec["size_labels_clicked"] = await pg.evaluate(PICK, size_to_pick)
        await pg.wait_for_timeout(3500)
        rec["before"] = await pg.evaluate(STATE)

        reqs.clear()
        rec["length_clicked"] = await pg.evaluate(SWITCH, target_substr)
        await pg.wait_for_timeout(6000)
        rec["section_requests"] = list(reqs)
        rec["variant_param_in_requests"] = [re.search(r"variant=(\d+)", u).group(1) for u in reqs if "variant=" in u]
        rec["after"] = await pg.evaluate(STATE)
        rec["after_size_rail"] = await pg.evaluate(RAIL)
        rec["final_url"] = pg.url
        out.append(rec)
        await br.close()


async def main():
    out = []
    await run("d", "4XL", "short", out)   # A: 4XL on source, ABSENT on Short target
    await run("d", "3XL", "short", out)   # B: 3XL on both  (the case the other agent tested)
    await run("m", "4XL", "short", out)   # C: same adversarial case, mobile
    json.dump(out, open("refute_keepsize.json", "w", encoding="utf-8"), indent=1)
    for r in out:
        print("=== vp=%s pick=%s -> %s ===" % (r["viewport"], r["size_picked"], r["target"]))
        print(" rail:", [x["v"] + ("(dis)" if x["disabled"] else "") for x in r["size_rail"]])
        print(" length opts:", [(o["label"], o["pid"], o["checked"]) for o in r["length_options"]])
        print(" size labels clicked:", r["size_labels_clicked"])
        print(" clicked length:", r["length_clicked"])
        b, a = r["before"], r["after"]
        print(" BEFORE dsSize=%r getter=%r variantId=%r form=%r display=%r handle=%r"
              % (b["datasetSelectedSize"], b["getterSelectedSize"], b["datasetVariantId"],
                 b["formVariantInput"], b["sizeDisplay"], b["productHandle"]))
        print(" requests:", r["section_requests"])
        print(" variant params:", r["variant_param_in_requests"])
        print(" AFTER  dsSize=%r getter=%r variantId=%r form=%r display=%r handle=%r"
              % (a["datasetSelectedSize"], a["getterSelectedSize"], a["datasetVariantId"],
                 a["formVariantInput"], a["sizeDisplay"], a["productHandle"]))
        print(" after rail:", [x["v"] + ("(dis)" if x["disabled"] else "") for x in r["after_size_rail"]])
        print(" vsCount b/a:", b["variantSelectsCount"], a["variantSelectsCount"],
              b["checkedPerVS"], a["checkedPerVS"])
        print(" final url:", r["final_url"])
        print()

asyncio.run(main())
