"""Round-2 behaviour matrix on Celeste (dev theme 146164154419), ONE page load per run, every /cart/add aborted here
(cart lines are checked in t_cart2.py). Order matters: the no-size rows run first because a theme size cannot be un-picked.
usage: python t_matrix.py us m      (site us|sc, viewport m|d|m375; m375 runs the phone-only subset)"""
import asyncio, json, os, re, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H

SITE = sys.argv[1] if len(sys.argv) > 1 else "us"
VP = sys.argv[2] if len(sys.argv) > 2 else "m"
PHONE = VP in ("m", "m375")
SUBSET = VP == "m375"
LOCAL = os.path.join(r2b.AUDIT, "..", "theme", "snippets", "clx-pack.liquid")

W = ".clx-pk "
OV = ".clx-pk-sheet "
TIER = {6: W + ".clx-pk__tiers > label:nth-child(1)", 3: W + ".clx-pk__tiers > label:nth-child(2)", 1: W + ".clx-pk__tiers > label:nth-child(3)"}
ATC = W + "[data-pk-atc]"
BLOCKS = [".clx-pk__qty", ".clx-pk__colors", ".clx-pk__bundle-inner", ".clx-pk__price-row"]
SIX_TOP = {"us": ["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Almond Milk"],
           "sc": ["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Blue Flower Gray"]}
B1 = {"us": "3x Black, 3x Almond Milk", "sc": "3x Black, 3x Blue Flower Gray"}
B3x = {"us": "2x Black, 2x Carbon, 2x Almond Milk", "sc": "2x Black, 2x Carbon, 2x Volcanic Ash"}

GATE_JS = r"""(sid) => { const n = document.getElementById('pdp-add-to-bag-' + sid); window.__nativeClicks = window.__nativeClicks || 0;
  if (n && !n.__spy) { n.__spy = 1; n.addEventListener('click', () => { window.__nativeClicks++; }, true); }
  const l = document.getElementById('pdp-size-label-' + sid); const b = l && l.closest('.pdp-size-option-block'); if (b) b.setAttribute('data-audit-sizeblk', '1');
  return !!b; }"""
SIZEANIM_JS = r"""() => { const b = document.querySelector('[data-audit-sizeblk]'); if (!b) return null; return b.getAnimations().map(a => (a.animationName || a.id || 'anim') + ':' + a.playState); }"""


