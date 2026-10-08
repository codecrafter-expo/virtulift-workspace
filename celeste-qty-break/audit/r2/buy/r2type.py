"""Typography re-check helpers: TC reference (type FINDINGS section 7), TC-string width probes rendered with Celeste's
own element styles, and a node inventory with the painted face (CDP) for fallback / 11.5px / inherited line-height."""
import json, os, sys
sys.path.insert(0, r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/type/scripts")
import tinv as T   # noqa: E402  (round-1 inventory JS + CDP platform fonts, reused read-only)

SPECS = json.load(open(r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/data/type/tc_specs.json", encoding="utf-8"))

# TC label (tc_specs.json) -> Celeste element that renders the same role
PROBE_MAP = {
    "colors label": ".clx-pk [data-pk-colors-word]", "colors value": ".clx-pk [data-pk-colors-value]",
    "popup colour value": ".clx-pk-sheet [data-pk-sheet-colour]", "swatch More": ".clx-pk [data-pk-swatches] .clx-pk__more",
    "popup swatch More": ".clx-pk-sheet .clx-pk__more", "qty label": ".clx-pk .clx-pk__qty .clx-pk__label > pk-t",
    "qty value": ".clx-pk [data-pk-qty-label]", "BEST DEAL badge": ".clx-pk .clx-pk__tierbadge",
    "tier name": ".clx-pk .clx-pk__tier-name", "tier sub": ".clx-pk .clx-pk__tier small", "price": ".clx-pk [data-pk-total]",
    "code price": ".clx-pk .clx-pk__dc-details .clx-pk__dc-price", "offer text": ".clx-pk .clx-pk__dc-offer",
    "Apply Code": ".clx-pk [data-pk-dc-btn-text]", "Arrives": ".clx-pk .clx-pk__ship-text > pk-t > pk-t:first-child",
    "ship date": ".clx-pk .clx-pk__ship-date", "main button": ".clx-pk [data-pk-atc]", "popup CTA": ".clx-pk-sheet [data-pk-confirm-text]",
    "colors +N More": ".clx-pk [data-pk-colors-toggle]", "Top Seller": ".clx-pk .clx-pk__badge",
    "Customize": ".clx-pk .clx-pk__tile-edit > pk-t:last-child", "tiles +": ".clx-pk .clx-pk__plus > pk-t",
    "per-unit price": ".clx-pk [data-pk-per-val]", "per-unit /noun": ".clx-pk .clx-pk__per-label", "compare-at": ".clx-pk [data-pk-was]",
    "popup Size:": ".clx-pk-sheet .clx-pk-sheet__opt:not([data-pk-len-row]) .clx-pk-sheet__opt-label > pk-t",
    "popup size value": ".clx-pk-sheet [data-pk-size-display]", "popup Size Guide": ".clx-pk-sheet [data-pk-guide]",
    "popup size chip": ".clx-pk-sheet .clx-pk-sheet__chip", "popup Color:": ".clx-pk-sheet .clx-pk-sheet__colorhead > pk-t",
    "Your Bundle": ".clx-pk .clx-pk__bundle-head > pk-t:first-child", "bundle |": ".clx-pk .clx-pk__bundle-div",
    "bundle cta": ".clx-pk .clx-pk__cta-m, .clx-pk .clx-pk__cta-d", "bundle count": ".clx-pk [data-pk-count]",
    "slot +": ".clx-pk .clx-pk__slot-plus", "slot label": ".clx-pk .clx-pk__slot-text > pk-t", "Ships Free": ".clx-pk .clx-pk__ship-free > pk-t",
    "sticky button": "#STICKYBTN",
}

PROBE_JS = r"""([specs, map, vp]) => {
  const out = [];
  for (const s of specs) {
    if (!s.vps.includes(vp)) continue;
    for (const label of s.labels) {
      const sel = map[label]; if (!sel) continue;
      const src = [...document.querySelectorAll(sel)].find(e => e.getClientRects().length > 0 && getComputedStyle(e).display !== 'none');
      if (!src) continue;
      const c = src.cloneNode(false); c.removeAttribute('id');
      for (const [p, v] of [['position', 'absolute'], ['visibility', 'hidden'], ['white-space', 'nowrap'], ['left', '0'], ['top', '0'],
                            ['width', 'auto'], ['max-width', 'none'], ['font-weight', String(s.fw)], ['transform', 'none'], ['animation', 'none']]) c.style.setProperty(p, v, 'important');
      c.textContent = s.text;
      src.parentNode.insertBefore(c, src.nextSibling);
      const rg = document.createRange(); rg.selectNodeContents(c); const w = rg.getBoundingClientRect().width;
      const cs = getComputedStyle(c); const ocs = getComputedStyle(src);
      out.push({id: s.id, label, text: s.text, tcW: s.tw, clW: Math.round(w * 100) / 100, pct: Math.round((w / s.tw - 1) * 1000) / 10,
                fs: cs.fontSize, ls: cs.letterSpacing, tt: cs.textTransform, fwForced: s.fw, tcFs: s.fs, tcLs: s.ls,
                ownFw: ocs.fontWeight, ownText: (src.innerText || '').trim().slice(0, 40)});
      c.remove();
    }
  }
  return out;
}"""


def specs_payload():
    out = []
    for s in SPECS:
        tw = sorted(set(s["tw_inv"]))   # several widths only where TC wraps the string on phones: the unwrapped one is the max
        out.append({"id": s["id"], "text": s["text"], "fs": s["fs"], "fw": s["fw"], "ls": s["ls"], "labels": s["labels"], "vps": s["vps"], "tw": tw[-1]})
    # TC's sticky bar button: same face/size/weight as the main button ("Add To Cart" 87.77)
    out.append({"id": "sticky-atc", "text": "Add To Cart", "fs": "16px", "fw": 700, "ls": "0px", "labels": ["sticky button"], "vps": ["m"], "tw": 87.77})
    return out


async def width_probe(pg, vp, sticky_btn_sel=None, done=None):
    """Probe every TC string whose Celeste element is laid out right now; skip (spec, label) pairs already in done."""
    mp = dict(PROBE_MAP)
    mp["sticky button"] = sticky_btn_sel or "#none"
    specs = [s for s in specs_payload()]
    v = "m" if vp.startswith("m") else "d"
    res = await pg.evaluate(PROBE_JS, [specs, mp, v])
    if done is not None:
        res = [r for r in res if (r["id"], r["label"]) not in done]
        for r in res:
            done.add((r["id"], r["label"]))
    return res


# section 7 of audit/type/FINDINGS.md: TC computed values per element (m, d where different)
# key: (celeste selector, {m: (fs, fw, lh, ls, tt, color, tdl), d: (...)})
def _r(fs, fw, lh, ls="normal", tt="none", color=None, tdl=None):
    return dict(fs=fs, fw=fw, lh=lh, ls=ls, tt=tt, color=color, tdl=tdl)


INK, MUTED, SUB, RED, GREEN, SLATE, GD, WHITE = ("rgb(12, 10, 9)", "rgb(89, 89, 89)", "rgb(98, 98, 98)", "rgb(151, 27, 27)",
                                                  "rgb(69, 133, 30)", "rgb(102, 112, 133)", "rgb(71, 71, 71)", "rgb(255, 255, 255)")
REF = [
    ("qty label", ".clx-pk .clx-pk__qty .clx-pk__label > pk-t", _r("14px", "400", "19.6px", "0.42px", color=MUTED), None),
    ("qty value", ".clx-pk [data-pk-qty-label]", _r("14px", "700", "19.6px", "0.42px", color=INK), None),
    ("tier name (unselected)", ".clx-pk .clx-pk__tier:not(:has(input:checked)) .clx-pk__tier-name", _r("15px", "400", "15px", color=INK), _r("16px", "400", "15px", color=INK)),
    ("tier name (selected)", ".clx-pk .clx-pk__tier:has(input:checked) .clx-pk__tier-name", _r("15px", "700", "15px", color=INK), _r("16px", "700", "15px", color=INK)),
    ("tier sub (unselected)", ".clx-pk .clx-pk__tier:not(.clx-pk__tier--best):not(:has(input:checked)) small", _r("12px", "400", "15px", color=SUB), _r("13px", "400", "15px", color=SUB)),
    ("tier sub (selected)", ".clx-pk .clx-pk__tier:not(.clx-pk__tier--best):has(input:checked) small", _r("12px", "700", "15px", color=SUB), _r("13px", "700", "15px", color=SUB)),
    ("tier sub 6-Pack", ".clx-pk .clx-pk__tier--best small", _r("12px", None, "15px", color=RED), _r("13px", None, "15px", color=RED)),
    ("BEST DEAL", ".clx-pk .clx-pk__tierbadge", _r("9px", "700", "9px", tt="uppercase", color=WHITE), None),
    ("colours label", ".clx-pk [data-pk-colors-word]", _r("14px", "400", "19.6px", "0.42px", color=MUTED), None),
    ("colours value", ".clx-pk [data-pk-colors-value]", _r("14px", "700", "19.6px", "0.42px", color=INK), None),
    ("+N More / Hide", ".clx-pk [data-pk-colors-toggle]", _r("14px", "700", "19.6px", "0.42px", color=INK, tdl="underline"), None),
    ("swatch More pill", ".clx-pk [data-pk-swatches] .clx-pk__more", _r("14px", "700", "14px", color=WHITE), None),
    ("Top Seller", ".clx-pk .clx-pk__badge", _r("12px", "700", "12px", color=WHITE), _r("15px", "700", "15px", color=WHITE)),
    ("Customize", ".clx-pk .clx-pk__tile-edit > pk-t:last-child", _r("12px", "700", "12px", color="rgb(0, 0, 0)"), _r("13px", "700", "13px", color="rgb(0, 0, 0)")),
    ("tiles +", ".clx-pk .clx-pk__plus > pk-t", _r("20px", "700", "20px", color=WHITE), None),
    ("Your Bundle", ".clx-pk .clx-pk__bundle-head > pk-t:first-child", _r("14px", "700", "14px", color=INK), None),
    ("bundle divider", ".clx-pk .clx-pk__bundle-div", _r("14px", "400", "14px", color=GD), None),
    ("bundle cta", ".clx-pk .clx-pk__bundle-cta", _r("14px", "400", "14px", color=GD), None),
    ("bundle count", ".clx-pk [data-pk-count]", _r("14px", "400", "14px", color=GD), None),
    ("empty slot +", ".clx-pk .clx-pk__slot-plus", _r("32px", "400", "32px", color="rgb(219, 219, 219)"), None),
    ("slot labels", ".clx-pk .clx-pk__slot-text > pk-t", _r("14px", "700", "14px", color="rgb(0, 0, 0)"), _r("12px", "700", "12px", color="rgb(0, 0, 0)")),
    ("popup Size: label", ".clx-pk-sheet .clx-pk-sheet__opt:not([data-pk-len-row]) .clx-pk-sheet__opt-label > pk-t", _r("14px", "400", "19.6px", "0.42px"), None),
    ("popup size value", ".clx-pk-sheet [data-pk-size-display]", _r("14px", "700", "19.6px", "0.42px"), None),
    ("popup Size Guide", ".clx-pk-sheet [data-pk-guide]", _r("14px", "400", "14px", tdl="underline"), None),
    ("popup chip", ".clx-pk-sheet .clx-pk-sheet__chip[aria-checked=false]", _r("14px", "400", "21px"), None),
    ("popup chip selected", ".clx-pk-sheet .clx-pk-sheet__chip[aria-checked=true]", _r("14px", "700", "21px", color=WHITE), None),
    ("popup CTA", ".clx-pk-sheet [data-pk-confirm]", _r("16px", "700", "24px", tt="capitalize", color=WHITE), None),
    ("per-unit price", ".clx-pk [data-pk-per-val]", _r("23px", "700", "32.2px", color=GREEN), None),
    ("/noun", ".clx-pk .clx-pk__per-label", _r("17px", "400", "23.8px", color=SLATE), None),
    ("compare-at", ".clx-pk [data-pk-was]", _r("17px", "400", "23.8px", color=SLATE, tdl="line-through"), None),
    ("price (total)", ".clx-pk [data-pk-total]", _r("17px", "400", "23.8px", color=INK), None),
    ("code price", ".clx-pk .clx-pk__dc-details .clx-pk__dc-price", _r("20px", "700", "20px", "0.16px", color=RED), None),
    ("offer", ".clx-pk .clx-pk__dc-offer", _r("14px", "700", "16.8px", "0.16px", color=INK), _r("15px", "700", "18px", "0.16px", color=INK)),
    ("Apply Code", ".clx-pk [data-pk-dc-btn-text]", _r("14px", "700", "16.8px", tt="capitalize", color=WHITE), _r("15px", "700", "18px", tt="capitalize", color=WHITE)),
    ("Arrives", ".clx-pk .clx-pk__ship-text > pk-t > pk-t:first-child", _r("14px", "400", "21px", color=INK), None),
    ("delivery date", ".clx-pk .clx-pk__ship-date", _r("14px", "700", "21px", color=INK), None),
    ("Ships Free", ".clx-pk .clx-pk__ship-free", _r("14px", "700", "21px", color=GREEN), None),
    ("main button", ".clx-pk [data-pk-atc]", _r("16px", "700", "24px", tt="capitalize", color=WHITE), None),
    ("qty select", ".clx-pk [data-pk-qtyselect]", _r("16px", "400", "24px", color=INK), None),
]

REF_JS = r"""(refs) => refs.map(([name, sel]) => { const el = [...document.querySelectorAll(sel)].find(e => e.getClientRects().length > 0 && getComputedStyle(e).display !== 'none');
  if (!el) return [name, null]; const cs = getComputedStyle(el);
  return [name, {fs: cs.fontSize, fw: cs.fontWeight, lh: cs.lineHeight, ls: cs.letterSpacing, tt: cs.textTransform, color: cs.color,
                 tdl: cs.textDecorationLine, uo: cs.textUnderlineOffset, ff: cs.fontFamily.slice(0, 40), text: (el.innerText || '').trim().slice(0, 40)}]; })"""


async def ref_check(pg, vp, seen):
    """Celeste computed values for every REF element laid out now; first sighting per element wins (per viewport)."""
    refs = [(n, sel) for (n, sel, m, d) in REF if n not in seen]
    got = await pg.evaluate(REF_JS, refs)
    v = "m" if vp.startswith("m") else "d"
    for name, cl in got:
        if cl is None:
            continue
        m, d = next((m, d) for (n, s, m, d) in REF if n == name)
        tc = (d or m) if v == "d" else m
        diffs = {}
        for k in ("fs", "fw", "lh", "ls", "tt", "color", "tdl"):
            want = tc.get(k)
            if want is None:
                continue
            have = cl.get(k)
            if k == "ls" and want in ("normal", "0px") and have in ("normal", "0px"):
                continue
            if k == "tdl" and want and want in (have or ""):
                continue
            if str(have) != str(want):
                diffs[k] = [want, have]
        seen[name] = {"celeste": cl, "tc": tc, "diffs": diffs}
    return seen


# ---- node inventory: painted face per text node, 11.5px trap, inherited theme line-height (1.65)
async def inventory(pg, c, roots, state, start_id):
    inv = await T.inventory(pg, c, roots, state, start_id)
    flags = []
    for o in inv:
        fams = [f["familyName"] for f in (o.get("platformFonts") or [])]
        fs = float(str(o.get("fontSize", "0")).replace("px", "") or 0)
        lh = o.get("lineHeight", "")
        other = [f for f in fams if f != "Figtree"]
        if other:
            flags.append({"kind": "face", "state": state, "text": o["text"][:40], "path": o["path"][-80:], "fonts": o.get("platformFonts")})
        if o.get("fontSize") == "11.5px":
            flags.append({"kind": "11.5px", "state": state, "text": o["text"][:40], "path": o["path"][-80:]})
        if lh.endswith("px") and fs and abs(float(lh[:-2]) - round(fs * 1.65, 2)) < 0.06 and not o.get("pseudo"):
            flags.append({"kind": "lh1.65", "state": state, "text": o["text"][:40], "path": o["path"][-80:], "fs": o.get("fontSize"), "lh": lh})
        if "Clx Pk Sans" not in (o.get("fontFamily") or "") and not o.get("pseudo"):
            flags.append({"kind": "family", "state": state, "text": o["text"][:40], "path": o["path"][-80:], "ff": o.get("fontFamily")})
    return inv, flags


FONTCHECK_JS = r"""async () => { await document.fonts.ready; const faces = [];
  document.fonts.forEach(f => { if (f.family.replace(/["']/g, '') === 'Clx Pk Sans') faces.push({w: f.weight, status: f.status, ur: f.unicodeRange.slice(0, 20),
     ascent: f.ascentOverride, descent: f.descentOverride, gap: f.lineGapOverride, display: f.display}); });
  // the overrides really apply: content-area height of a 100px run = (ascent + descent) x 100
  const mk = (w) => { const s = document.createElement('pk-t'); s.style.cssText = 'position:absolute;left:-9999px;top:0;font:' + w + ' 100px/normal "Clx Pk Sans";white-space:nowrap';
     s.textContent = 'Hxg'; document.body.appendChild(s); const r = document.createRange(); r.selectNodeContents(s); const h = r.getBoundingClientRect().height; s.remove(); return Math.round(h * 100) / 100; };
  const preload = [...document.querySelectorAll('link[rel=preload][as=font]')].map(l => ({href: l.href, co: l.crossOrigin, type: l.type}));
  const used = performance.getEntriesByType('resource').filter(e => /figtree/i.test(e.name)).map(e => ({name: e.name.split('/').pop(), init: e.initiatorType, size: e.transferSize, dur: Math.round(e.duration)}));
  return {faces, h400: mk(400), h700: mk(700), expect400: 117.92, expect700: 128.86,
          check: {r: document.fonts.check('400 16px "Clx Pk Sans"'), b: document.fonts.check('700 16px "Clx Pk Sans"')}, preload, used,
          rootToken: getComputedStyle(document.documentElement).getPropertyValue('--clx-pk-font').trim()}; }"""
