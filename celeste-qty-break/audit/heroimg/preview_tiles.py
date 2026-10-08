"""Preview patch_v3_images on the REAL dev-theme pages without deploying anything.

Own headless Chromium via audit/harness.py (never the shared browser). The page's HTML is intercepted in this browser
only and changed the way the patch will change the rendered snippet:
  - data: "image" on each default preset (kit order), custom_image / custom_image6 - in the rendered config JSON,
    pointing at the assets already uploaded to theme 146164154419 (t/68);
  - code: patch_v3_images' own img-js / img-css edits, verbatim, each required to match exactly once.
So the tiles below are drawn by the patched widget code itself. Then 3-Pack and 6-Pack, expanded with "+", at m and d:
screenshots to audit/heroimg/, plus checks (photo per tile in kit order, loaded at 600 px, Custom Pack wordmark/label
centres and stacking, JS errors). Nothing is added to the cart.
"""
import asyncio, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(HERE)
sys.path.insert(0, AUDIT)
import harness as H                 # noqa: E402
import patch_v3 as P                # noqa: E402
import patch_v3_images              # noqa: E402,F401

ASSET = "//celestelamour.com/cdn/shop/t/68/assets/"      # asset_url prefix of theme 146164154419, measured
KIT = "C:/Users/keita/OneDrive/Desktop/celeste-pack-hero-kit"
JOBS = [j for j in json.load(open(os.path.join(KIT, "jobs.json"), encoding="utf-8"))["jobs"] if j.get("phase") == 1]
NAMES = {}
for site, prod in (("us", "ultrasculpt"), ("sc", "scrunch")):
    for tier, chat in (("presets", "3PACK"), ("presets6", "6PACK")):
        NAMES[(site, tier)] = ["clx-pack-%s-%s.jpg" % (site, os.path.basename(j["output"])[:-4].split("-", 2)[2])
                               for j in JOBS if j["product"] == prod and j["chat"].endswith(chat)]
CODE_EDITS = [(eid, old, new) for batch, eid, old, new in P.E if batch != "img-data"]


def patch_html(html, site):
    m = re.search(r'(<script type="application/json" data-pk-config>)(.*?)(</script>)', html, re.S)
    cfg = json.loads(m.group(2))
    d = cfg["defaults"]
    for tier in ("presets", "presets6"):
        assert len(d[tier]) == len(NAMES[(site, tier)])
        for e, name in zip(d[tier], NAMES[(site, tier)]):
            e["image"] = ASSET + name
    d["custom_image"] = d["custom_image6"] = ASSET + "clx-pack-%s-custom.jpg" % site
    html = html[:m.start(2)] + json.dumps(cfg) + html[m.end(2):]
    for eid, old, new in CODE_EDITS:
        n = html.count(old)
        if n != 1:
            raise SystemExit("rendered page: %s matched %d times" % (eid, n))
        html = html.replace(old, new)
    return html


MEASURE = r"""() => {
  const R = document.querySelector('.clx-pk');
  const vis = el => el && getComputedStyle(el).display !== 'none' && el.getBoundingClientRect().width > 0;
  const tiles = [...R.querySelectorAll('.clx-pk__tile')].filter(vis);
  const out = tiles.map(t => {
    const b = t.querySelector('.clx-pk__tile-btn'), img = b.querySelector('img'), br = b.getBoundingClientRect();
    const o = {custom: b.classList.contains('is-custom'), hasImg: b.classList.contains('has-img'),
               pack: !!b.querySelector('.clx-pk__tile-media.is-pack'), checked: b.getAttribute('aria-checked'),
               img: img ? img.currentSrc.split('/').pop().split('?')[0] : null,
               loaded: img ? (img.complete && img.naturalWidth) : 0, w: +br.width.toFixed(2), h: +br.height.toFixed(2)};
    if (o.custom) {
      const f = sel => { const e = b.querySelector(sel), r = e.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        const hit = document.elementFromPoint(cx, cy);
        return {centre: +((cy - br.top) / br.height * 100).toFixed(1), widthPct: +(e.scrollWidth / br.width * 100).toFixed(1),
                font: getComputedStyle(e).fontSize, colour: getComputedStyle(e).color, onTop: !!(hit && hit.closest(sel))}; };
      o.brand = f('.clx-pk__custom-brand'); o.label = f('.clx-pk__custom-label');
      o.stack = getComputedStyle(b.querySelector('.clx-pk__custom-stack')).display;
      o.zImg = img && getComputedStyle(img).zIndex; o.zArt = getComputedStyle(b.querySelector('.clx-pk__custom-art')).zIndex;
    }
    return o;
  });
  return {tiles: out, plus: !!R.querySelector('[data-pk-plus]') && vis(R.querySelector('[data-pk-plus]')), mode: R.dataset.mode};
}"""


async def shot(pg, sel, name, pad=10):
    el = pg.locator(sel).first
    await el.scroll_into_view_if_needed()
    await pg.wait_for_timeout(400)
    box = await el.bounding_box()
    path = os.path.join(HERE, name + ".png")
    await pg.screenshot(path=path, clip={"x": max(0, box["x"] - pad), "y": max(0, box["y"] - pad - 8),
                                         "width": box["width"] + 2 * pad, "height": box["height"] + 2 * pad + 8})
    return path