async def run(pg, C):
    sid = await pg.evaluate("() => document.querySelector('.clx-pk').getAttribute('data-section-id')")
    opt = lambda pos, val: '.pdp-option-selector[data-section-id="%s"][data-option-position="%s"][data-option-value="%s"]' % (sid, pos, val)
    size = lambda v: opt(3, v)
    await pg.evaluate(GATE_JS, sid)
    snap = lambda label, extra=None: S.snap(pg, C, label, extra)
    adds0 = lambda: len(pg._blocked_adds)
    netadds = lambda: pg.evaluate("() => (window.__net || []).filter(n => /cart\\/add/.test(n.url)).length")

    # ---------------------------------------------------------------- 0. build check
    live = await pg.evaluate("() => { const s = [...document.querySelectorAll('script')].find(x => x.textContent.includes('clx-pk-sheet-') || x.textContent.includes(\"'clx-pk-' + SID\")); return s ? s.textContent : ''; }")
    src = open(LOCAL, encoding="utf-8").read()
    m = re.search(r"<script>\n(\(function \(\) \{.*?\}\(\)\);)\n</script>", src, re.S)
    local = m.group(1).replace("{{ pk_sid | json }}", json.dumps(sid)) if m else ""
    same = live.strip() == local.strip()
    if not same:
        a, b = live.strip(), local.strip()
        k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        C.info("0", "live script vs local file: first difference", {"at": k, "live": a[max(0, k - 80):k + 120], "local": b[max(0, k - 80):k + 120]})
    C.check("0", "live widget script == local clx-pack.liquid script", same, True, {"liveLen": len(live), "localLen": len(local)})

    # ---------------------------------------------------------------- 11. entrance animations (load)
    await pg.wait_for_timeout(1200)
    anim = await pg.evaluate("() => (window.__anim || []).slice()")
    blocks = await pg.evaluate("""(sels) => sels.map(s => { const el = document.querySelector('.clx-pk ' + s); const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
        return {sel: s, anim: el.classList.contains('clx-pk-anim'), vis: el.classList.contains('is-visible'), op: cs.opacity, tf: cs.transform, inView: r.top < innerHeight && r.bottom > 0 && r.height > 0, top: Math.round(r.top), h: Math.round(r.height)}; })""", BLOCKS)
    C.info("11", "anim timeline at load (ms since document start)", anim)
    C.info("11", "blocks at load", blocks)
    for b in blocks:
        if b["inView"]:
            C.check("11", "above the fold at load ends visible: " + b["sel"], b["op"] == "1" and b["vis"], "opacity 1 + is-visible", b)
    # scroll each block into view: it must end at opacity 1 (bundle is hidden until a pack is customized)
    for sel in BLOCKS:
        if sel == ".clx-pk__bundle-inner":
            continue
        await S.center(pg, W + sel, wait=900)
        o = await pg.evaluate("(s) => { const el = document.querySelector(s); return getComputedStyle(el).opacity + '|' + el.classList.contains('is-visible'); }", W + sel)
        C.check("11", "after scrolling into view, visible: " + sel, o == "1|true", "1|true", o)
    anim = await pg.evaluate("() => (window.__anim || []).slice()")
    animio = await pg.evaluate("() => (window.__animIO || []).slice()")
    C.info("11", "first intersection per block (our own IO, same frame as the widget's)", animio)
    C.info("11", "class timeline", anim)
    for blk in ("clx-pk__qty", "clx-pk__colors", "clx-pk__price-row"):
        tv = [a["t"] for a in anim if a["el"] == blk and a["cls"] == "is-visible"]
        ti = next((a["t"] for a in animio if a["el"] == blk), None)
        if not tv or ti is None:
            C.check("11", "reveal timing measurable: " + blk, False, "is-visible + intersection", {"isVisible": tv, "intersect": ti})
            continue
        dq = tv[0] - ti
        C.check("11", "fades in once (one is-visible transition): " + blk, len(tv) == 1, 1, len(tv))
        if blk == "clx-pk__qty" and not PHONE:
            C.check("11", "desktop: tiers wait ~500ms after intersecting (TC data-animate-delay)", 450 <= dq <= 800, "~500ms", {"intersect": ti, "isVisible": tv[0], "delta": dq})
        else:
            C.check("11", "reveals as soon as it intersects: " + blk, dq <= 200, "<=200ms", {"intersect": ti, "isVisible": tv[0], "delta": dq})

    # ---------------------------------------------------------------- 1. no size: Singles "Select A Size"
    s0 = await snap("01 load (Singles, no size)")
    a = s0["atc"]
    C.check("1", "Singles no size: label", a["inner"] == "Select A Size", "Select A Size", a["inner"])
    C.check("1", "Singles no size: aria-disabled, not hard-disabled, opacity .5", a["aria"] == "true" and not a["disabled"] and a["op"] == "0.5", "aria-disabled=true, disabled=false, .5", a)
    await pg.evaluate(S.WATCH_JS, ["[data-audit-sizeblk]", "sz"])
    await S.center(pg, ATC)
    y0 = await pg.evaluate("() => Math.round(scrollY)")
    b = await S.box_of(pg, ATC)
    await pg.mouse.click(b["x"], b["y"])
    mid = None
    for _ in range(12):   # the desktop page's main thread can lag the handler; poll up to ~480ms
        await pg.wait_for_timeout(40)
        st = await pg.evaluate(S.SNAP_JS)
        if st["size"]["highlight"]:
            mid = await snap("01b shake seen after clicking Select A Size", {"anims": await pg.evaluate(SIZEANIM_JS)})
            break
    mid = mid or await snap("01b no shake within ~480ms", {"anims": await pg.evaluate(SIZEANIM_JS)})
    await pg.wait_for_timeout(800)
    end = await snap("01c +~900ms")
    w = await pg.evaluate("() => window.__w_sz")
    nat = await pg.evaluate("() => window.__nativeClicks")
    C.check("1", "click: size block shakes (clx-pk-highlight on, animation running)", mid["size"]["highlight"] and any("clx-size-shake" in x for x in (mid["extra"]["anims"] or [])), "highlight + clx-size-shake", {"cls": mid["size"]["highlight"], "anims": mid["extra"]["anims"]})
    on = [int(x.split("ms")[0]) for x in w if "clx-pk-highlight" in x]
    off = [int(x.split("ms")[0]) for x in w if "clx-pk-highlight" not in x]
    C.check("1", "click: highlight removed after ~500ms", (not end["size"]["highlight"]) and on and off and 400 <= off[-1] - on[0] <= 650, "~500ms", w)
    C.check("1", "click: no scroll", abs(end["scrollY"] - y0) <= 2, y0, end["scrollY"])
    C.check("1", "click: no toast / inline error / theme shake", not end["gate"]["toasts"] and end["gate"]["err"] in (None, "hidden") and not end["size"]["themeMissing"], "none", end["gate"])
    C.check("1", "click: no add, native Add to Bag not clicked", adds0() == 0 and (await netadds()) == 0 and not nat, "0", {"blocked": adds0(), "nativeClicks": nat})
    for key in ("Enter", "Space"):
        await pg.evaluate("(s) => document.querySelector(s).focus()", ATC)
        y1 = await pg.evaluate("() => Math.round(scrollY)")
        await pg.evaluate(S.WATCH_JS, ["[data-audit-sizeblk]", "sz"])
        await pg.keyboard.press(key)
        await pg.wait_for_timeout(100)
        k1 = await snap("01d %s on Select A Size" % key)
        await pg.wait_for_timeout(800)
        k2 = await snap("01e %s +900ms" % key)
        C.check("1", "%s: shakes the size block only (no scroll/toast/add)" % key,
                k1["size"]["highlight"] and abs(k2["scrollY"] - y1) <= 2 and not k2["gate"]["toasts"] and k2["gate"]["err"] in (None, "hidden") and adds0() == 0 and not (await pg.evaluate("() => window.__nativeClicks")),
                "shake only", {"hl": k1["size"]["highlight"], "dy": k2["scrollY"] - y1, "gate": k2["gate"], "adds": adds0()})


    if not SUBSET:
        # ------------------------------------------------------------ 4/5. tiers, expanders, colours line
        await S.mclick(pg, TIER[3], wait=600)
        t3 = await snap("04 tier 3-Pack")
        C.check("4", "3-Pack: ?pack=3 in the URL", "pack=3" in t3["url"], "pack=3", t3["url"])
        C.check("4", "3-Pack opens on its Top Seller (a0)", [t["id"] for t in t3["tiles"] if t["on"]] == ["a0"], ["a0"], [t["id"] for t in t3["tiles"] if t["on"]])
        C.check("5", "3-Pack Top Seller colours line (3 names -> 2 + '+1 More')", t3["colorsValue"] == "Black, Mood Indigo" and t3["toggle"] == "+1 More|false", "Black, Mood Indigo | +1 More", [t3["colorsValue"], t3["toggle"]])
        await S.mclick(pg, W + "[data-pk-colors-toggle]", wait=300)
        await S.mclick(pg, W + "[data-pk-plus]", wait=400)
        ex = await snap("04b colours Hide + tiles '+' open")
        C.check("5", "expanded colours line (no repeats -> no counts)", ex["colorsValue"] == "Black, Mood Indigo, Hot Fudge" and ex["toggle"] == "Hide|true", "Black, Mood Indigo, Hot Fudge | Hide", [ex["colorsValue"], ex["toggle"]])
        C.check("4", "'+' expands the tiles", ex["tilesAll"] is True, True, ex["tilesAll"])
        await S.mclick(pg, W + '[data-pk-preset="a2"]', wait=400)
        h = await snap("04c another tile while 'Hide' is open")
        C.check("4", "'Hide' kept across tile changes (TC setupToggleColors)", h["toggle"] == "Hide|true", "Hide|true", [h["toggle"], h["colorsValue"]])
        await S.mclick(pg, W + '[data-pk-preset="a1"]', wait=400)
        mono3 = await snap("05 3-Pack single-colour tile a1")
        C.check("5", "'3x Black' (3-Pack, one colour)", mono3["colorsValue"] == "3x Black" and mono3["toggle"] is None, "3x Black", [mono3["colorsValue"], mono3["toggle"]])

        await S.mclick(pg, TIER[6], wait=600)
        t6 = await snap("04d tier 6-Pack (expanders were open, a1 selected)")
        C.check("4", "6-Pack: ?pack=6 in the URL", "pack=6" in t6["url"], "pack=6", t6["url"])
        C.check("4", "tier change collapses expanders ('+', colours toggle)", t6["tilesAll"] is False and (t6["toggle"] or "").endswith("|false"), "collapsed", [t6["tilesAll"], t6["toggle"]])
        C.check("4", "6-Pack opens on its own Top Seller (b0)", [t["id"] for t in t6["tiles"] if t["on"]] == ["b0"], ["b0"], [t["id"] for t in t6["tiles"] if t["on"]])
        lab = await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-preset=\"b0\"]').getAttribute('aria-label')")
        cols = [c.strip() for c in lab.split(":", 1)[1].split(",")]
        C.check("4", "6-Pack Top Seller = 6 distinct colours", len(cols) == 6 and len(set(cols)) == 6 and cols == SIX_TOP[SITE], SIX_TOP[SITE], cols)
        await S.mclick(pg, W + "[data-pk-colors-toggle]", wait=300)
        e6 = await snap("05b 6-Pack Top Seller expanded")
        C.check("5", "6-Pack Top Seller expanded colours (6 names, no counts)", e6["colorsValue"] == ", ".join(SIX_TOP[SITE]), ", ".join(SIX_TOP[SITE]), e6["colorsValue"])
        await S.mclick(pg, W + "[data-pk-colors-toggle]", wait=300)   # collapse again ('Hide' is kept across tiles by design)
        await S.mclick(pg, W + '[data-pk-preset="b1"]', wait=400)
        c1 = await snap("05c 6-Pack tile b1")
        C.check("5", "'%s'" % B1[SITE], c1["colorsValue"] == B1[SITE] and c1["toggle"] is None, B1[SITE], [c1["colorsValue"], c1["toggle"]])
        await S.mclick(pg, W + '[data-pk-preset="b2"]', wait=400)
        c2 = await snap("05d 6-Pack tile b2")
        C.check("5", "'6x Black'", c2["colorsValue"] == "6x Black" and c2["toggle"] is None, "6x Black", [c2["colorsValue"], c2["toggle"]])
        await S.mclick(pg, W + "[data-pk-plus]", wait=400)
        await S.mclick(pg, W + '[data-pk-preset="b3"]', wait=400)
        c3 = await snap("05e 6-Pack tile b3 collapsed")
        await S.mclick(pg, W + "[data-pk-colors-toggle]", wait=300)
        c3e = await snap("05f 6-Pack tile b3 expanded")
        C.check("5", "b3 collapsed: 2 names + '+1 More'", c3["toggle"] == "+1 More|false" and c3["colorsValue"] == "Black, Carbon", "Black, Carbon | +1 More", [c3["colorsValue"], c3["toggle"]])
        C.check("5", "b3 expanded: '%s'" % B3x[SITE], c3e["colorsValue"] == B3x[SITE], B3x[SITE], c3e["colorsValue"])
        await S.mclick(pg, TIER[3], wait=600)
        back3 = await snap("04e back to 3-Pack from 6-Pack b3 (Hide + '+' open)")
        C.check("4", "6->3: collapsed, Top Seller a0", back3["tilesAll"] is False and back3["toggle"] == "+1 More|false" and [t["id"] for t in back3["tiles"] if t["on"]] == ["a0"],
                "collapsed + a0", [back3["tilesAll"], back3["toggle"], [t["id"] for t in back3["tiles"] if t["on"]]])
        await S.mclick(pg, TIER[1], wait=600)
        t1 = await snap("04f Singles")
        C.check("4", "Singles: pack param removed", "pack=" not in t1["url"], "no pack=", t1["url"])
        await S.mclick(pg, TIER[3], wait=600)


        # ------------------------------------------------------------ 3/1. Customize with no size
        y0 = await pg.evaluate("() => Math.round(scrollY)")
        await S.center(pg, W + '[data-pk-edit="a0"]')
        y1 = await pg.evaluate("() => Math.round(scrollY)")
        b = await S.box_of(pg, W + '[data-pk-edit="a0"]')
        await pg.mouse.click(b["x"], b["y"])
        await pg.wait_for_timeout(1400)
        cu = await snap("03 Customize a0 (no size)")
        C.check("3", "Customize: bundle mode, slots pre-filled", cu["mode"] == "bundle" and len([x for x in cu["slots"] if x != "+"]) == 3, "bundle, 3 filled", [cu["mode"], cu["slots"]])
        centred(C, "3", "Customize scrolls the bundle to the centre", cu, y1)
        C.check("11", "bundle block fades in once shown (opacity 1)", cu["bundleInnerOpacity"] == "1", "1", cu["bundleInnerOpacity"])
        C.check("1", "unfinished bundle, no size: 'Choose Legging Sizes' disabled", cu["atc"]["inner"] == "Choose Legging Sizes" and cu["atc"]["disabled"], "Choose Legging Sizes (disabled)", cu["atc"])
        # click the hard-disabled button: pointer-events none -> the buy row receives it -> shake the size block
        await pg.evaluate(S.WATCH_JS, ["[data-audit-sizeblk]", "sz"])
        await S.center(pg, ATC)
        y2 = await pg.evaluate("() => Math.round(scrollY)")
        b = await S.box_of(pg, ATC)
        await pg.mouse.click(b["x"], b["y"])
        await pg.wait_for_timeout(100)
        d1 = await snap("01f click disabled 'Choose Legging Sizes' (no main size)")
        await pg.wait_for_timeout(800)
        d2 = await snap("01g +900ms")
        C.check("1", "unfinished bundle + no main size: click shakes the size block only", d1["size"]["highlight"] and abs(d2["scrollY"] - y2) <= 2 and not d2["gate"]["toasts"] and adds0() == 0,
                "shake only", {"hl": d1["size"]["highlight"], "dy": d2["scrollY"] - y2, "gate": d2["gate"], "adds": adds0(), "w": await pg.evaluate("() => window.__w_sz")})


        # ------------------------------------------------------------ 8/7. popup in edit mode with no size; keyboard
        await S.mclick(pg, W + '[data-pk-slot="0"]', wait=300)
        await S.wait_popup(pg, "true")
        p0 = await snap("08 popup on sizeless slot 1 (edit)")
        C.check("8", "edit mode, no size: confirm 'Select A Size' (capitalize), disabled", p0["popup"]["confirmInner"] == "Select A Size" and p0["popup"]["confirmDisabled"] and p0["popup"]["confirmTT"] == "capitalize", "Select A Size", p0["popup"])
        C.check("7", "popup: one tab stop per chip group (lengths, sizes, swatches)", p0["popup"]["ti0"] == [1, 1, 1], [1, 1, 1], p0["popup"]["ti0"])
        C.check("7", "popup opens with focus on the close button", "clx-pk-sheet__close" in (p0["active"] or ""), "close button", p0["active"])
        # size chips: none checked -> the first is the tab stop; ArrowRight selects S and focuses it
        await pg.evaluate("() => document.querySelector('.clx-pk-sheet [data-pk-sizes] [tabindex=\"0\"]').focus()")
        await pg.keyboard.press("ArrowRight")
        await pg.wait_for_timeout(250)
        k1 = await snap("07 popup size ArrowRight")
        await pg.keyboard.press("ArrowRight")
        await pg.wait_for_timeout(250)
        k2 = await snap("07b popup size ArrowRight again")
        await pg.keyboard.press("ArrowLeft")
        await pg.wait_for_timeout(250)
        k3 = await snap("07c popup size ArrowLeft")
        C.check("7", "popup size chips: arrows move + select + focus", k1["popup"]["size"] == "S" and "[S]" in k1["active"] and k2["popup"]["size"] == "M" and "[M]" in k2["active"] and k3["popup"]["size"] == "S" and "[S]" in k3["active"],
                "S, M, S (focused)", [k1["popup"]["size"], k1["active"], k2["popup"]["size"], k3["popup"]["size"], k3["active"]])
        C.check("8", "edit mode with a size: confirm 'Update'", k1["popup"]["confirmInner"] == "Update" and not k1["popup"]["confirmDisabled"], "Update", k1["popup"]["confirmInner"])
        C.check("7", "popup: still one tab stop per group after arrows", k3["popup"]["ti0"] == [1, 1, 1], [1, 1, 1], k3["popup"]["ti0"])
        await pg.evaluate("() => document.querySelector('.clx-pk-sheet [data-pk-lens] [aria-checked=\"true\"]').focus()")
        await pg.keyboard.press("ArrowRight")
        await pg.wait_for_timeout(250)
        l1 = await snap("07d popup length ArrowRight")
        await pg.keyboard.press("ArrowLeft")
        await pg.wait_for_timeout(250)
        l2 = await snap("07e popup length ArrowLeft")
        C.check("7", "popup length chips: arrows move + select + focus", l1["popup"]["len"] == "Full Length" and "[Full Length]" in l1["active"] and l2["popup"]["len"] == "7/8 Length" and "[7/8 Length]" in l2["active"],
                "Full Length, 7/8 Length", [l1["popup"]["len"], l1["active"], l2["popup"]["len"], l2["active"]])
        c0 = (await snap("07f"))["popup"]["colour"]
        await pg.evaluate("() => document.querySelector('.clx-pk-sheet [data-pk-sheet-swatches] [aria-checked=\"true\"]').focus()")
        await pg.keyboard.press("ArrowRight")
        await pg.wait_for_timeout(300)
        w1 = await snap("07g popup swatch ArrowRight")
        await pg.keyboard.press("ArrowLeft")
        await pg.wait_for_timeout(300)
        w2 = await snap("07h popup swatch ArrowLeft")
        C.check("7", "popup swatches: arrows move + select + focus", w1["popup"]["colour"] != c0 and ("[%s]" % w1["popup"]["colour"]) in w1["active"] and w2["popup"]["colour"] == c0 and ("[%s]" % c0) in w2["active"],
                "next colour then back", [c0, w1["popup"]["colour"], w1["active"], w2["popup"]["colour"], w2["active"]])
        # Enter / Space on a chip (native buttons)
        await pg.evaluate("() => document.querySelector('.clx-pk-sheet [data-pk-size=\"XL\"]').focus()")
        await pg.keyboard.press("Enter")
        await pg.wait_for_timeout(250)
        e1 = await snap("07i Enter on XL chip")
        await pg.evaluate("() => document.querySelector('.clx-pk-sheet [data-pk-size=\"L\"]').focus()")
        await pg.keyboard.press("Space")
        await pg.wait_for_timeout(250)
        e2 = await snap("07j Space on L chip")
        C.check("7", "popup chips: Enter and Space select", e1["popup"]["size"] == "XL" and e2["popup"]["size"] == "L", "XL then L", [e1["popup"]["size"], e2["popup"]["size"]])
        await popup_media_checks(pg, C)
        await S.mclick(pg, OV + "[data-pk-confirm]", scroll=False, wait=300)
        await S.wait_popup(pg, "false")
        await pg.wait_for_timeout(300)
        m1 = await snap("02 slot 1 = L, slots 2-3 unsized")
        C.info("7", "focus after confirm (TC also loses it: renderSlots replaces the opener before closeSheet)", m1["active"])
        mixed_ok(C, "2", "partly unsized bundle -> 'Mixed Sizes', no size looks active", m1)
        # fill the rest with different sizes
        await edit_slot(pg, 1, "M")
        await edit_slot(pg, 2, "L")
        m2 = await snap("02b slots L, M, L")
        mixed_ok(C, "2", "different slot sizes -> 'Mixed Sizes', no size looks active", m2)
        C.check("2", "complete mixed bundle: 'Add To Cart' enabled", m2["atc"]["inner"] == "Add To Cart" and not m2["atc"]["disabled"], "Add To Cart", m2["atc"])
        await edit_slot(pg, 1, "L")
        m3 = await snap("02c all slots L")
        C.check("2", "every slot the same size -> that size shows", m3["size"]["label"] == "L" and not m3["size"]["mixed"] and m3["size"]["active"] == ["L"] and m3["size"]["activeLook"] != m3["size"]["idleLook"],
                "label L, L looks active", m3["size"])
        await S.mclick(pg, size("S"), wait=900)
        m4 = await snap("02d main size -> S")
        C.check("2", "main size change: every slot follows", all(":S" in x for x in m4["slots"]) and m4["size"]["label"] == "S" and not m4["size"]["mixed"], "all S", [m4["slots"], m4["size"]["label"]])
        await edit_slot(pg, 0, "M")
        m5 = await snap("02e slot 1 -> M (mixed M,S,S)")
        mixed_ok(C, "2", "M,S,S -> 'Mixed Sizes'", m5)
        await S.mclick(pg, size("S"), wait=900)
        m6 = await snap("02f re-click main S while 'Mixed Sizes'")
        C.check("2", "re-clicking the (hidden-active) main size re-sizes every slot", all(":S" in x for x in m6["slots"]) and m6["size"]["label"] == "S", "all S", [m6["slots"], m6["size"]["label"], m6["size"]["active"]])

        # ------------------------------------------------------------ 3. re-customize keeps sizes by index; Custom Pack centres
        await edit_slot(pg, 0, "M")
        await edit_slot(pg, 1, "L")
        await edit_slot(pg, 2, "M")
        await S.center(pg, W + '[data-pk-edit="a1"]')
        yb = await pg.evaluate("() => Math.round(scrollY)")
        b = await S.box_of(pg, W + '[data-pk-edit="a1"]')
        await pg.mouse.click(b["x"], b["y"])
        await pg.wait_for_timeout(1400)
        rc = await snap("03b Customize a1 with the bundle open (M,L,M)")
        sz = [x.split(":")[1].split(" ")[0] if ":" in x else None for x in rc["slots"]]
        C.check("3", "re-customize keeps each slot's size by index", sz == ["M", "L", "M"] and all(x.startswith("Black:") for x in rc["slots"]), "Black M, L, M", rc["slots"])
        centred(C, "3", "re-customize scrolls the bundle to the centre", rc, yb)
        await S.center(pg, W + "[data-pk-byo]")
        yb = await pg.evaluate("() => Math.round(scrollY)")
        b = await S.box_of(pg, W + "[data-pk-byo]")
        await pg.mouse.click(b["x"], b["y"])
        await pg.wait_for_timeout(1400)
        cp = await snap("03c Custom Pack")
        C.check("3", "Custom Pack: empty slots", cp["slots"] == ["+", "+", "+"] and cp["count"] == "0 / 3", "+,+,+", [cp["slots"], cp["count"]])
        centred(C, "3", "Custom Pack scrolls the bundle to the centre", cp, yb)

        # ------------------------------------------------------------ 8/7. popup: add mode label, Escape / X / backdrop focus
        await S.mclick(pg, W + '[data-pk-slot="0"]', wait=300)
        await S.wait_popup(pg, "true")
        a1 = await snap("08b popup add mode (main size set)")
        C.check("8", "add mode with a size: 'Add To Bundle'", a1["popup"]["confirmInner"] == "Add To Bundle" and not a1["popup"]["confirmDisabled"], "Add To Bundle", a1["popup"]["confirmInner"])
        await pg.keyboard.press("Escape")
        await S.wait_popup(pg, "false")
        es = await snap("07k Escape")
        C.check("7", "Escape closes the popup", es["popup"]["open"] == "false", "false", es["popup"]["open"])
        C.check("7", "focus returns to the slot after Escape", "[slot 0]" in (es["active"] or ""), "slot 0", es["active"])
        await S.mclick(pg, W + '[data-pk-slot="0"]', wait=300)
        await S.wait_popup(pg, "true")
        await S.mclick(pg, OV + "[data-pk-close]", scroll=False, wait=300)
        await S.wait_popup(pg, "false")
        xs = await snap("07l close X")
        C.check("7", "focus returns to the slot after X", xs["popup"]["open"] == "false" and "[slot 0]" in (xs["active"] or ""), "slot 0", [xs["popup"]["open"], xs["active"]])
        await S.mclick(pg, W + '[data-pk-slot="0"]', wait=300)
        await S.wait_popup(pg, "true")
        await pg.mouse.click(8, 40)
        await S.wait_popup(pg, "false")
        bd = await snap("07m backdrop")
        C.check("7", "focus returns to the slot after the backdrop", bd["popup"]["open"] == "false" and "[slot 0]" in (bd["active"] or ""), "slot 0", [bd["popup"]["open"], bd["active"]])
        # keyboard-open: Enter on a focused slot opens; Escape returns focus to it
        await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-slot=\"1\"]').focus()")
        await pg.keyboard.press("Enter")
        await S.wait_popup(pg, "true")
        ko = await snap("07n Enter on slot 2")
        await pg.keyboard.press("Escape")
        await S.wait_popup(pg, "false")
        kc = await snap("07o Escape")
        C.check("7", "Enter on a slot opens the popup; Escape returns focus to it", ko["popup"]["open"] == "true" and kc["popup"]["open"] == "false" and "[slot 1]" in (kc["active"] or ""), "open, then slot 1", [ko["popup"]["open"], kc["active"]])

        # ------------------------------------------------------------ 10. bounce re-arms
        await bounce(pg, C)

        # ------------------------------------------------------------ 7. keyboard: tiles, Enter/Space, Custom Pack, Tab stops
        await S.mclick(pg, W + '[data-pk-preset="a0"]', wait=500)
        await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-preset=\"a0\"]').focus()")
        t0 = await snap("07p tiles: a0 focused")
        await pg.keyboard.press("ArrowRight")
        await pg.wait_for_timeout(300)
        t1 = await snap("07q tiles ArrowRight")
        await pg.keyboard.press("ArrowLeft")
        await pg.wait_for_timeout(300)
        t2 = await snap("07r tiles ArrowLeft")
        await pg.keyboard.press("ArrowLeft")
        await pg.wait_for_timeout(300)
        t3w = await snap("07s tiles ArrowLeft (wrap)")
        on = lambda st: [t["id"] for t in st["tiles"] if t["on"]]
        ti0 = lambda st: len([t for t in st["tiles"] if t["ti"] == "0"])
        C.check("7", "tiles: one tab stop (tabindex 0) among the pack tiles", ti0(t0) == 1 and ti0(t1) == 1, 1, [ti0(t0), ti0(t1)])
        C.check("7", "tiles: arrows move + select + focus (skip Custom Pack, wrap)", on(t1) == ["a1"] and "[a1]" in t1["active"] and on(t2) == ["a0"] and "[a0]" in t2["active"] and on(t3w) == ["a2"] and "[a2]" in t3w["active"],
                "a1, a0, a2", [on(t1), t1["active"], on(t2), t2["active"], on(t3w), t3w["active"]])
        await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-preset=\"a1\"]').focus()")
        await pg.keyboard.press("Enter")
        await pg.wait_for_timeout(300)
        en = await snap("07t Enter on a1")
        await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-preset=\"a0\"]').focus()")
        await pg.keyboard.press("Space")
        await pg.wait_for_timeout(300)
        sp = await snap("07u Space on a0")
        C.check("7", "tiles: Enter and Space select", on(en) == ["a1"] and on(sp) == ["a0"], "a1 then a0", [on(en), on(sp)])
        # tab walk from the checked tier radio
        await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-tier]:checked').focus()")
        walk = []
        for _ in range(9):
            await pg.keyboard.press("Tab")
            await pg.wait_for_timeout(60)
            walk.append((await pg.evaluate(S.SNAP_JS))["active"])
        tiles_in_walk = [x for x in walk if x and "clx-pk__tile-btn" in x and "[a" in x]
        C.check("7", "Tab walk: the pack tiles are ONE tab stop", len(tiles_in_walk) == 1, 1, walk)
        await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-byo]').focus()")
        await pg.keyboard.press("Space")
        await pg.wait_for_timeout(900)
        by = await snap("07v Space on Custom Pack")
        C.check("7", "Space on the Custom Pack tile opens the empty bundle", by["mode"] == "bundle" and by["slots"] == ["+", "+", "+"], "bundle, empty", [by["mode"], by["slots"]])
        await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-edit=\"a2\"]').focus()")
        await pg.keyboard.press("Enter")
        await pg.wait_for_timeout(900)
        ec = await snap("07w Enter on Customize a2")
        C.check("7", "Enter on a Customize button customizes", ec["mode"] == "bundle" and all(x != "+" for x in ec["slots"]), "bundle, filled", [ec["mode"], ec["slots"]])
        # swatches (Singles): one tab stop, arrows move + select
        await S.mclick(pg, TIER[1], wait=700)
        await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-swatches] [aria-checked=\"true\"]').focus()")
        s1 = await snap("07x swatches: checked focused")
        await pg.keyboard.press("ArrowRight")
        await pg.wait_for_timeout(500)
        s2 = await snap("07y swatches ArrowRight")
        await pg.keyboard.press("ArrowLeft")
        await pg.wait_for_timeout(500)
        s3 = await snap("07z swatches ArrowLeft")
        C.check("7", "swatches: one tab stop", s1["swatches"]["ti0"] == 1 and s2["swatches"]["ti0"] == 1, 1, [s1["swatches"]["ti0"], s2["swatches"]["ti0"]])
        C.check("7", "swatches: arrows move + select + focus (main colour follows)",
                s2["swatches"]["on"] != s1["swatches"]["on"] and ("[%s]" % s2["swatches"]["on"]) in (s2["active"] or "") and s2["mainColour"] == s2["swatches"]["on"] and s3["swatches"]["on"] == s1["swatches"]["on"] and ("[%s]" % s1["swatches"]["on"]) in (s3["active"] or ""),
                "next colour, then back, focused", [s1["swatches"]["on"], s2["swatches"]["on"], s2["active"], s2["mainColour"], s3["swatches"]["on"], s3["active"]])

        # ------------------------------------------------------------ 9. Apply Code
        await S.mclick(pg, TIER[3], wait=700)
        await S.mclick(pg, size("M"), wait=900)
        pre = await snap("09 3-Pack Top Seller at M, before the code")
        await S.center(pg, W + "[data-pk-dc-btn]")
        b = await S.box_of(pg, W + "[data-pk-dc-btn]")
        await pg.mouse.click(b["x"], b["y"])
        early = []
        for _ in range(6):
            early.append((await pg.evaluate(S.SNAP_JS))["code"])
            if early[-1]["applied"] == "true":
                break
            await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(3500)
        post = await snap("09b after Apply Code")
        try:
            clip_read = await pg.evaluate("async () => { try { return await navigator.clipboard.readText(); } catch (e) { return 'ERR ' + e.name; } }")
        except Exception as e:
            clip_read = "ERR " + str(e)[:60]
        C.check("9", "loading state with aria-busy while the code applies", any(x["loading"] and x["busy"] == "true" and x["disabled"] for x in early), "is-loading + aria-busy + disabled", early)
        C.check("9", "applied state; aria-busy cleared", post["code"]["applied"] == "true" and post["code"]["busy"] is None and post["code"]["disabled"] and "Getting 20% OFF with FALLSALE" in post["code"]["text"], "applied", post["code"])
        C.check("9", "copies FALLSALE (writeText spy)", post["clip"] == ["FALLSALE"], ["FALLSALE"], post["clip"])
        C.info("9", "navigator.clipboard.readText() in this headless context", clip_read)
        C.check("9", "3-Pack prices before/after: $149.70 -> $99.80 (per $33.26), code $79.84 -> per $26.61",
                pre["price"]["was"] == "$149.70" and pre["price"]["total"] == "$99.80" and (pre["price"]["per"] or "").startswith("$33.26") and pre["price"]["dc"] == "$79.84"
                and post["price"]["total"] == "$99.80" and (post["price"]["per"] or "").startswith("$26.61") and "$79.84" in post["code"]["text"] if SITE == "us" else True,
                "us values", [pre["price"], post["price"], post["code"]["text"]])
        await S.mclick(pg, TIER[6], wait=700)
        p6 = await snap("09c 6-Pack at M, code applied")
        await S.mclick(pg, TIER[1], wait=700)
        p1 = await snap("09d Singles at M, code applied")
        C.info("9", "prices with the code: 3-Pack / 6-Pack / Singles", {"3": [pre["price"], post["price"]], "6": p6["price"], "6code": p6["code"]["text"], "1": p1["price"], "1code": p1["code"]["text"]})
        if SITE == "us":
            C.check("9", "6-Pack with code: $159.99, code $128, per $21.33", p6["price"]["total"] == "$159.99" and "$128" in p6["code"]["text"] and (p6["price"]["per"] or "").startswith("$21.33"), "$159.99 / $128 / $21.33", [p6["price"], p6["code"]["text"]])
            C.check("9", "Singles with code: $49.90, code $39.92", p1["price"]["total"] == "$49.90" and "$39.92" in p1["code"]["text"], "$49.90 / $39.92", [p1["price"], p1["code"]["text"]])

        # ------------------------------------------------------------ 6. sold-out pack (natural on UltraSculpt)
        if SITE == "us":
            await oos_natural(pg, C, sid, opt)

        # ------------------------------------------------------------ 2. proposed fix for the 'Mixed Sizes' look, verified in-page
        await verify_mixed_fix(pg, C, opt)

    else:
        # m375 subset: mixed sizes + popup progress + sticky with an unfinished bundle
        await S.mclick(pg, TIER[3], wait=600)
        await S.mclick(pg, W + '[data-pk-edit="a0"]', wait=1300)
        await S.mclick(pg, W + '[data-pk-slot="0"]', wait=900)
        await popup_media_checks(pg, C)
        await S.mclick(pg, OV + '[data-pk-size="L"]', scroll=True, wait=250)
        await S.mclick(pg, OV + "[data-pk-confirm]", scroll=False, wait=900)
        mixed_ok(C, "2", "m375: partly unsized -> 'Mixed Sizes'", await snap("m375 mixed"))
        await edit_slot(pg, 1, "M")
        await edit_slot(pg, 2, "L")
        mixed_ok(C, "2", "m375: L,M,L -> 'Mixed Sizes'", await snap("m375 mixed 2"))
        await S.mclick(pg, opt(3, "S"), wait=900)
        s4 = await snap("m375 main S")
        C.check("2", "m375: main size change re-sizes every slot", all(":S" in x for x in s4["slots"]) and s4["size"]["label"] == "S", "all S", s4["slots"])
        await r2b.el_shot(pg, ".clx-pk__price-row", "m375_%s_price" % SITE)


