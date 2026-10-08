"""Celeste only: do the lines the widget's Add To Cart sends match the bundle on screen?
At most 3 add-to-carts in total. Each runs in its OWN throwaway headless context, is followed by
/cart/clear.js, and checkout URLs are aborted at the network level. Clicks never fall back to forced
coordinates; if any setup click fails the add is skipped.   usage: python t_cart.py"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bt
from bt import H

MAX_ADDS = 3
ADDS = {"n": 0}

CART_JS = r"""async () => { const r = await fetch('/cart.js', {headers: {Accept: 'application/json'}}); const c = await r.json();
  return {item_count: c.item_count, total_price: c.total_price, original_total_price: c.original_total_price, total_discount: c.total_discount,
          codes: (c.discount_codes || []).map(d => d.code + ':' + d.applicable),
          items: c.items.map(i => ({variant_id: i.variant_id, qty: i.quantity, title: i.variant_title,
                                    final_line_price: i.final_line_price, discounts: (i.discounts || []).map(d => d.title + ':' + d.amount)}))}; }"""
CLEAR_JS = r"""async () => { const r = await fetch('/cart/clear.js', {method: 'POST', headers: {Accept: 'application/json'}}); const c = await r.json(); return c.item_count; }"""
EXPECT_JS = r"""() => { const R = document.querySelector('.clx-pk');
  return {mode: R.getAttribute('data-mode'), tier: (R.querySelector('[data-pk-tier]:checked') || {}).value,
          slots: [...R.querySelectorAll('[data-pk-slot][data-pk-slot-filled]')].map(b => [...b.querySelectorAll('.clx-pk__slot-text > pk-t')].map(x => x.textContent).join(' | ')),
          colours: (R.querySelector('[data-pk-colors-value]') || {}).textContent,
          io: [...R.querySelectorAll('[data-pk-io] input')].map(i => i.name + '=' + i.value), atc: R.querySelector('[data-pk-atc]').innerText,
          total: (R.querySelector('[data-pk-total]') || {}).textContent, code: (R.querySelector('[data-pk-dc-price]') || {}).textContent}; }"""


async def fresh(s, site):
    pg = await bt.open_page(s, site, "m")

    async def _no_checkout(route):
        await route.abort()
    await pg.context.route("**/checkout**", _no_checkout)
    await pg.context.route("**/checkouts/**", _no_checkout)
    return pg


async def add_and_check(pg, L, label, setup_ok):
    exp = await pg.evaluate(EXPECT_JS)
    if not setup_ok or ADDS["n"] >= MAX_ADDS:
        res = {"label": label, "skipped": "setup failed" if not setup_ok else "add budget used", "expected": exp}
        L.steps.append({"step": "ATC " + label, **res})
        return res
    posted = []

    def on_req(r):
        if "/cart/add" in r.url and r.method == "POST":
            posted.append({"url": r.url, "body": (r.post_data or "")[:2500]})
    pg.on("request", on_req)
    before = await pg.evaluate(CART_JS)
    ADDS["n"] += 1
    r = await bt.click(pg, L, "atc", wait=3500, retry=False)
    await pg.wait_for_timeout(1500)
    after = await pg.evaluate(CART_JS)
    cleared = await pg.evaluate(CLEAR_JS)
    res = {"label": label, "click": r, "expected": exp, "cartBefore": before["item_count"], "posted": posted,
           "cart": after, "clearedTo": cleared, "urlAfter": pg.url}
    L.steps.append({"step": "ATC " + label, **res})
    return res


async def flow(s, L, site, label, actions):
    pg = await fresh(s, site)
    L.attach(pg)
    ok = True
    log = []
    try:
        for a in actions:
            if a.startswith("sw:"):
                try:
                    await pg.locator('.clx-pk-sheet [data-pk-sw="%s"]' % a[3:]).click(timeout=5000)
                    await pg.wait_for_timeout(400)
                    r = "ok"
                except Exception as e:
                    r = "fail: " + str(e).splitlines()[0][:100]
            else:
                r = await bt.click(pg, L, a, wait=700, retry=False)
            log.append((a, r))
            if r != "ok":
                ok = False
                break
        await L.tag(pg)
        await bt.shot(pg, '[data-audit="bundle"]' if "byo" in actions or any(x.startswith("edit") for x in actions) else '[data-audit="colors"]',
                      "behaviour/cart_%s_%s" % (label.split()[0], site))
        res = await add_and_check(pg, L, label, ok)
        res["setup"] = log
        return res
    finally:
        try:
            await pg.evaluate(CLEAR_JS)
        except Exception:
            pass
        await pg.context.close()


async def main():
    L = bt.Log("cart", "m", bt.CL_SNAP, bt.CL_TAG)
    out = []
    async with H.session() as s:
        out.append(await flow(s, L, "us", "1 us 3-Pack Customize tile 1 at M; slot 2 -> Full Length L; slot 3 -> Almond Milk",
                              ["tier-3", "main-opt-3-M", "edit-0", "slot-1", "modal-len-1", "modal-size-L", "confirm",
                               "slot-2", "sw:Almond Milk", "confirm"]))
        out.append(await flow(s, L, "us", "2 us 6-Pack preset tile 3 at S",
                              ["tier-6", "tile-2", "main-opt-3-S"]))
        out.append(await flow(s, L, "sc", "3 sc Custom Pack: Carbon Full XS / Hot Fudge M / Black XL",
                              ["tier-3", "byo", "slot-0", "sw:Carbon", "modal-len-1", "modal-size-XS", "confirm",
                               "slot-1", "sw:Hot Fudge", "modal-size-M", "confirm",
                               "slot-2", "sw:Black", "modal-size-XL", "confirm"]))
    L.dump("cart_check")
    for o in out:
        print(json.dumps({k: o.get(k) for k in ("label", "click", "skipped", "setup", "cartBefore", "clearedTo")})[:600])
    print("adds used:", ADDS["n"])


asyncio.run(main())