async def wait_loaded(pg):
    for _ in range(40):
        ok = await pg.evaluate("""() => [...document.querySelectorAll('.clx-pk .clx-pk__tile img')]
            .filter(i => i.getBoundingClientRect().width > 0).every(i => i.complete && i.naturalWidth > 0)""")
        if ok:
            return True
        await pg.wait_for_timeout(250)
    return False


async def run(s, site, vp):
    if s.browser is None:
        s.browser = await s.pw.chromium.launch(headless=True)
    opts = dict(H.VIEWPORTS[vp])
    opts["user_agent"] = opts["user_agent"] + " " + H.QA_UA_TOKEN   # harness rule: every Celeste run is classified bot
    ctx = await s.browser.new_context(**opts)
    s.contexts.append(ctx)
    pg = await ctx.new_page()
    errors, state = [], {"patched": 0}
    pg.on("pageerror", lambda e: errors.append(str(e)[:300]))
    page_url = H.URLS[site].split("?")[0]

    async def handle(route):
        req = route.request
        if req.resource_type == "document" and req.url.split("?")[0] == page_url:
            resp = await route.fetch()
            body = patch_html(await resp.text(), site)
            headers = {k: v for k, v in resp.headers.items() if k.lower() not in ("content-length", "content-encoding")}
            state["patched"] += 1
            await route.fulfill(status=resp.status, headers=headers, body=body)
        else:
            await route.continue_()

    await pg.route("**/products/**", handle)
    await pg.goto(H.URLS[site], wait_until="domcontentloaded", timeout=90000)
    await pg.wait_for_timeout(5000)
    await pg.evaluate("() => document.fonts && document.fonts.ready")
    tid = await pg.evaluate("() => window.Shopify && Shopify.theme && Shopify.theme.id")
    if tid != H.DEV_THEME:
        raise SystemExit("page is on theme %r, not the dev theme - refusing" % tid)
    if not state["patched"]:
        raise SystemExit("the document was not intercepted")
    await H.sweep(pg); await pg.wait_for_timeout(1200); await H.sweep(pg)
    res = {}
    for label, idx, tier in (("3pack", 1, "presets"), ("6pack", 0, "presets6")):
        await H.to(pg, ".clx-pk__tiers")
        await pg.locator(".clx-pk__tier").nth(idx).click()
        await pg.wait_for_timeout(700)
        await pg.evaluate("() => { const p = document.querySelector('.clx-pk [data-pk-plus]'); if (p) p.click(); }")
        await pg.wait_for_timeout(500)
        await H.to(pg, ".clx-pk__tiles")
        loaded = await wait_loaded(pg)
        m = await pg.evaluate(MEASURE)
        packs = [t["img"] for t in m["tiles"] if not t["custom"]]
        m["kitOrder"] = packs == NAMES[(site, tier)]
        m["allLoaded"] = loaded
        # tag the measured <img> nodes; if the widget re-renders before the capture, the new nodes carry no tag
        await pg.evaluate("() => document.querySelectorAll('.clx-pk .clx-pk__tile img').forEach(i => i.dataset.hp = '1')")
        await pg.locator(".clx-pk__tiles").first.scroll_into_view_if_needed()
        m["loadedAtShot"] = await wait_loaded(pg)
        m["rerenderedBeforeShot"] = await pg.evaluate("() => [...document.querySelectorAll('.clx-pk .clx-pk__tile img')].some(i => !i.dataset.hp)")
        await pg.evaluate("() => Promise.all([...document.querySelectorAll('.clx-pk .clx-pk__tile img')].map(i => i.decode().catch(() => null)))")
        await pg.wait_for_timeout(300)
        res[label] = m
        res[label]["shot"] = await shot(pg, ".clx-pk__tiles", "preview_%s_%s_%s" % (site, label, vp))
    res["errors"] = errors
    return res


async def main():
    # python preview_tiles.py [us_m sc_d ...]   (default: all four; results merge into preview_checks.json)
    want = [a for a in sys.argv[1:] if re.match(r"^(us|sc)_(m|d)$", a)] or ["us_m", "us_d", "sc_m", "sc_d"]
    path = os.path.join(HERE, "preview_checks.json")
    out = json.load(open(path)) if os.path.exists(path) else {}
    async with H.session() as s:
        for key in want:
            site, vp = key.split("_")
            out[key] = await run(s, site, vp)
    json.dump(out, open(path, "w"), indent=1)
    out = {k: out[k] for k in want}
    for k, r in out.items():
        for tier in ("3pack", "6pack"):
            m = r[tier]
            c = [t for t in m["tiles"] if t["custom"]][0]
            print("%-5s %s: %d tiles, packs photo+kit order=%s, all loaded=%s (600px=%s), custom has-img=%s stack=%s "
                  "z img/art=%s/%s | wordmark %.1f%% (%s, on top=%s) label %.1f%% (%s, on top=%s)" % (
                k, tier, len(m["tiles"]), m["kitOrder"], m["allLoaded"], all(t["loaded"] == 600 for t in m["tiles"]),
                c["hasImg"], c["stack"], c["zImg"], c["zArt"], c["brand"]["centre"], c["brand"]["font"], c["brand"]["onTop"],
                c["label"]["centre"], c["label"]["font"], c["label"]["onTop"]))
            print("      loaded at capture=%s, re-rendered between check and capture=%s" % (
                m.get("loadedAtShot"), m.get("rerenderedBeforeShot")))
        print("%-5s JS errors: %s" % (k, r["errors"] or "none"))


asyncio.run(main())
