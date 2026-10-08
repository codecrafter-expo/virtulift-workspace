"""Row 4 (deep link) + row 13 (console, clean): load the PDP with ?pack=6 / ?pack=3 and check the tier opens directly.
'clean' runs block NOTHING (no vendor aborts) so every console error is the page's own.   usage: python t_packurl.py"""
import asyncio, json, os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H

RUNS = [("us", "m", "&pack=6", True), ("us", "d", "&pack=6", True), ("sc", "m", "&pack=3", True), ("sc", "d", "&pack=6", True)]
TOP = {("us", 6): "b0", ("sc", 6): "b0", ("us", 3): "a0", ("sc", 3): "a0"}


async def one(s, site, vp, q, clean):
    C = S.Checks(site, vp)
    pg = await r2b.open_cl(s, site, vp, extra_query=q, block_vendors=not clean)
    n = int(q.split("=")[1])
    try:
        st = await S.snap(pg, C, "load " + q)
        on = [t["id"] for t in st["tiles"] if t["on"]]
        C.check("4", "%s opens the %d-Pack directly on its Top Seller" % (q, n), st["tier"] == str(n) and st["mode"] == "preset" and on == [TOP[(site, n)]] and st["tilesShown"] and ("pack=%d" % n) in st["url"],
                "tier %d, preset %s, ?pack kept" % (n, TOP[(site, n)]), {"tier": st["tier"], "mode": st["mode"], "on": on, "url": st["url"], "colours": [st["colorsValue"], st["toggle"]], "qtyLabel": st["qtyLabel"]})
        hist = await pg.evaluate("() => history.length")
        C.info("4", "history.length after load (replaceState adds none)", hist)
        # a little interaction on the clean page so the console sees the widget work
        await S.mclick(pg, ".clx-pk .clx-pk__tiers > label:nth-child(2)", wait=600)
        await S.mclick(pg, '.clx-pk [data-pk-edit="a0"]', wait=1200)
        await S.mclick(pg, '.clx-pk [data-pk-slot="0"]', wait=900)
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(500)
        await S.mclick(pg, ".clx-pk .clx-pk__tiers > label:nth-child(3)", wait=600)
        await S.mclick(pg, ".clx-pk [data-pk-atc]", wait=700)
        await pg.wait_for_timeout(1500)
    except Exception:
        C.info("4", "exception", traceback.format_exc()[-1500:])
    summ = pg._rec.summary()
    C.check("13", "console/page errors from the widget (clean=%s)" % clean, not summ["widgetSuspects"], 0, summ["widgetSuspects"])
    C.info("13", "all console/page errors by source (clean=%s)" % clean, {"bySource": summ["bySource"], "notInduced": [(x.get("text") or x.get("msg") or "")[:140] + " @ " + (x.get("url") or x.get("frame") or "")[:90] for x in summ["notInduced"]]})
    await pg.context.close()
    return {"site": site, "vp": vp, "q": q, "clean": clean, "rows": C.rows, "steps": C.steps, "errors": summ}


async def main():
    res = []
    async with H.session() as s:
        for site, vp, q, clean in RUNS:
            res.append(await one(s, site, vp, q, clean))
    r2b.dump(res, "packurl_clean")
    for r in res:
        f = [x for x in r["rows"] if x["pass"] is False]
        print(r["site"], r["vp"], r["q"], "FAIL" if f else "ok", json.dumps(r["errors"]["bySource"]))


asyncio.run(main())
