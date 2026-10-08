"""QA for the pack page's gallery (snippets/clx-pack-gallery.liquid) on the DEV theme only (harness refuses others).

    python audit/gallery/qa_gallery.py --baseline     # before deploying: every colour's Singles gallery, phone + desktop
    python audit/gallery/qa_gallery.py                # after: the full check (writes audit/data/gallery/qa_*.json)
    python audit/gallery/qa_gallery.py --live         # the same checks on the LIVE page after an approved push (read-only)

Checks, at 390 (m) and 1440 (d):
  singles   every colour's Singles gallery is identical to the baseline (visible ids in order, thumbs)
  packs     every pack: visible ids == expected (True Classic's slot template), pack photo first and loaded at full size,
            first thumbnail active, strip scrolled to the start
  tiers     1 -> 3 -> 6 -> 3 -> 1: back on Singles the DOM order is the original and the colour set is the theme's
  bundle    Customize (one front per colour), Custom Pack (the bag photo), size-only edits change nothing
  theme     40 random size/length clicks in pack mode: a per-frame sampler never sees a non-pack set
  deeplink  ?pack=6 never paints the Singles photos before the pack's (sampler installed before any page script)
  zoom      a pack photo zooms without the model-fit note; a model photo keeps it
  popup     the Customize popup's photo strip has no 80 x 80 colour chip
  capri     the Length row's link tile to another product is hidden
  errors    no page errors
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request)
import asyncio, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import harness as H  # noqa: E402

DATA = os.path.join(os.path.dirname(HERE), "data", "gallery")
LIVE = "--live" in sys.argv
PK, US, SC = ("pk_live", "us_live", "sc_live") if LIVE else ("pk", "us", "sc")
ROLES = json.load(open(os.path.join(HERE, "role_map.json"), encoding="utf-8"))
PRESETS = {
    3: [["Black", "Mood Indigo", "Hot Fudge"], ["Black"], ["Black", "Volcanic Ash", "Almond Milk"],
        ["Black", "Carbon", "Deep Woodland Green"], ["Black", "Carbon", "Almond Milk"], ["Hot Fudge", "Dawn Brown", "Almond Milk"]],
    6: [["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Almond Milk"], ["Black"] * 3 + ["Almond Milk"] * 3, ["Black"],
        ["Black", "Black", "Carbon", "Carbon", "Almond Milk", "Almond Milk"],
        ["Chocolate Torte", "Hot Fudge", "Thick Earthy Brown", "Dawn Brown", "Buckskin", "Almond Milk"]],
}
CHAIN = {"front": ["front", "front2", "full"], "full": ["full", "profile", "front2", "back"], "back": ["back", "profile"],
         "profile": ["profile", "front2"], "crop": ["crop", "front2", "back"]}
PAD = ["full", "back", "profile", "crop", "front2"]


def uniq(l):
    o = []
    for x in l:
        if x not in o:
            o.append(x)
    return o


def rid(c, role):
    """the gallery node id for a colour's role: the product media id, or the theme file's synthetic id"""
    v = ROLES.get(c, {}).get(role)
    if v is None:
        return None
    return str(v) if isinstance(v, int) else "pk-ph-%s-%s" % (re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-"), role)


def pick(c, role, used):
    for r in CHAIN[role]:
        i = rid(c, r)
        if i and i not in used:
            return i
    return None


def pad_one(L, U, used):
    for c in U:
        for r in PAD:
            i = rid(c, r)
            if i and i not in used:
                used.add(i)
                return L + [i]
    return L


def pad(L, U, used, desk):
    return pad_one(L, U, used) if desk and len(L) % 2 else L


FABRIC = {"Hot Fudge": "pk-fabric-hot-fudge", "Chocolate Torte": "pk-fabric-chocolate-torte"}   # else pk-fabric-default


def expected_pack(tier, idx, desk):
    cols = PRESETS[tier][idx]
    U, used, L = uniq(cols), set(), []
    def add(i):
        if i and i not in used:
            used.add(i); L.append(i)
    def R(c, role): add(pick(c, role, used))
    add("pk-hero-%d-%s%d" % (tier, "a" if tier == 3 else "b", idx))
    c1 = U[0]
    R(c1, "front")
    add("pk-details-default")                # TC's DETAILS callout, slot 3
    if len(U) == 1: R(c1, "back"); R(c1, "profile"); R(c1, "crop"); R(c1, "full")
    elif len(U) == 2: R(c1, "full"); R(c1, "back"); R(U[1], "front"); R(U[1], "full"); R(U[1], "crop")
    elif len(U) == 3: R(c1, "full"); R(U[1], "front"); R(U[1], "full"); R(U[2], "front"); R(U[2], "crop")
    else:
        for c in U[1:]: R(c, "front")
    fab = FABRIC.get(c1, "pk-fabric-default")
    if desk and (len(L) + 1) % 2:
        L = pad_one(L, U, used)              # the padding photo goes before the fabric card, which stays last
    return L + [fab]


def expected_bundle(cols, desk):
    U, used, L = uniq(cols), set(), []
    for c in U:
        i = pick(c, "front", used)
        if i:
            used.add(i); L.append(i)
    return pad(L, U, used, desk)


STATE_JS = """() => {
  const R = document.querySelector('[data-clx-pk]'); const sid = R.dataset.sectionId;
  const g = document.getElementById('pdp-media-grid-' + sid), rail = document.getElementById('pdp-mobile-media-thumbs-' + sid);
  const vis = [...g.children].filter(e => e.classList.contains('is-visible')).map(e => e.dataset.mediaId);
  const shown = [...g.children].filter(e => e.classList.contains('is-visible') && getComputedStyle(e).display !== 'none').length;
  const tv = rail ? [...rail.children].filter(e => e.classList.contains('is-visible')).map(e => e.dataset.mediaId) : null;
  const act = rail && rail.querySelector('.pdp-mobile-media-thumb.active');
  const ords = [...g.children].map(e => e.getAttribute('data-pk-ord'));
  const lead = g.querySelector('.pdp-media-item.is-visible img');
  const leadItem = g.querySelector('.pdp-media-item.is-visible');
  const leadLeft = leadItem ? Math.round(leadItem.getBoundingClientRect().left - g.getBoundingClientRect().left) : null;
  return {vis, tv, shown, active: act ? act.dataset.mediaId : null, scrollLeft: Math.round(g.scrollLeft),
          strip: g.classList.contains('clx-gallery-fallback'), gal: g.hasAttribute('data-pk-gal'), mode: R.getAttribute('data-mode'),
          tier: (document.querySelector('[data-pk-tier]:checked') || {}).value,
          main: (document.querySelector('.pdp-color-swatch.active[data-option-value]') || document.querySelector('.pdp-option-selector.active[data-option-position="1"]') || {getAttribute: () => null}).getAttribute('data-option-value'),
          ordered: ords.every((v, i) => v === null || i === 0 || ords[i - 1] === null || (+v) > (+ords[i - 1])),
          synthInDom: g.querySelectorAll('[data-pk-synth]').length, leadW: lead ? lead.naturalWidth : 0, leadSrc: lead ? lead.currentSrc.split('?')[0].split('/').pop() : '',
          leadLeft, pending: document.documentElement.classList.contains('clx-pk-pending'), api: !!(window.ClxPackGallery && window.ClxPackGallery[sid]),
          tcui: !!(window.ClxPackTcGallery && window.ClxPackTcGallery[sid]),
          rail: [...document.querySelectorAll('.clx-tcg-rail .clx-tcg-thumb')].length, cur: (g.querySelector('.clx-tcg-cur') || {dataset: {}}).dataset.mediaId || null};
}"""
TOP_JS = """() => { const sid = document.querySelector('[data-clx-pk]').dataset.sectionId; const sec = document.querySelector('.pp-section-' + sid);
  const els = [...sec.querySelectorAll('.pdp-price-display')].filter(e => e.offsetParent || getComputedStyle(e).display !== 'none');
  const pay = sec.querySelector('[data-celeste-installments]');
  return {sale: els.map(e => (e.querySelector('.pdp-sale-price, .pdp-regular-price') || {}).textContent).filter(Boolean),
          was: els.map(e => (e.querySelector('.pdp-compare-price') || {}).textContent).filter(Boolean), pay: pay ? pay.style.display : 'absent'}; }"""
COLOURS_JS = """() => [...document.querySelectorAll('.pdp-color-swatch[data-option-value]')].map(b => b.getAttribute('data-option-value'))
  .filter((v, i, a) => a.indexOf(v) === i)"""


async def click(pg, sel):
    ok = await pg.evaluate("(s) => { const el = document.querySelector(s); if (!el) return false; el.click(); return true; }", sel)
    await pg.wait_for_timeout(450)
    return ok


async def tier(pg, n):
    await click(pg, '[data-pk-tier][value="%d"]' % n)


async def colour(pg, c):
    """Singles: the widget's own swatch (the theme's colour block is hidden on this page)."""
    ok = await click(pg, '[data-pk-sw="%s"]' % c.replace('"', '\\"'))
    if not ok:   # behind "More": the theme's own (hidden) swatch is the same source of truth
        await click(pg, '.pdp-color-swatch[data-option-value="%s"]' % c.replace('"', '\\"'))
    await pg.wait_for_timeout(200)


async def state(pg):
    return await pg.evaluate(STATE_JS)


async def wait_lead(pg):
    await pg.wait_for_function("() => { const g = document.querySelector('.pdp-image-grid'); const i = g && g.querySelector('.pdp-media-item.is-visible img'); return i && i.complete && i.naturalWidth > 0; }", timeout=15000)


async def baseline():
    out = {}
    async with H.session() as s:
        for vp in ("m", "d"):
            pg = await s.open("pk", vp)
            cols = await pg.evaluate(COLOURS_JS)
            res = {"_default": await state(pg)}
            for c in cols:
                await colour(pg, c)
                st = await state(pg)
                res[c] = {"vis": st["vis"], "tv": st["tv"], "active": st["active"], "shown": st["shown"]}
            out[vp] = res
            print(vp, len(cols), "colours recorded")
    json.dump(out, open(os.path.join(DATA, "baseline_singles.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("baseline ->", os.path.join(DATA, "baseline_singles.json"))


async def check():
    base = json.load(open(os.path.join(DATA, "baseline_singles.json"), encoding="utf-8"))
    report, fails = {}, []
    def ok(name, cond, info=None):
        report[name] = {"pass": bool(cond), "info": info}
        if not cond:
            fails.append(name)
        print(("  PASS " if cond else "  FAIL ") + name + ("" if cond else "  " + json.dumps(info)[:600]))

    async with H.session() as s:
        for vp in ("m", "d"):
            desk = vp == "d"
            pg = await s.open(PK, vp)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            st = await state(pg)
            ok("%s api present" % vp, st["api"], st)
            # v9: the pack page opens on the 6-Pack (TC's pack URLs open on their pack)
            ok("%s boot = the 6-Pack Staple's gallery (default tier), URL without ?pack=" % vp,
               st["gal"] and st["tier"] == "6" and st["vis"] == expected_pack(6, 0, desk) and "pack=" not in pg.url, {"vis": st["vis"][:9], "tier": st["tier"], "url": pg.url})
            top = await pg.evaluate(TOP_JS)
            ok("%s top price = the 6-Pack total, struck 6 x single, Shop Pay line hidden" % vp,
               top["sale"] and all(x == "$159.95" for x in top["sale"]) and all(x == "$299.70" for x in top["was"]) and top["pay"] == "none", top)
            await tier(pg, 1)
            st = await state(pg)
            top = await pg.evaluate(TOP_JS)
            ok("%s Singles: the theme's own gallery and price come back, ?pack=1 in the URL" % vp,
               not st["gal"] and st["vis"] == base[vp]["_default"]["vis"] and all(x == "$49.95" for x in top["sale"]) and top["pay"] != "none" and "pack=1" in pg.url,
               {"vis": st["vis"][:6], "top": top, "url": pg.url})

            # ------------------------------------------------ singles, every colour
            cols = await pg.evaluate(COLOURS_JS)
            bad = []
            for c in cols:
                await colour(pg, c)
                st = await state(pg)
                if st["vis"] != base[vp][c]["vis"] or st["tv"] != base[vp][c]["tv"]:
                    bad.append({"colour": c, "got": st["vis"], "want": base[vp][c]["vis"]})
            ok("%s singles: %d colours identical to baseline" % (vp, len(cols)), not bad, bad[:3])

            # ------------------------------------------------ every pack
            for t in (3, 6):
                await tier(pg, t)
                for i in range(len(PRESETS[t])):
                    pid = ("a" if t == 3 else "b") + str(i)
                    await click(pg, '[data-pk-preset="%s"]' % pid)
                    await wait_lead(pg)
                    st = await state(pg)
                    want = expected_pack(t, i, desk)
                    good = st["vis"] == want and st["gal"] and st["leadW"] >= 900 and st["scrollLeft"] == 0 \
                        and (desk or (st["active"] == want[0] and st["tv"] == want and st["strip"] and abs(st["leadLeft"] or 0) <= 2))                         and (st["shown"] == len(want) if not (desk and st["tcui"]) else (st["shown"] == 1 and st["rail"] == len(want) and st["cur"] == want[0]))
                    ok("%s pack %d-%s %s" % (vp, t, pid, "+".join(uniq(PRESETS[t][i]))), good,
                       {"got": st["vis"], "want": want, "leadW": st["leadW"], "active": st["active"], "tv": st["tv"], "shown": st["shown"], "scroll": st["scrollLeft"]})
                    if vp == "m" and i in (0, 1):
                        await H.shot(pg, ".pdp-media-panel", "gallery/%s_pack%d_%s" % (vp, t, pid))
                    if vp == "d" and i == 0:
                        await H.page_shot(pg, "gallery/%s_pack%d_%s" % (vp, t, pid))

            # ------------------------------------------------ Black's original front (theme file) in the All Black 6-Pack
            await click(pg, '[data-pk-preset="b2"]')
            await pg.wait_for_function("() => { const i = document.querySelector('[data-media-id=pk-ph-black-front] img'); return i && i.complete && i.naturalWidth > 0; }", timeout=15000)
            bf = await pg.evaluate("""() => { const it = document.querySelector('[data-media-id="pk-ph-black-front"]'); const im = it.querySelector('img');
              return {w: im.naturalWidth, src: im.src.split('/').pop(), visible: it.classList.contains('is-visible'), note: !!it.querySelector('.bsc-model-note'),
                      kind: it.getAttribute('data-pk-synth'), second: [...it.parentNode.children].filter(e => e.classList.contains('is-visible'))[1] === it}; }""")
            ok("%s Black's original front: 2nd slide, full size, model note" % vp, bf["visible"] and bf["second"] and bf["w"] >= 900 and bf["note"] and bf["kind"] == "photo", bf)

            # ------------------------------------------------ tiers 1 -> 3 -> 6 -> 3 -> 1
            await tier(pg, 1)
            st0 = await state(pg)
            c0 = st0["main"]
            ok("%s tier ->1 restores the theme's set for %s, original DOM order, no pack nodes" % (vp, c0),
               not st0["gal"] and st0["ordered"] and st0["synthInDom"] == 0 and c0 in base[vp] and st0["vis"] == base[vp][c0]["vis"],
               {"vis": st0["vis"], "want": base[vp].get(c0, {}).get("vis"), "ordered": st0["ordered"], "synth": st0["synthInDom"]})
            seq = []
            for t in (3, 6, 3, 1):
                await tier(pg, t)
                st = await state(pg)
                seq.append((t, st["vis"][:1], st["gal"]))
            st = await state(pg)
            c1 = st["main"]
            ok("%s tiers 3->6->3->1 end on the theme's own set" % vp,
               seq[0][1] == ["pk-hero-3-a0"] and seq[1][1] == ["pk-hero-6-b0"] and seq[2][1] == ["pk-hero-3-a0"] and not st["gal"]
               and st["ordered"] and st["vis"] == base[vp][c1]["vis"], {"seq": seq, "end": st["vis"]})

            # ------------------------------------------------ bundle: customize, custom pack, size-only edits
            await tier(pg, 3)
            await click(pg, '[data-pk-edit="a0"]')
            st = await state(pg)
            want = expected_bundle(PRESETS[3][0], desk)
            ok("%s customize Top Seller 3 -> one front per colour" % vp, st["mode"] == "bundle" and st["vis"] == want, {"got": st["vis"], "want": want})
            await click(pg, '[data-pk-edit="a1"]')
            st = await state(pg)
            ok("%s customize All Black 3 -> Black's own photos" % vp, st["vis"] == base[vp]["Black"]["vis"], {"got": st["vis"], "want": base[vp]["Black"]["vis"]})
            await click(pg, "[data-pk-byo]")
            await wait_lead(pg)
            st = await state(pg)
            ok("%s Custom Pack (empty) -> the bag photo" % vp, st["vis"] == ["pk-custom-3"] and st["leadW"] >= 900, {"got": st["vis"], "leadW": st["leadW"]})
            await tier(pg, 6)
            await click(pg, '[data-pk-edit="b0"]')
            before = (await state(pg))["vis"]
            muts = await pg.evaluate("""() => { window.__m = 0; const g = document.querySelector('.pdp-image-grid');
              window.__mo = new MutationObserver(r => { window.__m += r.length; }); window.__mo.observe(g, {attributes: true, childList: true, subtree: true}); return true; }""")
            sizes = await pg.evaluate("""() => [...document.querySelectorAll('.pdp-option-selector[data-option-position="3"]')].map(b => b.getAttribute('data-option-value'))""")
            for z in sizes[:3]:
                await click(pg, '.pdp-option-selector[data-option-position="3"][data-option-value="%s"]' % z)
            n = await pg.evaluate("() => { window.__mo.disconnect(); return window.__m; }")
            after = (await state(pg))["vis"]
            ok("%s size-only edits leave the gallery alone" % vp, before == after == expected_bundle(PRESETS[6][0], desk),
               {"before": before, "after": after, "mutations": n, "sizes": sizes[:3]})

            # ------------------------------------------------ theme interference
            await click(pg, '[data-pk-preset="b0"]')
            want = expected_pack(6, 0, desk)
            await pg.evaluate("""(w) => { window.__bad = []; window.__frames = 0; const g = document.querySelector('.pdp-image-grid');
              const f = () => { const v = [...g.children].filter(e => e.classList.contains('is-visible')).map(e => e.dataset.mediaId).join(',');
                window.__frames++; if (v !== w) window.__bad.push(v.slice(0, 120)); if (window.__run) requestAnimationFrame(f); };
              window.__run = true; requestAnimationFrame(f); }""", ",".join(want))
            opts = await pg.evaluate("""() => [...document.querySelectorAll('.pdp-option-selector[data-option-position="2"], .pdp-option-selector[data-option-position="3"]')]
              .map(b => [b.getAttribute('data-option-position'), b.getAttribute('data-option-value')])""")
            random.seed(7)
            for _ in range(40):
                p, v = random.choice(opts)
                await pg.evaluate("([p, v]) => { const b = document.querySelector('.pdp-option-selector[data-option-position=\"' + p + '\"][data-option-value=\"' + v + '\"]'); if (b) b.click(); }", [p, v])
                await pg.wait_for_timeout(random.choice([0, 30, 90, 160]))
            await pg.wait_for_timeout(500)
            res = await pg.evaluate("() => { window.__run = false; return {bad: window.__bad.slice(0, 5), n: window.__bad.length, frames: window.__frames}; }")
            st = await state(pg)
            ok("%s 40 random size/length clicks: no frame without the pack set" % vp, res["n"] == 0 and st["vis"] == want, {"sampler": res, "end": st["vis"]})

            # ------------------------------------------------ zoom
            await click(pg, "#" + (await pg.evaluate("() => 'pdp-media-grid-' + document.querySelector('[data-clx-pk]').dataset.sectionId")) + " .pdp-media-item.is-visible img")
            z1 = await pg.evaluate("""() => { const o = document.querySelector('.pdp-zoom-overlay'); const n = o && o.querySelector('.bsc-model-note');
              return {open: !!(o && o.classList.contains('is-open')), note: n ? getComputedStyle(n).display : 'absent'}; }""")
            await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
            await pg.evaluate("() => { const its = [...document.querySelectorAll('.pdp-image-grid .pdp-media-item.is-visible:not([data-pk-synth]) img')]; if (its[0]) its[0].click(); }")
            await pg.wait_for_timeout(400)
            z2 = await pg.evaluate("""() => { const o = document.querySelector('.pdp-zoom-overlay'); const n = o && o.querySelector('.bsc-model-note');
              return {open: !!(o && o.classList.contains('is-open')), note: n ? getComputedStyle(n).display : 'absent'}; }""")
            await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
            tcui = (await state(pg))["tcui"]
            if tcui:
                ok("%s TC look: a click opens no lightbox (TC has none)" % vp, not z1["open"] and not z2["open"], {"pack": z1, "model": z2})
            else:
                ok("%s zoom: pack photo has no model note, a model photo keeps it" % vp, z1["open"] and z1["note"] in ("none", "absent") and z2["open"] and z2["note"] not in ("none",), {"pack": z1, "model": z2})

            # ------------------------------------------------ popup strip (Customize -> a slot -> sheet)
            await click(pg, '[data-pk-edit="b0"]')
            await click(pg, "[data-pk-slots] [data-pk-slot], [data-pk-slots] button")
            await pg.wait_for_timeout(1500)
            strip = await pg.evaluate("""() => { const s = document.querySelector('[data-pk-strip]'); if (!s) return null;
              return [...s.querySelectorAll('img')].map(i => ({w: i.naturalWidth, src: i.src.split('?')[0].split('/').pop()})); }""")
            ok("%s popup strip has no 80x80 colour chip" % vp, strip is not None and len(strip) > 0 and all(x["w"] == 0 or x["w"] > 100 for x in strip), strip)
            await pg.keyboard.press("Escape"); await pg.wait_for_timeout(400)

            # ------------------------------------------------ capri link hidden
            cap = await pg.evaluate("""() => [...document.querySelectorAll('.pdp-length-option-block a.bsc-tile--link')].map(a => ({t: a.textContent.trim(), d: getComputedStyle(a).display}))""")
            ok("%s Length link tiles to other products hidden" % vp, all(x["d"] == "none" for x in cap), cap)
            ok("%s no page errors" % vp, not errs, errs[:5])

        # ------------------------------------------------ deep link: sampler installed before any page script
        for vp, extra, first in (("m", "&pack=6", "V:pk-hero-6-b0"), ("d", "&pack=6", "V:pk-hero-6-b0"), ("m", "", "V:pk-hero-6-b0"), ("m", "&pack=3", "V:pk-hero-3-a0")):
            ctx = await s.browser.new_context(**dict(H.VIEWPORTS[vp], user_agent=H.VIEWPORTS[vp]["user_agent"] + " " + H.QA_UA_TOKEN))
            s.contexts.append(ctx)
            pg = await ctx.new_page()
            await pg.add_init_script("""(() => { window.__dl = []; const tick = () => { const g = document.querySelector('.pdp-image-grid');
              if (g) { const hid = getComputedStyle(g).visibility === 'hidden'; const v = [...g.children].filter(e => e.classList.contains('is-visible')).map(e => e.dataset.mediaId);
                window.__dl.push((hid ? 'H:' : 'V:') + (v[0] || '')); } if (window.__dl.length < 600) requestAnimationFrame(tick); }; requestAnimationFrame(tick); })();""")
            await pg.goto(H.URLS[PK] + extra, wait_until="domcontentloaded", timeout=90000)
            await pg.wait_for_timeout(6000)
            frames = await pg.evaluate("() => window.__dl")
            shown = [f for f in frames if f.startswith("V:")]
            st = await state(pg)
            ok("%s link %s: first visible frame is %s" % (vp, extra or "(no ?pack=)", first[2:]),
               shown and all(f == first for f in shown) and st["vis"][:1] == [first[2:]] and not st["pending"]
               and abs(st["leadLeft"] or 0) <= 2 and st["scrollLeft"] == 0,
               {"first": frames[:6], "visible_kinds": sorted(set(shown))[:6], "end": st["vis"][:3], "leadLeft": st["leadLeft"], "scroll": st["scrollLeft"]})
            await H.page_shot(pg, "gallery/%s_deeplink%s" % (vp, extra.replace("&", "_").replace("=", "")))

        # ------------------------------------------------ the two original PDPs: nothing of this exists there
        for site in (US, SC):
            pg = await s.open(site, "m")
            o = await pg.evaluate("""() => ({gallery: typeof window.ClxPackGallery, gal: !!document.querySelector('[data-pk-gal],[data-pk-synth]'),
              pack: !!document.querySelector('.clx-pk'), qtyBreak: !!document.querySelector('[class*="clx-qb"], [id^="clx-qb"], [data-qb]'),
              boot: !!document.querySelector('.shopify-section[id*="clx_pack_boot"]')})""")
            ok("%s original PDP: no pack widget, no pack gallery" % site, o["gallery"] == "undefined" and not o["gal"] and not o["pack"] and not o["boot"], o)

    json.dump(report, open(os.path.join(DATA, "qa_gallery_live.json" if LIVE else "qa_gallery.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("\n%d checks, %d failed%s" % (len(report), len(fails), (": " + ", ".join(fails)) if fails else ""))
    return not fails


if __name__ == "__main__":
    if "--baseline" in sys.argv:
        asyncio.run(baseline())
    else:
        sys.exit(0 if asyncio.run(check()) else 1)