def centred(C, row, what, st, y_before):
    # centred, or as close as the page allows (the bundle cannot be centred if the document ends first)
    d = st["bundle"]["cy"] - st["vh"] / 2
    C.check(row, what, abs(d) <= 40 and st["bundleShown"], "|bundle centre - viewport centre| <= 40px",
            {"delta": round(d), "bundleTop": st["bundle"]["top"], "bundleBottom": st["bundle"]["bottom"], "vh": st["vh"], "scrolledBy": st["scrollY"] - y_before})


def mixed_ok(C, row, what, st):
    sz = st["size"]
    C.check(row, what, sz["label"] == "Mixed Sizes" and sz["mixed"] and (sz["activeLook"] == sz["idleLook"]), "label 'Mixed Sizes', active button looks idle",
            {"label": sz["label"], "mixed": sz["mixed"], "active": sz["active"], "activeLook": sz["activeLook"], "idleLook": sz["idleLook"], "slots": st["slots"]})


async def edit_slot(pg, i, size_val):
    await S.mclick(pg, W + '[data-pk-slot="%d"]' % i, wait=300)
    await S.wait_popup(pg, "true")
    await S.mclick(pg, OV + '[data-pk-size="%s"]' % size_val, scroll=True, wait=250)
    await S.mclick(pg, OV + "[data-pk-confirm]", scroll=False, wait=300)
    await S.wait_popup(pg, "false")
    await pg.wait_for_timeout(300)


