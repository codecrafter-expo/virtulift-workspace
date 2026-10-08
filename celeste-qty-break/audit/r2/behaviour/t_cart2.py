"""Real cart checks on Celeste (dev theme 146164154419) - at most 4 adds, each in its OWN throwaway context, followed by
/cart/clear.js; checkout URLs are aborted at the network level and never visited.
 a  us 3-Pack Top Seller at M, added from the STICKY bar (m), FALLSALE applied first   expect 149.70 -> 99.80 -> 79.84
 b  us 6-Pack Top Seller at L (main button, d), FALLSALE applied first                 expect 6 distinct colours, 159.99 -> 128.00
 c  sc Custom Pack with mixed sizes built only in the popup (no main-size click)          the theme's size gate must not block it
 d  us Singles, quantity 2 (main button, m)
Each records /cart.js (lines, totals, attributes) and every /cart/add request with its JS initiator (CDP).
usage: python t_cart2.py [a b c d]"""
import asyncio, json, os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H

W = ".clx-pk "
OV = ".clx-pk-sheet "
TIER = {6: W + ".clx-pk__tiers > label:nth-child(1)", 3: W + ".clx-pk__tiers > label:nth-child(2)", 1: W + ".clx-pk__tiers > label:nth-child(3)"}
FREE_BLACK = 44925205282867
MAX_ADDS = 4
ADDS = {"n": 0}

CART_JS = r"""async () => { const r = await fetch('/cart.js', {headers: {Accept: 'application/json'}}); const c = await r.json();
  return {item_count: c.item_count, original_total_price: c.original_total_price, items_subtotal_price: c.items_subtotal_price, total_discount: c.total_discount, total_price: c.total_price,
          attributes: c.attributes, note: c.note, discount_codes: c.discount_codes, cart_level: (c.cart_level_discount_applications || []).map(d => d.title + ':' + (d.total_allocated_amount || '')),
          items: c.items.map(i => ({variant_id: i.variant_id, title: i.product_title, handle: i.handle, variant: i.variant_title, options: (i.options_with_values || []).map(o => o.name + '=' + o.value).join(', '),
                                    qty: i.quantity, price: i.price, original_line: i.original_line_price, final_line: i.final_line_price, props: i.properties, vendor: i.vendor, type: i.product_type,
                                    discounts: (i.line_level_discount_allocations || []).map(d => (d.discount_application && d.discount_application.title) + ':' + d.amount)}))}; }"""
CLEAR_JS = r"""async () => { const r = await fetch('/cart/clear.js', {method: 'POST', headers: {Accept: 'application/json'}}); const c = await r.json(); return c.item_count; }"""
EXPECT_JS = r"""() => { const R = document.querySelector('.clx-pk');
  return {mode: R.getAttribute('data-mode'), tier: (R.querySelector('[data-pk-tier]:checked') || {}).value, colours: R.querySelector('[data-pk-colors-value]').textContent,
          slots: [...R.querySelectorAll('[data-pk-slot][data-pk-slot-filled]')].map(b => [...b.querySelectorAll('.clx-pk__slot-text > pk-t')].map(x => x.textContent).join(' | ')),
          io: [...R.querySelectorAll('[data-pk-io] input')].map(i => i.name + '=' + i.value), atc: R.querySelector('[data-pk-atc]').textContent,
          total: R.querySelector('[data-pk-total]').textContent, was: R.querySelector('[data-pk-was]').hidden ? null : R.querySelector('[data-pk-was]').textContent,
          code: (R.querySelector('[data-pk-dc-price]') || {}).textContent, applied: (R.querySelector('[data-pk-dc]') || {getAttribute: () => null}).getAttribute('data-applied'),
          sizeLabel: (document.querySelector('[id^="pdp-size-label-"]') || {}).textContent}; }"""


async def apply_code(pg):
    await S.mclick(pg, W + "[data-pk-dc-btn]", wait=300)
    for _ in range(30):
        if await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-dc]').getAttribute('data-applied')") == "true":
            return True
        await pg.wait_for_timeout(200)
    return False


async def popup_add(pg, slot, colour, size):
    await S.mclick(pg, W + '[data-pk-slot="%d"]' % slot, wait=300)
    await S.wait_popup(pg, "true")
    if not await pg.evaluate("(c) => { const b = document.querySelector('.clx-pk-sheet [data-pk-sw=\"' + c + '\"]'); return !!b && b.offsetParent !== null; }", colour):
        await S.mclick(pg, OV + "[data-pk-more]", wait=400)
    await S.mclick(pg, OV + '[data-pk-sw="%s"]' % colour, wait=400)
    await S.mclick(pg, OV + '[data-pk-size="%s"]' % size, wait=300)
    await S.mclick(pg, OV + "[data-pk-confirm]", scroll=False, wait=300)
    await S.wait_popup(pg, "false")
    await pg.wait_for_timeout(300)


async def sticky_tap(pg, sid):
    await S.center(pg, W + "[data-pk-atc]", wait=400)
    for _ in range(12):
        await pg.mouse.wheel(0, 260)
        await pg.wait_for_timeout(180)
        ok = await pg.evaluate("(sid) => { const s = document.getElementById('pp-sticky-atc-' + sid); return !!s && s.classList.contains('visible') && getComputedStyle(s).display !== 'none'; }", sid)
        if ok:
            break
    await pg.wait_for_timeout(300)
    b = await S.box_of(pg, "#pp-sticky-atc-btn-" + sid)
    await pg.mouse.click(b["x"], b["y"])


