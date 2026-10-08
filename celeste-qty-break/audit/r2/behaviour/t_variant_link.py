"""Deep link with ?variant= (what Google Shopping / shared links carry): does the theme preselect the size at load, and
does the theme's size gate (whose `chosen` flag only flips on a size-button CLICK) then block the widget's Add To Cart?
/cart/add is ABORTED here (no cart write); the QA bot token is on the UA (r2b.open_cl).   usage: python t_variant_link.py"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H

W = ".clx-pk "
TIER3 = W + ".clx-pk__tiers > label:nth-child(2)"
VARIANT = 44945499881523      # UltraSculpt Black / 7/8 Length / M (x01 + cart a)


async def main():
    C = S.Checks("us", "m")
    async with H.session() as s:
        pg = await r2b.open_cl(s, "us", "m", extra_query="&variant=%d" % VARIANT)
        ua = await pg.evaluate("() => navigator.userAgent")
        C.info("0", "UA carries the QA token", "CelesteQAbot" in ua)
        st = await S.snap(pg, C, "load with ?variant=")
        C.info("1", "at load: theme size / label / widget button", {"active": st["size"]["active"], "label": st["size"]["label"], "atc": st["atc"]["text"], "aria": st["atc"]["aria"]})
        results = {}
        for label, prep in (("Singles", None), ("3-Pack Top Seller", TIER3)):
            if prep:
                await S.mclick(pg, prep, wait=900)
            adds0 = len(pg._blocked_adds)
            await pg.evaluate(S.WATCH_JS, ["[id^='pdp-size-label-']", "lbl"])
            await S.mclick(pg, W + "[data-pk-atc]", wait=200)
            seen = []
            for _ in range(8):
                await pg.wait_for_timeout(200)
                seen += (await pg.evaluate(S.SNAP_JS))["gate"]["toasts"]
            after = await S.snap(pg, C, "click Add To Cart: " + label)
            results[label] = {"atcBefore": st["atc"]["text"] if not prep else None, "atc": after["atc"]["text"], "toast": sorted(set(seen)), "inlineErr": after["gate"]["err"],
                              "addAttempted": len(pg._blocked_adds) - adds0, "io": after["io"][:200]}
            C.info("1", "Add To Cart on a ?variant= deep link (%s)" % label, results[label])
            C.check("1", "deep link with a preselected size: Add To Cart reaches /cart/add (%s)" % label,
                    results[label]["addAttempted"] >= 1 and not results[label]["toast"], "add attempted, no 'Please Select Size'", results[label])
        r2b.dump({"rows": C.rows, "steps": C.steps, "errors": pg._rec.summary(), "blockedAdds": pg._blocked_adds}, "variant_link_us_m")


asyncio.run(main())
