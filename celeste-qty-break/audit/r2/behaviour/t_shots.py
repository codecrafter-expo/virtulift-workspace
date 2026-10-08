"""Evidence shots on us/m (one load, /cart/add aborted): sticky tap with no size (theme gate) vs with a size (widget guard),
'Mixed Sizes' as shipped vs with the proposed CSS, and the viewport right after the sold-out auto-switch.
Then builds the composites into audit/r2/behaviour/.   usage: python t_shots.py"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = ".clx-pk "
OV = ".clx-pk-sheet "
TIER = {6: W + ".clx-pk__tiers > label:nth-child(1)", 3: W + ".clx-pk__tiers > label:nth-child(2)", 1: W + ".clx-pk__tiers > label:nth-child(3)"}
FIX = "body.hl-pdp-page #MainContent .shopdev .pdp-size-option-block.clx-pk-mixed .pdp-size-btn.active{border-color:#ddd!important;box-shadow:none!important}"
P = lambda n: os.path.join(r2b.SHOTS, n + ".png")


async def scroll_past(pg, sid):
    await S.center(pg, W + "[data-pk-atc]", wait=400)
    for _ in range(12):
        await pg.mouse.wheel(0, 260)
        await pg.wait_for_timeout(180)
        if await pg.evaluate("(sid) => { const s = document.getElementById('pp-sticky-atc-' + sid); return !!s && s.classList.contains('visible') && getComputedStyle(s).display !== 'none'; }", sid):
            break
    await pg.wait_for_timeout(300)


async def tap_sticky(pg, sid, name):
    await scroll_past(pg, sid)
    b = await S.box_of(pg, "#pp-sticky-atc-btn-" + sid)
    await pg.mouse.click(b["x"], b["y"])
    await pg.wait_for_timeout(650)
    await pg.screenshot(path=P(name))


async def edit_slot(pg, i, size):
    await S.mclick(pg, W + '[data-pk-slot="%d"]' % i, wait=300)
    await S.wait_popup(pg, "true")
    await S.mclick(pg, OV + '[data-pk-size="%s"]' % size, wait=250)
    await S.mclick(pg, OV + "[data-pk-confirm]", scroll=False, wait=300)
    await S.wait_popup(pg, "false")
    await pg.wait_for_timeout(300)


STATE = r"""(sid) => { const R = document.querySelector('.clx-pk'); const act = p => (document.querySelector('.pdp-option-selector[data-section-id="' + sid + '"][data-option-position="' + p + '"].active') || {getAttribute: () => null}).getAttribute('data-option-value');
  return {mode: R.getAttribute('data-mode'), tier: (R.querySelector('[data-pk-tier]:checked') || {}).value, size: act(3), len: act(2), label: document.getElementById('pdp-size-label-' + sid).textContent,
          all: R.querySelector('[data-pk-tiles]').classList.contains('is-all'), on: [...R.querySelectorAll('.clx-pk__tile-btn[aria-checked="true"][data-pk-preset]')].map(b => b.getAttribute('data-pk-preset')),
          slots: [...R.querySelectorAll('[data-pk-slot]')].map(b => b.hasAttribute('data-pk-slot-filled') ? [...b.querySelectorAll('.clx-pk__slot-text > pk-t')].map(x => x.textContent).join(':') : '+'),
          atc: R.querySelector('[data-pk-atc]').textContent}; }"""


async def shoot():
    log = []
    async with H.session() as s:
        pg = await r2b.open_cl(s, "us", "m")
        sid = await pg.evaluate("() => document.querySelector('.clx-pk').getAttribute('data-section-id')")
        opt = lambda pos, v: '.pdp-option-selector[data-section-id="%s"][data-option-position="%s"][data-option-value="%s"]' % (sid, pos, v)
        await pg.evaluate("(sid) => document.getElementById('pdp-size-label-' + sid).closest('.pdp-size-option-block').setAttribute('data-audit-sizeblk', '1')", sid)

        async def ensure(desc, act, pred, tries=3):
            for i in range(tries):
                await act()
                st = await pg.evaluate(STATE, sid)
                if pred(st):
                    log.append((desc, "ok", st["mode"], st["tier"], st["size"], st["label"], st["atc"]))
                    print("ok   ", desc, st["mode"], st["tier"], st["size"], repr(st["label"]), st["atc"], flush=True)
                    return st
                print("retry", desc, json.dumps(st)[:200], flush=True)
                await H.sweep(pg)
                await pg.wait_for_timeout(700)
            raise RuntimeError("step failed: " + desc)

        await ensure("tier 3", lambda: S.mclick(pg, TIER[3], wait=800), lambda st: st["tier"] == "3" and st["mode"] == "preset")
        await ensure("Customize a0 (no size)", lambda: S.mclick(pg, W + '[data-pk-edit="a0"]', wait=1300), lambda st: st["mode"] == "bundle" and all(x != "+" for x in st["slots"]))
        await tap_sticky(pg, sid, "sticky_tap_nosize_bundle_m")          # theme gate pre-empts the widget
        await pg.wait_for_timeout(2200)                                   # let the toast go
        await ensure("slot 1 -> L", lambda: edit_slot(pg, 0, "L"), lambda st: st["slots"][0].split(":")[1].startswith("L"))
        await ensure("slot 2 -> M", lambda: edit_slot(pg, 1, "M"), lambda st: st["slots"][1].split(":")[1].startswith("M"))
        st = await pg.evaluate(STATE, sid)
        assert st["label"] == "Mixed Sizes", st
        await S.center(pg, "[data-audit-sizeblk]", wait=600)
        await r2b.el_shot(pg, "[data-audit-sizeblk]", "mixed_now_m", pad=6)
        await pg.add_style_tag(content=FIX)
        await pg.wait_for_timeout(300)
        await r2b.el_shot(pg, "[data-audit-sizeblk]", "mixed_fix_m", pad=6)
        await pg.evaluate(S.WATCH_JS, ["[data-pk-slots]", "slots"])
        await tap_sticky(pg, sid, "sticky_tap_sized_bundle_m")           # size chosen now: the widget guard runs
        shook = await pg.evaluate("() => (window.__w_slots || []).some(x => x.includes('is-shaking'))")
        log.append(("sticky sized tap shook the slots", shook))
        print("sticky sized tap shook the slots:", shook)
        await ensure("7/8 Length", lambda: S.mclick(pg, opt(2, "7/8 Length"), wait=900), lambda st: st["len"] == "7/8 Length" and st["size"] == "L")
        await ensure("tier 6", lambda: S.mclick(pg, TIER[6], wait=900), lambda st: st["tier"] == "6")
        await ensure("'+'", lambda: S.mclick(pg, W + "[data-pk-plus]", wait=500), lambda st: st["all"])
        await ensure("tile b4", lambda: S.mclick(pg, W + '[data-pk-preset="b4"]', wait=900), lambda st: st["on"] == ["b4"] and st["mode"] == "preset")
        await S.center(pg, opt(2, "Full Length"), wait=500)
        b = await S.box_of(pg, opt(2, "Full Length"))
        await pg.mouse.click(b["x"], b["y"])
        await pg.wait_for_timeout(1400)
        await pg.screenshot(path=P("oos_autoswitch_viewport_m"))
        st = await pg.evaluate(STATE, sid)
        bt = await pg.evaluate("() => Math.round(document.querySelector('.clx-pk [data-pk-bundle]').getBoundingClientRect().top)")
        print("after Full Length:", st["mode"], st["atc"], "bundleTop", bt)
        await pg.context.close()
        return {"log": log, "afterAutoSwitch": {"mode": st["mode"], "atc": st["atc"], "bundleTop": bt, "vh": 844}}


def font(sz):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def sbs(panels, out, note, scale_to=None):
    """panels: [(title, PIL image, colour)] side by side, same scale; titles and the note wrap to fit."""
    F, f2 = font(24), font(20)
    ims = []
    for t, im, c in panels:
        if scale_to:
            r = scale_to / im.width
            im = im.resize((scale_to, int(im.height * r)))
        ims.append((t, im, c))
    w = sum(im.width for _, im, _ in ims) + 40 * (len(ims) + 1)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))

    def wrap(text, fnt, width):
        lines, cur = [], ""
        for word in text.split():
            t = (cur + " " + word).strip()
            if probe.textlength(t, font=fnt) <= width:
                cur = t
            else:
                lines.append(cur)
                cur = word
        return lines + [cur]
    tl = [wrap(t, F, im.width - 20) for t, im, _ in ims]
    head = 30 * max(len(x) for x in tl) + 20
    nl = wrap(note, f2, w - 80)
    h = max(im.height for _, im, _ in ims) + head + 60 + 28 * len(nl) + 20
    comp = Image.new("RGB", (w, h), (244, 244, 244))
    d = ImageDraw.Draw(comp)
    x = 40
    for (t, im, c), lines in zip(ims, tl):
        d.rectangle([x, 30, x + im.width, 30 + head], fill=c)
        for i, ln in enumerate(lines):
            d.text((x + 12, 40 + 30 * i), ln, fill="white", font=F)
        comp.paste(im, (x, 34 + head))
        x += im.width + 40
    y = 34 + head + max(im.height for _, im, _ in ims) + 24
    for i, ln in enumerate(nl):
        d.text((40, y + 28 * i), ln, fill=(30, 30, 30), font=f2)
    comp.save(out)
    return out


def build(meta):
    outs = []
    tc = Image.open(os.path.join(r2b.AUDIT, "behaviour", "sbs_mainsize_mixed_m.png")).crop((48, 116, 821, 298))
    now = Image.open(P("mixed_now_m"))
    fix = Image.open(P("mixed_fix_m"))
    outs.append(sbs([("TC: 'Mixed Sizes', none outlined", tc, (20, 20, 20)), ("Celeste v3: label right, L still outlined", now, (150, 30, 30)),
                     ("Celeste + proposed CSS", fix, (40, 70, 30))], os.path.join(HERE, "sbs_mixed_sizes_m.png"),
                    "Row 2: slots L, M, (unsized). hl-pdp-parity.css #MainContent .pdp-size-btn.active (ID + !important) beats the widget's .clx-pk-mixed rule.", scale_to=700))
    a, b = Image.open(P("sticky_tap_nosize_bundle_m")), Image.open(P("sticky_tap_sized_bundle_m"))
    outs.append(sbs([("No size: theme gate (toast, error, size block)", a, (150, 30, 30)), ("Size chosen (L): widget guard (pack + slot shake)", b, (40, 70, 30))],
                    os.path.join(HERE, "sbs_sticky_unfinished_m.png"),
                    "Row 12: unfinished pack, sticky tapped. With no size the theme's window-capture size gate runs first and stops the widget's guard.", scale_to=390))
    t = Image.open(P("us_m_oos_tiles")); bu = Image.open(P("us_m_oos_bundle")); vp = Image.open(P("oos_autoswitch_viewport_m"))
    outs.append(sbs([("Struck tile, Customize inert", t, (40, 70, 30)), ("Editor: Buckskin struck", bu, (40, 70, 30)), ("Screen right after the switch (editor below, off-screen)", vp, (150, 30, 30))],
                    os.path.join(HERE, "sbs_oos_autoswitch_m.png"),
                    "Row 6 (natural, UltraSculpt): the 6-Pack browns pack at Full Length (no Buckskin Full Length variant). Panels 1-2: matrix run at M; panel 3: shots run at L, bundle top 1213px on an 844px screen. TC revealTCustomPack scrolls the editor to the centre; Celeste stays put.", scale_to=390))
    # row 11: opacity timeline (rAF) on desktop
    for site in ("us", "sc"):
        f = os.path.join(r2b.AUDIT, "data", r2b.AREA, "anim_%s_d.json" % site)
        if not os.path.exists(f):
            continue
        d = json.load(open(f, encoding="utf-8"))
        outs.append(timeline(d, os.path.join(HERE, "anim_timeline_%s_d.png" % site), site))
    return outs


def timeline(d, out, site):
    W_, H_ = 1200, 420
    im = Image.new("RGB", (W_, H_), "white")
    dr = ImageDraw.Draw(im)
    F, f2 = font(20), font(16)
    series = {}
    for k in ("colors", "qty"):          # tiers drawn last, on top
        pts = []
        for e in d["op"].get(k, []):
            t, st = e.split(" ", 1)
            op, cls, view = st.split("|")
            pts.append((int(t), float(op), cls, view))
        series[k] = pts
    allt = [p[0] for v in series.values() for p in v]
    t0, t1 = min(allt) - 500, max(allt) + 1500
    X = lambda t: 70 + (t - t0) / (t1 - t0) * (W_ - 110)
    Y = lambda o: 330 - o * 240
    dr.line([(70, 330), (W_ - 40, 330)], fill="black")
    dr.line([(70, 90), (70, 330)], fill="black")
    dr.text((20, 80), "op 1", fill="black", font=f2)
    dr.text((20, 322), "op 0", fill="black", font=f2)
    cols = {"qty": (180, 30, 30), "colors": (30, 90, 160)}
    for k, pts in series.items():
        prev = None
        for t, op, cls, view in pts:
            if prev:
                dr.line([(X(prev[0]), Y(prev[1])), (X(t), Y(prev[1])), (X(t), Y(op))], fill=cols[k], width=3)
            prev = (t, op)
        if prev:
            dr.line([(X(prev[0]), Y(prev[1])), (W_ - 40, Y(prev[1]))], fill=cols[k], width=3)
    marks = []
    for p in d.get("paint", []):
        if p.startswith("first-contentful-paint"):
            marks.append(("FCP", int(p.split()[-1])))
    if d.get("dcl"):
        marks.append(("DOMContentLoaded", d["dcl"]))
    q = series.get("qty", [])
    boot = next((t for t, op, cls, v in q if "A" in cls), None)
    vis = next((t for t, op, cls, v in q if "V" in cls), None)
    if boot:
        marks.append(("boot: clx-pk-anim added", boot))
    if vis:
        marks.append(("is-visible", vis))
    for i, (lbl, t) in enumerate(marks):
        dr.line([(X(t), 90), (X(t), 340)], fill=(120, 120, 120), width=1)
        dr.text((X(t) + 4, 345 + (i % 3) * 20), "%s %.1fs" % (lbl, t / 1000), fill=(60, 60, 60), font=f2)
    dr.text((70, 20), "%s desktop 1440x900: rendered opacity per frame (rAF). red = tiers (.clx-pk__qty, on screen), blue = colours" % site.upper(), fill="black", font=F)
    dr.text((70, 48), "The tiers paint visible, fade OUT when the widget boots, stay hidden, then fade back in.", fill=(150, 30, 30), font=F)
    im.save(out)
    return out


if __name__ == "__main__":
    meta = asyncio.run(shoot()) if "--build-only" not in sys.argv else {}
    print(json.dumps(meta))
    for o in build(meta):
        print("composite", o)