async def popup_media_checks(pg, C):
    st = await pg.evaluate(S.SNAP_JS)
    pp = st["popup"]
    n = pp["slides"]
    if PHONE:
        ok1 = pp["progress"]["display"] != "none" and abs(pp["progress"]["pct"] - 100.0 / n) < 1.5
        await pg.evaluate("() => { const s = document.querySelector('.clx-pk-sheet [data-pk-strip]'); const sl = s.children; s.scrollLeft = sl.length > 1 ? sl[1].offsetLeft - sl[0].offsetLeft : s.clientWidth; }")
        await pg.wait_for_timeout(600)
        p2 = (await pg.evaluate(S.SNAP_JS))["popup"]
        C.check("8", "phone: progress bar shows (index+1)/N", ok1 and abs(p2["progress"]["pct"] - 200.0 / n) < 1.5, "1/N then 2/N", {"N": n, "first": pp["progress"], "afterOneSwipe": p2["progress"]})
        C.check("8", "phone: arrows hidden", pp["arrows"] == "none", "none", pp["arrows"])
        await pg.evaluate("() => { document.querySelector('.clx-pk-sheet [data-pk-strip]').scrollLeft = 0; }")
        await pg.wait_for_timeout(300)
    else:
        C.check("8", "desktop: progress bar hidden", pp["progress"]["display"] == "none", "none", pp["progress"])
        C.check("8", "desktop: arrows shown", pp["arrows"] == "flex", "flex", pp["arrows"])
        STRIP = OV + "[data-pk-strip]"
        await S.mclick(pg, OV + '[data-pk-arrow="-1"]', scroll=False, wait=150)
        await S.wait_scroll_stable(pg, STRIP)
        a = (await pg.evaluate(S.SNAP_JS))["popup"]
        await S.mclick(pg, OV + '[data-pk-arrow="1"]', scroll=False, wait=150)
        await S.wait_scroll_stable(pg, STRIP)
        b = (await pg.evaluate(S.SNAP_JS))["popup"]
        await S.mclick(pg, OV + '[data-pk-arrow="1"]', scroll=False, wait=150)
        await S.wait_scroll_stable(pg, STRIP)
        c = (await pg.evaluate(S.SNAP_JS))["popup"]
        C.check("8", "desktop arrows loop (prev at start -> end, next at end -> start)", a["scrollLeft"] >= a["maxLeft"] - 2 and a["maxLeft"] > 0 and b["scrollLeft"] <= 1 and c["scrollLeft"] > 1,
                "end, 0, step", {"prev": [a["scrollLeft"], a["maxLeft"]], "next": b["scrollLeft"], "next2": c["scrollLeft"], "N": n})
        # hover zoom follows the pointer
        await pg.evaluate("() => { document.querySelector('.clx-pk-sheet [data-pk-strip]').scrollTo({left: 0, behavior: 'instant'}); }")
        await pg.wait_for_timeout(400)
        bx = await pg.evaluate("() => { const st = document.querySelector('.clx-pk-sheet [data-pk-strip]').getBoundingClientRect(); const s = [...document.querySelectorAll('.clx-pk-sheet .clx-pk-sheet__slide')].find(x => x.getBoundingClientRect().left >= st.left - 1); const r = s.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; }")
        res = []
        for fx, fy in ((0.25, 0.25), (0.75, 0.6)):
            await pg.mouse.move(bx["x"] + bx["w"] * fx, bx["y"] + bx["h"] * fy, steps=4)
            await pg.wait_for_timeout(250)
            res.append(await pg.evaluate("""() => { const s = document.querySelector('.clx-pk-sheet .clx-pk-sheet__slide.is-zoomed') || document.querySelector('.clx-pk-sheet .clx-pk-sheet__slide'); const im = s.querySelector('img'); const cs = getComputedStyle(im);
                return {zoomed: s.classList.contains('is-zoomed'), zx: s.style.getPropertyValue('--zx'), zy: s.style.getPropertyValue('--zy'), tf: cs.transform, origin: cs.transformOrigin}; }"""))
        await pg.mouse.move(bx["x"] + bx["w"] / 2, bx["y"] - 60, steps=3)
        await pg.wait_for_timeout(250)
        left = await pg.evaluate("() => document.querySelectorAll('.clx-pk-sheet .is-zoomed').length")
        z = lambda v: float(v.strip().rstrip("%") or -1)
        C.check("8", "desktop hover zoom x3 follows the pointer, clears on leave",
                res[0]["zoomed"] and res[0]["tf"].startswith("matrix(3") and abs(z(res[0]["zx"]) - 25) < 4 and abs(z(res[0]["zy"]) - 25) < 4 and abs(z(res[1]["zx"]) - 75) < 4 and abs(z(res[1]["zy"]) - 60) < 4 and left == 0,
                "scale 3 at 25%/25% then 75%/60%, none after leave", {"moves": res, "zoomedAfterLeave": left})