async def setup_a(pg, sid):
    await S.mclick(pg, TIER[3], wait=700)
    await S.mclick(pg, '.pdp-option-selector[data-section-id="%s"][data-option-position="3"][data-option-value="M"]' % sid, wait=900)
    return await apply_code(pg)


async def setup_b(pg, sid):
    await S.mclick(pg, TIER[6], wait=700)
    await S.mclick(pg, '.pdp-option-selector[data-section-id="%s"][data-option-position="3"][data-option-value="L"]' % sid, wait=900)
    return await apply_code(pg)


async def setup_c(pg, sid):
    await S.mclick(pg, TIER[3], wait=700)
    await S.mclick(pg, W + "[data-pk-byo]", wait=1200)
    await popup_add(pg, 0, "Carbon", "XS")
    await popup_add(pg, 1, "Hot Fudge", "M")
    await popup_add(pg, 2, "Black", "XL")
    return True


async def setup_d(pg, sid):
    await S.mclick(pg, '.pdp-option-selector[data-section-id="%s"][data-option-position="3"][data-option-value="M"]' % sid, wait=900)
    await S.center(pg, W + "[data-pk-qtyselect]")
    await pg.locator(W + "[data-pk-qtyselect]").select_option("2")
    await pg.wait_for_timeout(500)
    return True


FLOWS = {
    "a": ("us", "m", "3-Pack Top Seller at M via the STICKY bar, FALLSALE first", setup_a, "sticky"),
    "b": ("us", "d", "6-Pack Top Seller at L, FALLSALE first", setup_b, "main"),
    "c": ("sc", "m", "Scrunch Custom Pack, mixed sizes (Carbon XS / Hot Fudge M / Black XL), popup only", setup_c, "main"),
    "d": ("us", "m", "Singles at M, quantity 2", setup_d, "main"),
}


async def flow(s, key):
    site, vp, label, setup, via = FLOWS[key]
    out = {"key": key, "site": site, "vp": vp, "label": label, "via": via}
    pg = await r2b.open_cl(s, site, vp, allow_add=True, cdp=True)
    resp = []
    pg.on("response", lambda r: resp.append(r) if "/cart/add" in r.url else None)
    try:
        sid = await pg.evaluate("() => document.querySelector('.clx-pk').getAttribute('data-section-id')")
        out["setupOk"] = await setup(pg, sid)
        out["expected"] = await pg.evaluate(EXPECT_JS)
        out["cartBefore"] = await pg.evaluate(CART_JS)
        if out["cartBefore"]["item_count"] != 0 or ADDS["n"] >= MAX_ADDS:
            out["skipped"] = "cart not empty" if out["cartBefore"]["item_count"] else "add budget used"
            return out
        ADDS["n"] += 1
        if via == "sticky":
            await sticky_tap(pg, sid)
        else:
            await S.mclick(pg, W + "[data-pk-atc]", wait=200)
        await pg.wait_for_timeout(5000)
        out["urlAfter"] = pg.url.split("?")[0][-40:] + ("?" + pg.url.split("?")[1][:60] if "?" in pg.url else "")
        out["cart"] = await pg.evaluate(CART_JS)
        out["addRequests"] = [{"t": c["t"], "body": c["body"][:1800] if c["body"] else None, "u": c["u"]} for c in pg._rec.cartreqs if "/cart/add" in c["u"]]
        bodies = []
        for r in resp:
            try:
                bodies.append({"url": r.url[-40:], "status": r.status, "body": (await r.text())[:900]})
            except Exception as e:
                bodies.append({"url": r.url[-40:], "status": r.status, "body": "unreadable: " + str(e)[:60]})
        out["addResponses"] = bodies
        out["initiators"] = getattr(pg, "_initiators", [])
        out["errors"] = pg._rec.summary()
    except Exception:
        out["exception"] = traceback.format_exc()[-2000:]
    finally:
        try:
            out["clearedTo"] = await pg.evaluate(CLEAR_JS)
            out["cartAfterClear"] = (await pg.evaluate(CART_JS))["item_count"]
        except Exception as e:
            out["clearErr"] = str(e)[:200]
        await pg.context.close()
    return out


async def main():
    keys = sys.argv[1:] or ["a", "b", "c", "d"]
    res = []
    async with H.session() as s:
        for k in keys:
            r = await flow(s, k)
            res.append(r)
            c = r.get("cart") or {}
            print("==", k, r["label"], "| setup", r.get("setupOk"), "| skipped", r.get("skipped"), "| exc", (r.get("exception") or "")[-300:])
            print("   expected:", json.dumps(r.get("expected"), ensure_ascii=False)[:600])
            print("   cart: count %s original %s subtotal %s total %s codes %s cartLevel %s attrs %s" % (c.get("item_count"), c.get("original_total_price"), c.get("items_subtotal_price"), c.get("total_price"), c.get("discount_codes"), c.get("cart_level"), c.get("attributes")))
            for it in c.get("items", []):
                print("     ", it["variant_id"], "|", it["variant"], "|", it["options"], "| qty", it["qty"], "| final", it["final_line"], "| orig", it["original_line"], "|", it["discounts"], "|", it["title"][:40], it["props"])
            print("   add requests:", len(r.get("addRequests", [])), "| cleared to", r.get("clearedTo"), r.get("cartAfterClear"), "| url after", r.get("urlAfter"))
    r2b.dump(res, "cart_r2")
    print("adds used:", ADDS["n"])


asyncio.run(main())