async def bounce(pg, C):
    """TC TCustomPack.observeHeaderCta: is-visible removed when the CTA leaves, re-added (bounce re-armed) on each return."""
    await pg.evaluate(S.WATCH_JS, ["[data-pk-cta]", "cta"])
    seq = []
    for i in range(2):
        await pg.evaluate("() => window.scrollTo({top: 0, behavior: 'instant'})")
        await pg.wait_for_timeout(500)
        seq.append(("away", await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-cta]').classList.contains('is-visible')")))
        await S.center(pg, W + "[data-pk-cta]", wait=500)
        an = await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-cta]').getAnimations().map(a => a.animationName + ':' + a.playState + ':' + Math.round(a.currentTime))")
        seq.append(("back", await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-cta]').classList.contains('is-visible')"), an))
    w = await pg.evaluate("() => window.__w_cta")
    readds = len([x for x in w if "is-visible" in x])
    C.check("10", "tap-to-customize bounce re-arms every time the header scrolls back in", readds >= 2 and all(not s[1] for s in seq if s[0] == "away") and all(s[1] and any("clx-cta-bounce" in a for a in s[2]) for s in seq if s[0] == "back"),
            ">=2 re-adds, animation restarted", {"seq": seq, "classLog": w})


async def sticky_tap(pg, C, sid, state, expect_block=True, expect_shake=False):
    """Phones: scroll past the widget until the theme's sticky bar shows, then tap its button."""
    await pg.evaluate("() => { const R = document.querySelector('.clx-pk'); window.scrollTo({top: R.getBoundingClientRect().bottom + scrollY + 700, behavior: 'instant'}); }")
    await pg.wait_for_timeout(900)
    sb = "#pp-sticky-atc-btn-" + sid
    vis = await pg.evaluate("(sid) => { const s = document.getElementById('pp-sticky-atc-' + sid); return s ? s.className + '|' + getComputedStyle(s).display : null; }", sid)
    look = await pg.evaluate("""(sid) => { const s = document.getElementById('pp-sticky-atc-' + sid), b = document.getElementById('pp-sticky-atc-btn-' + sid); if (!s || !b) return null;
        const a = getComputedStyle(s), c = getComputedStyle(b), r = b.getBoundingClientRect();
        return {bar: a.backgroundColor + '|' + a.borderTopWidth + ' ' + a.borderTopColor, btn: c.backgroundColor + '|' + c.color + '|' + c.fontSize + '/' + c.fontWeight, text: b.innerText, w: Math.round(r.width), h: Math.round(r.height),
                info: (() => { const i = s.querySelector('.pp-sticky-product-info'); return i ? getComputedStyle(i).display : null; })()}; }""", sid)
    adds_before = len(pg._blocked_adds)
    await pg.evaluate(S.WATCH_JS, ["[data-pk-slots]", "slots"])
    await pg.evaluate(S.WATCH_JS, ["[data-audit-sizeblk]", "sz"])
    y0 = await pg.evaluate("() => Math.round(scrollY)")
    b = await pg.evaluate("(s) => { const el = document.querySelector(s); if (!el) return null; const r = el.getBoundingClientRect(); return {x: r.x + r.width / 2, y: r.y + r.height / 2}; }", sb)
    if not b:
        C.check("12", "sticky bar present (%s)" % state, False, "present", vis)
        return
    await pg.mouse.click(b["x"], b["y"])
    await pg.wait_for_timeout(1300)
    after = await pg.evaluate(S.SNAP_JS)
    rt = await pg.evaluate("() => Math.round(document.querySelector('.clx-pk').getBoundingClientRect().top)")
    shook = await pg.evaluate("() => (window.__w_slots || []).some(x => x.includes('is-shaking'))")
    szshake = await pg.evaluate("() => (window.__w_sz || []).some(x => x.includes('clx-pk-highlight') || x.includes('is-size-missing'))")
    res = {"bar": vis, "look": look, "scrolled": after["scrollY"] - y0, "widgetTop": rt, "slotsShook": shook, "sizeShook": szshake, "gate": after["gate"], "adds": len(pg._blocked_adds) - adds_before,
           "nativeClicks": await pg.evaluate("() => window.__nativeClicks")}
    C.check("12", "sticky shows TC's white bar with a black 'Add To Cart' (%s)" % state,
            vis and "visible" in vis and look and look["bar"].startswith("rgb(255, 255, 255)") and look["btn"].startswith("rgb(11, 11, 11)") and look["text"] == "Add To Cart" and look["info"] == "none",
            "white bar, #0b0b0b Add To Cart, no product info", look)
    if expect_block:
        C.check("12", "sticky tap with an unfinished pack (%s): scrolls to the pack%s, no add" % (state, " + shakes the slots" if expect_shake else ""),
                res["adds"] == 0 and -10 <= rt <= 160 and (shook if expect_shake else True), "no add, widget in view" + (", slots shake" if expect_shake else ""), res)
        if not expect_shake:
            C.info("12", "sticky tap, %s: what points at the missing size?" % state, {"slotsShook": shook, "sizeShook": szshake, "gate": after["gate"]})
    else:
        C.info("12", "sticky tap, %s (theme's own sticky handler runs; TC scrolls to its header)" % state, res)


MIXED_FIX_CSS = ("body.hl-pdp-page #MainContent .shopdev .pdp-size-option-block.clx-pk-mixed .pdp-size-btn.active"
                 "{border-color:#ddd!important;box-shadow:none!important}")


async def verify_mixed_fix(pg, C, opt):
    """hl-pdp-parity.css paints .active with an ID selector + !important; test the out-ranking rule in this page only."""
    await S.mclick(pg, TIER[3], wait=700)
    await S.mclick(pg, opt(3, "M"), wait=800)
    await S.mclick(pg, W + '[data-pk-edit="a0"]', wait=1300)
    await edit_slot(pg, 0, "L")
    before = await S.snap(pg, C, "02x mixed before the proposed CSS")
    await pg.add_style_tag(content=MIXED_FIX_CSS)
    await pg.wait_for_timeout(200)
    after = await S.snap(pg, C, "02y mixed with the proposed CSS injected (audit page only)")
    C.check("2", "proposed fix (ID-weighted .clx-pk-mixed rule) makes the hidden-active size look idle",
            before["size"]["mixed"] and after["size"]["activeLook"] == after["size"]["idleLook"], "activeLook == idleLook",
            {"before": [before["size"]["activeLook"], before["size"]["idleLook"]], "after": [after["size"]["activeLook"], after["size"]["idleLook"]]})


async def oos_natural(pg, C, sid, opt):
    """UltraSculpt has no Buckskin in Full Length: the 6-Pack 'browns' pack (b4) is unbuyable at Full Length, any size."""
    await S.mclick(pg, opt(2, "7/8 Length"), wait=800)
    await S.mclick(pg, TIER[6], wait=700)
    await S.mclick(pg, W + "[data-pk-plus]", wait=400)
    await S.mclick(pg, W + '[data-pk-preset="b4"]', wait=600)
    pre = await snap_(pg, C, "06 6-Pack b4 at 7/8 (buyable)")
    C.check("6", "b4 at 7/8 Length: selectable, not struck", [t["id"] for t in pre["tiles"] if t["on"]] == ["b4"] and not [t for t in pre["tiles"] if t["id"] == "b4"][0]["off"], "b4 on, not off", [t for t in pre["tiles"] if t["id"] == "b4"])
    y0 = await pg.evaluate("() => Math.round(scrollY)")
    await S.center(pg, opt(2, "Full Length"))
    y1 = await pg.evaluate("() => Math.round(scrollY)")
    b = await S.box_of(pg, opt(2, "Full Length"))
    await pg.mouse.click(b["x"], b["y"])
    await pg.wait_for_timeout(1400)
    st = await snap_(pg, C, "06b main length -> Full Length (Buckskin has none)")
    b4 = [t for t in st["tiles"] if t["id"] == "b4"][0]
    C.check("6", "selected pack sold out -> auto-switch to the editor, '1 Item Is Out of Stock'",
            st["mode"] == "bundle" and any("Buckskin" in x and "(oos)" in x for x in st["slots"]) and st["atc"]["text"] == "1 Item Is Out of Stock" and st["atc"]["disabled"],
            "bundle; Buckskin slot struck; '1 Item Is Out of Stock' disabled", {"mode": st["mode"], "slots": st["slots"], "atc": st["atc"]})
    C.check("6", "struck tile (is-off)", b4["off"], True, b4)
    look = await pg.evaluate("""() => { const t = document.querySelector('.clx-pk [data-pk-preset="b4"]'); const tile = t.closest('.clx-pk__tile'); const e = tile.querySelector('[data-pk-edit]');
        const a = getComputedStyle(t, '::after'); return {mediaOp: getComputedStyle(tile.querySelector('.clx-pk__tile-media')).opacity, x: a.content + ' ' + a.width, editOp: getComputedStyle(e).opacity, editPE: getComputedStyle(e).pointerEvents, aria: t.getAttribute('aria-disabled')}; }""")
    C.check("6", "struck tile look: image .5, white X, Customize .5 + inert", look["mediaOp"] == "0.5" and look["editOp"] == "0.5" and look["editPE"] == "none" and look["aria"] == "true" and '""' in look["x"], "media .5, X, edit .5/none", look)
    C.check("6", "auto-switch scrolls the bundle to the centre (TC revealTCustomPack)", abs(st["bundle"]["cy"] - st["vh"] / 2) <= 40, "centred", {"bundleCy": st["bundle"]["cy"], "vh": st["vh"], "scrolledBy": st["scrollY"] - y1})
    # Customize on the struck tile is inert; the tile itself is not selectable
    await S.mclick(pg, W + '[data-pk-edit="b4"]', wait=700)
    ce = await snap_(pg, C, "06c click Customize on the struck tile")
    await S.mclick(pg, W + '[data-pk-preset="b4"]', wait=700)
    ct = await snap_(pg, C, "06d click the struck tile")
    C.check("6", "struck tile + its Customize do nothing", ce["slots"] == st["slots"] and ct["mode"] == "bundle" and not [t for t in ct["tiles"] if t["id"] == "b4"][0]["on"], "unchanged", [ce["slots"], ct["mode"]])
    await r2b.el_shot(pg, ".clx-pk__colors", "%s_%s_oos_tiles" % (SITE, VP))
    await r2b.el_shot(pg, ".clx-pk__bundle", "%s_%s_oos_bundle" % (SITE, VP))
    await S.mclick(pg, opt(2, "7/8 Length"), wait=900)
    bk = await snap_(pg, C, "06e back to 7/8 Length")
    C.check("6", "back to 7/8: slots buyable, 'Add To Cart', tile not struck", bk["atc"]["inner"] == "Add To Cart" and not any("(oos)" in x for x in bk["slots"]) and not [t for t in bk["tiles"] if t["id"] == "b4"][0]["off"],
            "Add To Cart", [bk["atc"]["inner"], bk["slots"]])


async def snap_(pg, C, label):
    return await S.snap(pg, C, label)


async def main():
    C = S.Checks(SITE, VP)
    out = {"site": SITE, "vp": VP}
    async with H.session() as s:
        pg = await r2b.open_cl(s, SITE, VP)
        try:
            await run(pg, C)
        except Exception:
            out["exception"] = traceback.format_exc()[-2500:]
            print(out["exception"])
            await r2b.page_shot(pg, "exception_%s_%s" % (SITE, VP))
        finally:
            try:
                out["anim"] = await pg.evaluate("() => window.__anim")
                out["net"] = await pg.evaluate("() => window.__net")
            except Exception:
                pass
            out["errors"] = pg._rec.summary()
            out["blockedAdds"] = pg._blocked_adds
            out["rows"], out["steps"] = C.rows, C.steps
            r2b.dump(out, "matrix_%s_%s" % (SITE, VP))
    fails = [r for r in C.rows if r["pass"] is False]
    print("\n%s/%s: %d checks, %d FAIL; errors: %s" % (SITE, VP, len([r for r in C.rows if r["pass"] is not None]), len(fails), json.dumps(out["errors"]["bySource"])))


asyncio.run(main())
