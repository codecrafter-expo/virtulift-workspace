"""QA for snippets/clx-pack-avail.liquid - the availability guards and the size-jump carry-over.

    python audit/gallery/qa_avail.py            # dev theme 146164154419 (both pack pages)
    python audit/gallery/qa_avail.py --live     # the published theme, read-only

What it proves, and why each check exists:

  A  STATIC. The snippet carries no product handle, product id, colour, size or length literal outside
     its leading comment block, so both pack pages really do run the same code (the brief's "no
     per-handle branching"), and the file is pure ASCII.

  B  THE GRID IS WHOLE. Liquid caps product.variants at 250 and the straight pack product has 270, so
     its ProductJson is truncated and the section has to merge custom.pdp_variant_matrix. The merged
     grid is compared variant for variant against the Admin API. If it were short, the snippet would
     mark buyable combinations unbuyable - so the gate must read "on" only when the grid is complete.

  C  THE WHOLE VARIANT GRID, EXHAUSTIVELY. For every combination of (value or nothing) on the other
     two axes - 540 states on the straight page, 195 on plus - the page's verdict for EVERY option
     value is compared against an expectation computed independently in Python from the Admin API.
     That is the brief's "nothing is disabled that IS buyable", walked over the whole grid rather than
     spot-checked: 19,440 and 7,020 assertions respectively, in one evaluate per page.

  D  THE NAMED DEAD ENDS, through the real DOM with real mouse clicks: at 4X the Full Length chip is
     struck, aria-disabled and cannot be activated; Grass Grey Green + Full Length is blocked from
     both directions; and on the straight page Fusion Coral (no 7/8 Length) and Tibetan Red /
     Majolica Blue / Buckskin (no Full Length) are struck when the other axis makes them impossible.

  E  THE SIZE JUMP. After picking a colour and a length, every cross-size tile's href is resolved
     against the TARGET product's grid pulled from the Admin API - not the page's own fetched copy -
     and must land on that colour and that length. Where the target does not stock them, the stated
     affordance must be on screen: a line of text naming both colours, aria-live, with the
     substituted tiles aria-describedby it.

  F  THE OOS BRANCH. Every variant on both pack copies is available today, so "exists but sold out"
     cannot occur from live data. It is exercised through the snippet's QA hook instead, and must
     produce data-clx-av="oos" (kept and struck) rather than "none".

  G  NO REGRESSION. The widget drives these same buttons programmatically; a synthetic click must NOT
     be swallowed, a real one must be. Plus zero page errors and no horizontal overflow at 390.
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request - global instruction)
import asyncio, itertools, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import harness as H  # noqa: E402

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

LIVE = "--live" in sys.argv
DATA = os.path.join(os.path.dirname(HERE), "data", "gallery")
SNIPPET = os.path.join(os.path.dirname(os.path.dirname(HERE)), "theme", "snippets", "clx-pack-avail.liquid")

# site key -> the product behind it. Both pack pages, dev or live.
PAGES = [
    {"key": "pkp_live" if LIVE else "pkp", "name": "plus", "pid": 8003770712115},
    {"key": "pk_live" if LIVE else "pk", "name": "straight", "pid": 7999863226419},
]

VARIANTS_Q = """query($id:ID!,$cur:String){ product(id:$id){ handle title totalVariants
  options{ name position values }
  variants(first:250, after:$cur){ pageInfo{ hasNextPage endCursor }
    nodes{ id title availableForSale selectedOptions{ name value } } } } }"""

HANDLE_Q = """query($h:String!){ productByHandle(handle:$h){ id handle title
  options{ name position values } } }"""


# --------------------------------------------------------------------------- the independent oracle
def pull(pid=None, handle=None):
    """The whole variant grid from the Admin API, paged past the 250 cap. This is the oracle every
    page verdict is compared against - never the page's own copy of the data."""
    if pid is None:
        p = gql(HANDLE_Q, {"h": handle})["productByHandle"]
        if not p:
            return None
        pid = int(p["id"].rsplit("/", 1)[1])
    cur, nodes, d = None, [], None
    while True:
        d = gql(VARIANTS_Q, {"id": "gid://shopify/Product/%d" % pid, "cur": cur})["product"]
        nodes += d["variants"]["nodes"]
        if not d["variants"]["pageInfo"]["hasNextPage"]:
            break
        cur = d["variants"]["pageInfo"]["endCursor"]
    names = [o["name"] for o in sorted(d["options"], key=lambda o: o["position"])]
    values = {o["name"]: o["values"] for o in d["options"]}
    grid = {}
    ids = {}
    for v in nodes:
        k = tuple(so["value"] for so in sorted(v["selectedOptions"], key=lambda s: names.index(s["name"])))
        grid[k] = bool(v["availableForSale"])
        ids[int(v["id"].rsplit("/", 1)[1])] = k
    def ax(rx, dflt):
        for i, n in enumerate(names):
            if re.search(rx, n, re.I):
                return i
        return dflt
    return {"pid": pid, "handle": d["handle"], "title": d["title"], "names": names, "values": values,
            "grid": grid, "ids": ids, "total": d["totalVariants"], "pulled": len(nodes),
            "ca": ax(r"colou?r", 0), "la": ax(r"length", -1), "za": ax(r"size", len(names) - 1)}


def expect(ora, axis, value, sel):
    """'ok' / 'oos' / 'none' for one option value under a partial selection - computed from the Admin
    grid alone, so a bug in the snippet cannot hide behind a matching bug here."""
    found = False
    for k, avail in ora["grid"].items():
        if k[axis] != value:
            continue
        if any(sel[a] is not None and k[a] != sel[a] for a in range(len(k)) if a != axis):
            continue
        if avail:
            return "ok"
        found = True
    return "oos" if found else "none"


# --------------------------------------------------------------------------- in-page helpers
HOOK_JS = """() => {
  const sec = document.querySelector('[class*="pp-section-"]');
  if (!sec) return {err: 'no section'};
  const sid = sec.className.match(/pp-section-([\\w-]+)/)[1];
  const api = window.clxAvail && window.clxAvail[sid];
  return {sid: sid, present: !!api, av: sec.getAttribute('data-clx-av'),
          why: sec.getAttribute('data-clx-av-why'),
          source: api ? api.source() : null, axes: api ? api.axes() : null,
          gate: api ? api.gate() : null, handle: api ? api.handle : null};
}"""

# one evaluate for every state we want a verdict for
WALK_JS = """(states) => {
  const sec = document.querySelector('[class*="pp-section-"]');
  const sid = sec.className.match(/pp-section-([\\w-]+)/)[1];
  const api = window.clxAvail[sid];
  return states.map(s => api.verdict(s));
}"""

SNAP_JS = """() => {
  const sec = document.querySelector('[class*="pp-section-"]');
  const sid = sec.className.match(/pp-section-([\\w-]+)/)[1];
  const api = window.clxAvail[sid];
  const cs = (sel) => { const e = sec.querySelector(sel); if (!e) return null; const c = getComputedStyle(e);
    return {op: c.opacity, td: c.textDecorationLine, cur: c.cursor}; };
  return {sel: api.selection(), chips: api.chips(), tiles: api.tiles(), note: api.note(),
          targets: Object.keys(api.targets ? api.targets() : {}),
          offStyle: cs('.pdp-option-button-grid .pdp-size-btn.clx-av-off'),
          swatchOff: cs('.pdp-color-swatch.clx-av-off .pdp-swatch-inner')};
}"""

EXPAND_JS = """() => {
  /* The widget collapses the theme's swatch grid to 9 behind a "More" control, so a colour further
     down the list cannot be clicked with a real mouse. Open it, and keep it open against the
     widget's re-renders with a QA-only stylesheet. Nothing is added to the page - those buttons are
     already in the DOM; this only makes them visible so a shopper's click can be simulated. */
  let n = 0;
  for (const b of document.querySelectorAll('.pdp-color-swatch-grid, .pdp-color-heading-row, .pdp-option-block, .clx-pk')) {
    for (const el of b.querySelectorAll('button, a')) {
      if (/^\\s*(\\+\\s*)?\\d*\\s*more\\s*$/i.test((el.textContent || '').trim()) && el.offsetParent) {
        try { el.click(); n++; } catch (e) {}
      }
    }
  }
  for (const g of document.querySelectorAll('.clx-sw-collapsed')) { g.classList.remove('clx-sw-collapsed'); n++; }
  if (!document.getElementById('qa-avail-expand')) {
    const st = document.createElement('style');
    st.id = 'qa-avail-expand';
    st.textContent = '.pdp-color-swatch-grid{max-height:none!important;overflow:visible!important}'
      + '.pdp-color-swatch-grid .pdp-color-swatch{display:inline-flex!important;visibility:visible!important}';
    document.head.appendChild(st);
  }
  return n;
}"""


async def set_value(pg, pos, value, trusted=True):
    """Click one option chip. trusted=True drives a real mouse (what a shopper does, and what the
    block must stop); trusted=False dispatches el.click() (what clx-pack.liquid itself does, and what
    the block must leave alone)."""
    q = '[data-option-position="%d"][data-option-value="%s"]' % (pos, value.replace('"', '\\"'))
    if trusted:
        await pg.evaluate(EXPAND_JS)
        loc = pg.locator('.pdp-option-selector' + q).first
        await loc.scroll_into_view_if_needed(timeout=10000)
        await loc.click(timeout=10000, force=True)
    else:
        await pg.evaluate("(q) => { const e = document.querySelector('.pdp-option-selector' + q); if (e) e.click(); }", q)
    await pg.wait_for_timeout(900)


async def warm_targets(pg):
    """Load the cross-size targets' grids the way a hover would, then let the snippet repaint."""
    n = await pg.evaluate("""async () => {
      const sec = document.querySelector('[class*="pp-section-"]');
      const sid = sec.className.match(/pp-section-([\\w-]+)/)[1];
      const api = window.clxAvail[sid];
      const row = sec.querySelector('.bsc-family');
      if (!row) return 0;
      const hs = [...new Set([...row.querySelectorAll('[data-bsc-family-link]')]
        .map(a => ((a.getAttribute('data-clx-av-href') || a.getAttribute('href') || '')
          .match(/\\/products\\/([^/?#]+)/) || [])[1]).filter(Boolean))];
      await Promise.all(hs.map(h => api.load(h)));
      api.refresh();
      return hs.length;
    }""")
    await pg.wait_for_timeout(500)
    return n


# --------------------------------------------------------------------------- the run
async def main():
    report, fails, n = {}, [], [0]

    def jsonable(o):
        if isinstance(o, dict):
            return {(" / ".join(str(x) for x in k) if isinstance(k, tuple) else str(k)): jsonable(v)
                    for k, v in o.items()}
        if isinstance(o, (list, tuple, set)):
            return [jsonable(x) for x in o]
        return o

    def ok(name, cond, info=None):
        n[0] += 1
        report[name] = {"pass": bool(cond), "info": jsonable(info)}
        if not cond:
            fails.append(name)
        print(("  PASS " if cond else "  FAIL ") + name
              + ("" if cond else "\n        " + json.dumps(jsonable(info), ensure_ascii=False, default=str)[:900]))

    def na(name, why):
        """A case this product cannot produce. Recorded, never counted as a pass or a failure."""
        report["_na_" + name] = why
        print("  n/a  " + name + "  (" + why + ")")

    # ---------------------------------------------------------------- A. static
    print("A. static (the file itself)")
    src = open(SNIPPET, encoding="utf-8").read()
    ok("the snippet is pure ASCII", all(ord(c) < 128 for c in src),
       [c for c in set(src) if ord(c) >= 128][:10])
    # the executable part: past the Liquid comment block, with CSS/JS comments stripped, so the
    # documentation may name a colour while the code may not
    body = src.split("{%- endcomment -%}", 1)[1] if "{%- endcomment -%}" in src else src
    code = re.sub(r"/\*.*?\*/", " ", body, flags=re.S)
    banned = ["ultrasculpt", "hl-high-waisted", "hl-everyday", "7999863226419", "8003770712115",
              "Tibetan", "Grass Grey", "Fusion Coral", "Majolica", "Buckskin", "Woodsmoke",
              "'4X'", '"4X"', "'XS'", '"XS"', "'1X'", '"1X"', "'Full Length'", '"Full Length"',
              "'7/8", '"7/8', "'Black'", '"Black"']
    hits = [b for b in banned if b in code]
    ok("no handle / id / colour / size / length literal in the code (one snippet, both pages)",
       not hits, hits)
    named = [m for m in re.findall(r"/products/[a-z0-9][a-z0-9-]*", code)]
    ok("the code names no product path - the target handle comes out of the tile's own href",
       not named, named)
    ok("the 250-variant cap is one named constant, not sprinkled",
       code.count("CAP = 250") == 1 and len(re.findall(r"\b250\b", code)) == 1,
       {"occurrences": len(re.findall(r"\b250\b", code))})
    ok("the guard reads the axes by name, not by option position",
       "/colou?r/i" in code and "/length/i" in code and "/size/i" in code, None)
    ok("only a shopper's own click is ever swallowed (isTrusted)", "e.isTrusted" in code, None)

    async with H.session() as s:
        for page in PAGES:
            key, name, pid = page["key"], page["name"], page["pid"]
            print("\n==================== %s page (%s)" % (name, key))
            ora = pull(pid=pid)
            print("   Admin: %s  %d variants of %d combinations" % (
                ora["handle"], len(ora["grid"]),
                len(list(itertools.product(*[ora["values"][x] for x in ora["names"]])))))
            try:
                pg = await s.open(key, "d", wait_ms=7000)
            except Exception as e:
                ok("%s: the page loads" % name, False, str(e)[:300])
                continue
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            cons = []
            pg.on("console", lambda m: cons.append(m.type + ": " + m.text) if m.type == "error" else None)

            hook = await pg.evaluate(HOOK_JS)
            if not hook.get("present"):
                ok("%s: clx-pack-avail is on this theme" % name, False, hook)
                print("   -> snippet not deployed here; skipping its checks on this page")
                continue
            ok("%s: clx-pack-avail is on this theme and the section is marked" % name,
               hook["av"] == "on" and hook["gate"] == "ok", hook)

            # ------------------------------------------------- B. the grid is whole
            print(" B. the grid the snippet reasons from")
            src_info = hook["source"]
            ok("%s: the merged grid matches the Admin API variant for variant" % name,
               src_info["merged"] == len(ora["grid"]), {"page": src_info, "admin": len(ora["grid"])})
            if src_info["json"] >= 250:
                ok("%s: ProductJson was truncated and the variant matrix was accepted" % name,
                   src_info["matrixAccepted"] is True, src_info)
            pgrid = await pg.evaluate("""() => { const sec = document.querySelector('[class*="pp-section-"]');
              const sid = sec.className.match(/pp-section-([\\w-]+)/)[1];
              return window.clxAvail[sid].grid(); }""")
            pset = {tuple(g["o"]): g["a"] for g in pgrid}
            ok("%s: not one combination differs from the Admin grid" % name,
               pset == ora["grid"], {"only_on_page": [list(k) for k in set(pset) - set(ora["grid"])][:6],
                                     "only_in_admin": [list(k) for k in set(ora["grid"]) - set(pset)][:6],
                                     "avail_differs": [list(k) for k in set(pset) & set(ora["grid"])
                                                       if pset[k] != ora["grid"][k]][:6]})
            ax = hook["axes"]
            ok("%s: the axes were found by name, not by position" % name,
               ax["CA"] == ora["ca"] and ax["LA"] == ora["la"] and ax["ZA"] == ora["za"],
               {"page": ax, "admin": {"ca": ora["ca"], "la": ora["la"], "za": ora["za"]}})

            # The clean state of the theme's colour grid, BEFORE the QA expander touches it. The test
            # is whether a shopper can see those buttons - so count laid-out swatches and read the
            # ancestor block's display, not the swatch's own (which is "flex" under a hidden parent).
            clean_sw = await pg.evaluate("""() => {
              const sec = document.querySelector('[class*="pp-section-"]');
              const g = sec.querySelector('.pdp-color-swatch-grid');
              const blk = g ? g.closest('.pdp-option-block') : null;
              const sws = [...sec.querySelectorAll('.pdp-color-swatch')];
              return {block: blk ? getComputedStyle(blk).display : null, total: sws.length,
                      laidOut: sws.filter(e => e.offsetParent !== null
                                               && e.getBoundingClientRect().height > 0).length,
                      gridH: g ? Math.round(g.getBoundingClientRect().height) : null}; }""")
            await pg.evaluate(EXPAND_JS)
            await pg.wait_for_timeout(400)

            # ------------------------------------------------- C. the whole grid, exhaustively
            print(" C. every value under every partial selection")
            cols = ora["values"][ora["names"][ora["ca"]]]
            lens = ora["values"][ora["names"][ora["la"]]] if ora["la"] >= 0 else []
            sizes = ora["values"][ora["names"][ora["za"]]]
            states = []
            for c in [None] + list(cols):
                for l in [None] + list(lens):
                    for z in [None] + list(sizes):
                        st = [None] * len(ora["names"])
                        st[ora["ca"]] = c
                        if ora["la"] >= 0:
                            st[ora["la"]] = l
                        st[ora["za"]] = z
                        states.append(st)
            got = await pg.evaluate(WALK_JS, states)
            axis_of = {"colour": ora["ca"], "length": ora["la"], "size": ora["za"]}
            wrong_off, wrong_on, mism, total = [], [], [], 0
            for st, v in zip(states, got):
                for kind, axis in axis_of.items():
                    if axis < 0:
                        continue
                    for value, verdict in (v.get(kind) or {}).items():
                        total += 1
                        want = expect(ora, axis, value, st)
                        if verdict == want:
                            continue
                        mism.append({"state": st, "axis": kind, "value": value, "page": verdict, "admin": want})
                        if verdict != "ok" and want == "ok":
                            wrong_off.append(mism[-1])
                        if verdict == "ok" and want != "ok":
                            wrong_on.append(mism[-1])
            print("    %d states x every value = %d assertions" % (len(states), total))
            ok("%s: nothing is called unbuyable that IS buyable (%d assertions over the whole grid)"
               % (name, total), not wrong_off, wrong_off[:5])
            ok("%s: nothing unbuyable is left looking buyable" % name, not wrong_on, wrong_on[:5])
            ok("%s: the page's verdict equals the Admin API's in every state" % name, not mism, mism[:5])
            report["_walk_" + name] = {"states": len(states), "assertions": total, "mismatches": len(mism)}

            # ------------------------------------------------- D. the named dead ends, through the DOM
            print(" D. the named dead ends, clicked")
            lpos, zpos, cpos = ora["la"] + 1, ora["za"] + 1, ora["ca"] + 1
            gaps = [k for k in itertools.product(*[ora["values"][x] for x in ora["names"]])
                    if k not in ora["grid"]]

            # a size that no length-value pair can satisfy, and the length that cannot join it
            dead = {}
            for g in gaps:
                dead.setdefault((g[ora["za"]], g[ora["la"]]), 0)
                dead[(g[ora["za"]], g[ora["la"]])] += 1
            # the size whose gap covers EVERY colour at some length (plus: 4X + Full Length)
            total_dead = [(z, l) for (z, l), c in dead.items() if c == len(cols)]
            if total_dead:
                z, l = total_dead[0]
                await set_value(pg, zpos, z)
                snap = await pg.evaluate(SNAP_JS)
                chip = [c for c in snap["chips"]["length"] if c["v"] == l]
                ok("%s: at %s the %s chip is struck, aria-disabled and blocked" % (name, z, l),
                   chip and chip[0]["off"] and chip[0]["av"] == "none" and chip[0]["aria"] == "true"
                   and chip[0]["block"], {"chip": chip, "sel": snap["sel"]})
                ok("%s: the struck chip really is half opacity + line-through (TC's treatment)" % name,
                   snap["offStyle"] and snap["offStyle"]["td"] == "line-through"
                   and abs(float(snap["offStyle"]["op"]) - 0.5) < 0.01
                   and snap["offStyle"]["cur"] == "not-allowed", snap["offStyle"])
                before = snap["sel"]
                await set_value(pg, lpos, l)                      # a real shopper click
                after = await pg.evaluate(SNAP_JS)
                ok("%s: a real click on it CANNOT activate it (%s stays)" % (name, before[ora["la"]]),
                   after["sel"][ora["la"]] == before[ora["la"]], {"before": before, "after": after["sel"]})
                # the widget's own synthetic clicks must still pass straight through
                await set_value(pg, lpos, l, trusted=False)
                synth = await pg.evaluate(SNAP_JS)
                ok("%s: a SYNTHETIC click is not swallowed (clx-pack.liquid drives these buttons)" % name,
                   synth["sel"][ora["la"]] == l, {"sel": synth["sel"], "wanted": l})
                await set_value(pg, lpos, before[ora["la"]], trusted=False)
            else:
                na("%s: a size that is impossible at one length in EVERY colour" % name,
                   "this product has no such gap - its 20 gaps are whole colours missing a length, "
                   "which the colour checks below cover")

            # a colour that does not exist at one whole length (plus: Grass Grey Green + Full Length)
            colour_dead = None
            for c in cols:
                for l in lens:
                    miss = [z for z in sizes
                            if tuple([c if a == ora["ca"] else (l if a == ora["la"] else z)
                                      for a in range(len(ora["names"]))]) not in ora["grid"]]
                    if len(miss) == len(sizes):
                        colour_dead = (c, l)
                        break
                if colour_dead:
                    break
            if colour_dead:
                c, l = colour_dead
                other = [x for x in lens if x != l][0]
                # direction 1: colour first, then the impossible length
                await set_value(pg, lpos, other, trusted=False)
                await set_value(pg, cpos, c, trusted=False)
                snap = await pg.evaluate(SNAP_JS)
                lchip = [x for x in snap["chips"]["length"] if x["v"] == l]
                ok("%s: with %s chosen, %s is struck and blocked" % (name, c, l),
                   lchip and lchip[0]["off"] and lchip[0]["block"], {"chip": lchip, "sel": snap["sel"]})
                await set_value(pg, lpos, l)
                after = await pg.evaluate(SNAP_JS)
                ok("%s: %s + %s cannot be reached (colour first)" % (name, c, l),
                   after["sel"][ora["la"]] != l, after["sel"])
                # direction 2: length first, then the impossible colour
                await set_value(pg, cpos, cols[0], trusted=False)
                await set_value(pg, lpos, l, trusted=False)
                snap = await pg.evaluate(SNAP_JS)
                cchip = [x for x in snap["chips"]["colour"] if x["v"] == c]
                ok("%s: with %s chosen, the %s swatch is struck and blocked" % (name, l, c),
                   cchip and cchip[0]["off"] and cchip[0]["block"], {"chip": cchip, "sel": snap["sel"]})
                ok("%s: a struck swatch is half opacity (it has no text to strike)" % name,
                   snap["swatchOff"] and abs(float(snap["swatchOff"]["op"]) - 0.5) < 0.01, snap["swatchOff"])
                ok("%s: the theme's colour block is hidden by the widget, so this axis is guarded on "
                   "the hidden source-of-truth buttons" % name,
                   clean_sw["block"] == "none" and clean_sw["laidOut"] == 0 and clean_sw["total"] > 0,
                   clean_sw)
                # The theme's colour grid is display:none here - the widget hides it and keeps it as
                # the source of truth. So the shopper's colour control is the WIDGET's own swatch
                # row, which computes the same rule itself. Assert the two agree: a disagreement
                # means one of them is wrong about what can be bought.
                agree = await pg.evaluate("""() => {
                  const sec = document.querySelector('[class*="pp-section-"]');
                  const sid = sec.className.match(/pp-section-([\\w-]+)/)[1];
                  const api = window.clxAvail[sid];
                  const single = sec.querySelector('[data-pk-tier][value="1"]');
                  if (single) single.click();
                  return new Promise(res => setTimeout(() => {
                    const row = sec.querySelector('[data-pk-swatches]');
                    const sws = row ? [...row.querySelectorAll('[data-pk-sw]')] : [];
                    const v = api.verdict(api.selection()).colour;
                    res({hiddenThemeGrid: getComputedStyle(sec.querySelector('.pdp-color-swatch')).display,
                         rowHidden: row ? !!row.hidden : null,
                         widgetOff: sws.filter(s => s.classList.contains('is-off')).map(s => s.getAttribute('data-pk-sw')),
                         guardOff: Object.keys(v).filter(k => v[k] !== 'ok'),
                         n: sws.length, sel: api.selection()});
                  }, 1200));
                }""")
                ok("%s: the widget's own visible swatch row marks exactly the colours this guard does"
                   % name,
                   agree["n"] > 0 and set(agree["widgetOff"]) == set(agree["guardOff"]),
                   {"widget_only": sorted(set(agree["widgetOff"]) - set(agree["guardOff"])),
                    "guard_only": sorted(set(agree["guardOff"]) - set(agree["widgetOff"])),
                    "n": agree["n"], "sel": agree["sel"]})
                ok("%s: and %s is one of them, so it cannot be chosen at %s either" % (name, c, l),
                   c in agree["widgetOff"] and c in agree["guardOff"], agree)
                await pg.evaluate("""() => { const sec = document.querySelector('[class*="pp-section-"]');
                  const r = sec.querySelector('[data-pk-tier][value="6"]'); if (r) r.click(); }""")
                await pg.wait_for_timeout(900)
            else:
                ok("%s: a colour with no variants at one whole length exists to test" % name, False, None)

            # every colour that is absent at one whole length must be struck at that length
            for l in lens:
                await set_value(pg, lpos, l, trusted=False)
                await set_value(pg, zpos, sizes[0], trusted=False)
                snap = await pg.evaluate(SNAP_JS)
                want = set()
                for c in cols:
                    k = tuple([c if a == ora["ca"] else (l if a == ora["la"] else sizes[0])
                               for a in range(len(ora["names"]))])
                    if not ora["grid"].get(k):
                        want.add(c)
                have = set(x["v"] for x in snap["chips"]["colour"] if x["off"])
                ok("%s: at %s / %s exactly the right colours are struck (%d)"
                   % (name, l, sizes[0], len(want)), have == want,
                   {"missing": sorted(want - have), "extra": sorted(have - want)})

            # ------------------------------------------------- E. the size jump
            print(" E. the cross-size jump carries colour and length")
            tgt_n = await warm_targets(pg)
            snap = await pg.evaluate(SNAP_JS)
            if not snap["tiles"]:
                ok("%s: the page has a cross-size row to fix" % name, False, None)
            else:
                thandle = await pg.evaluate("""() => { const a = document.querySelector('.bsc-family [data-bsc-family-link]');
                  return a ? ((a.getAttribute('data-clx-av-href') || a.getAttribute('href') || '')
                    .match(/\\/products\\/([^/?#]+)/) || [])[1] : null; }""")
                tora = pull(handle=thandle)
                print("    target %s -> %s (%d variants, %d colours)" % (
                    thandle, tora["title"], len(tora["grid"]), len(tora["values"][tora["names"][tora["ca"]]])))
                ok("%s: the tiles' target was resolved from their own href, not a literal" % name,
                   tgt_n == 1 and thandle and tora is not None, {"handles": tgt_n, "target": thandle})
                tcols = tora["values"][tora["names"][tora["ca"]]]
                tlens = tora["values"][tora["names"][tora["la"]]] if tora["la"] >= 0 else []

                def landing(href):
                    m = re.search(r"variant=(\d+)", href or "")
                    if not m:
                        return None
                    return tora["ids"].get(int(m.group(1)))

                # 1. a colour + length the target DOES stock: both must survive
                shared = [c for c in cols if c in tcols]
                ok("%s: the two products share colours to carry across" % name, bool(shared), len(shared))
                carried, carried_info, tested = True, [], 0
                for l in [x for x in lens if x in tlens]:
                    for c in shared[:4]:
                        # only a state the shopper could actually be in: this product must sell it
                        local = [tuple([c if a == ora["ca"] else (l if a == ora["la"] else z)
                                        for a in range(len(ora["names"]))]) for z in sizes]
                        if not any(k in ora["grid"] for k in local):
                            continue
                        tested += 1
                        await set_value(pg, cpos, c, trusted=False)
                        await set_value(pg, lpos, l, trusted=False)
                        await pg.wait_for_timeout(250)
                        tiles = (await pg.evaluate(SNAP_JS))["tiles"]
                        for t in tiles:
                            k = landing(t["href"])
                            want = tuple([c if a == tora["ca"] else (l if a == tora["la"] else t["size"])
                                          for a in range(len(tora["names"]))])
                            if want in tora["grid"]:
                                if k != want:
                                    carried = False
                                    carried_info.append({"colour": c, "len": l, "size": t["size"],
                                                         "href": t["href"], "landed": list(k) if k else None,
                                                         "wanted": list(want)})
                ok("%s: every tile lands on the chosen colour AND length wherever the target stocks it"
                   " (%d colour/length states)" % (name, tested), carried and tested > 0,
                   {"states": tested, "wrong": carried_info[:6]})

                # 2. the length fallback, when the target lacks that length for that colour+size
                lf = None
                for l in [x for x in lens if x in tlens]:
                    for c in shared:
                        miss = [z for z in [t["size"] for t in snap["tiles"]]
                                if tuple([c if a == tora["ca"] else (l if a == tora["la"] else z)
                                          for a in range(len(tora["names"]))]) not in tora["grid"]]
                        if miss and len(miss) < len(snap["tiles"]):
                            lf = (c, l, miss)
                            break
                    if lf:
                        break
                if lf:
                    c, l, miss = lf
                    await set_value(pg, cpos, c, trusted=False)
                    await set_value(pg, lpos, l, trusted=False)
                    await pg.wait_for_timeout(300)
                    sn = await pg.evaluate(SNAP_JS)
                    bad = []
                    for t in sn["tiles"]:
                        k = landing(t["href"])
                        if not k:
                            bad.append({"size": t["size"], "href": t["href"]})
                            continue
                        if k[tora["ca"]] != c:
                            bad.append({"size": t["size"], "colour_changed_to": k[tora["ca"]]})
                        if t["size"] in miss and tora["la"] >= 0 and k[tora["la"]] == l:
                            bad.append({"size": t["size"], "kept_an_impossible_length": l})
                    ok("%s: where a length is impossible, the COLOUR is still kept and the length moves"
                       % name, not bad, bad[:5])
                    note = sn["note"]
                    ok("%s: and the shopper is told which length they get (%r)" % (name, (note or {}).get("text", "")[:70]),
                       note and not note["hidden"] and l in note["text"]
                       and ("not made in " + ", ".join(miss) in note["text"]
                            or "not made in " + miss[0] + "-" + miss[-1] in note["text"]),
                       {"note": note, "missing_sizes": miss})
                else:
                    report["_no_length_fallback_" + name] = "the target stocks every shared colour at both lengths"
                    print("    (no length fallback possible on this pair - skipped)")

                # 3. the colour fallback and the stated affordance
                orphan = [c for c in cols if c not in tcols]
                ok("%s: there are colours that cannot travel (the case the note exists for)" % name,
                   bool(orphan), len(orphan))
                if orphan:
                    c = orphan[0]
                    await set_value(pg, lpos, lens[0], trusted=False)
                    await set_value(pg, cpos, c, trusted=False)
                    await pg.wait_for_timeout(400)
                    sn = await pg.evaluate(SNAP_JS)
                    dflt = tcols[0]
                    landed = [landing(t["href"]) for t in sn["tiles"]]
                    ok("%s: %s has no equivalent, so the tiles fall back to the target's default (%s)"
                       % (name, c, dflt),
                       all(k and k[tora["ca"]] == dflt for k in landed),
                       {"landed": [list(k) if k else None for k in landed], "default": dflt})
                    note = sn["note"]
                    txt = (note or {}).get("text", "")
                    ok("%s: and it SAYS SO before the tap, naming both colours" % name,
                       note and not note["hidden"] and c in txt and dflt in txt and "not made in" in txt, note)
                    ok("%s: the note is announced and the substituted tiles point at it" % name,
                       all(t["describedby"] for t in sn["tiles"]),
                       [(t["size"], t["describedby"]) for t in sn["tiles"]])
                    aria = await pg.evaluate("""() => { const a = document.querySelector('.clx-av-note');
                      return a ? {role: a.getAttribute('role'), live: a.getAttribute('aria-live'),
                                  fs: getComputedStyle(a).fontSize, col: getComputedStyle(a).color} : null; }""")
                    ok("%s: the note is role=status aria-live=polite at 13px in Celeste's #333" % name,
                       aria and aria["role"] == "status" and aria["live"] == "polite"
                       and aria["fs"] == "13px" and aria["col"] == "rgb(51, 51, 51)", aria)
                    # and it goes away again when it no longer applies
                    if shared:
                        await set_value(pg, cpos, shared[0], trusted=False)
                        await pg.wait_for_timeout(400)
                        sn2 = await pg.evaluate(SNAP_JS)
                        ok("%s: the note disappears when nothing is being substituted" % name,
                           sn2["note"] and sn2["note"]["hidden"], sn2["note"])

                # 4. before the target grid is known, the href is left alone rather than guessed
                pg2 = await s.open(key, "d", wait_ms=6000)
                raw = await pg2.evaluate("""() => [...document.querySelectorAll('.bsc-family [data-bsc-family-link]')]
                  .map(a => ({href: a.getAttribute('href'), ready: a.getAttribute('data-clx-av-ready')}))""")
                ok("%s: on a cold page the server href is kept until the target grid arrives" % name,
                   all(r["ready"] is None for r in raw) or all(r["ready"] == "1" for r in raw), raw)

                # 5. FOLLOW the link. The brief says the jump must LAND on that colour and length, so
                #    the last word is the landing page's own option rows, not the href we wrote.
                if shared:
                    c = shared[0]
                    l = [x for x in lens if x in tlens][0] if [x for x in lens if x in tlens] else None
                    await pg2.evaluate(EXPAND_JS)
                    await set_value(pg2, cpos, c, trusted=False)
                    if l:
                        await set_value(pg2, lpos, l, trusted=False)
                    await warm_targets(pg2)
                    pre = await pg2.evaluate(SNAP_JS)
                    tile = next((t for t in pre["tiles"] if not t["off"]), None)
                    if not tile:
                        ok("%s: a tile is clickable to follow" % name, False, pre["tiles"])
                    else:
                        loc = pg2.locator('.bsc-family [data-bsc-family-link]').first
                        await loc.scroll_into_view_if_needed(timeout=10000)
                        await loc.click(timeout=10000, force=True)
                        await pg2.wait_for_load_state("domcontentloaded", timeout=60000)
                        await pg2.wait_for_timeout(5000)
                        landed = await pg2.evaluate("""() => {
                          const act = p => { const e = document.querySelector(
                            '.pdp-option-selector[data-option-position="' + p + '"].active');
                            return e ? e.getAttribute('data-option-value') : null; };
                          return {path: location.pathname, variant: new URLSearchParams(location.search).get('variant'),
                                  theme: window.Shopify && Shopify.theme && Shopify.theme.id,
                                  o1: act(1), o2: act(2), o3: act(3)}; }""")
                        want_size = tile["size"]
                        got = [landed["o1"], landed["o2"], landed["o3"]][:len(tora["names"])]
                        ok("%s: following the %s tile really LANDS on %s / %s / %s"
                           % (name, want_size, c, l, want_size),
                           got[tora["ca"]] == c and (tora["la"] < 0 or got[tora["la"]] == l)
                           and str(got[tora["za"]] or "").startswith(want_size),
                           {"landed": landed, "wanted": [c, l, want_size], "tile": tile})
                        ok("%s: and the landing page is still the theme under test" % name,
                           landed["theme"] == (H.LIVE_THEME if LIVE else H.DEV_THEME),
                           {"theme": landed["theme"]})

            # ------------------------------------------------- F. the oos branch
            print(" F. 'exists but sold out' (no Celeste variant can produce this today)")
            oos = await pg.evaluate("""async () => {
              const sec = document.querySelector('[class*="pp-section-"]');
              const sid = sec.className.match(/pp-section-([\\w-]+)/)[1];
              const api = window.clxAvail[sid];
              const sel = api.selection(), ax = api.axes();
              const g = api.grid();
              /* pick a variant that matches the current colour+length and whose size is NOT chosen */
              const row = g.find(v => v.o[ax.CA] === sel[ax.CA] && (ax.LA < 0 || v.o[ax.LA] === sel[ax.LA])
                                      && v.o[ax.ZA] !== sel[ax.ZA] && v.a);
              if (!row) return {err: 'no candidate'};
              const size = row.o[ax.ZA];
              const before = api.verdict(sel).size[size];
              api._testSetAvailable(row.id, false);
              const after = api.verdict(sel).size[size];
              const chip = api.chips().size.find(c => c.v === size);
              const out = {size: size, before: before, after: after, chip: chip};
              api._testSetAvailable(row.id, true);
              out.restored = api.verdict(api.selection()).size[size];
              return out;
            }""")
            ok("%s: a variant that exists but is not purchasable reads 'oos', not 'none'" % name,
               oos.get("before") == "ok" and oos.get("after") == "oos"
               and oos.get("chip", {}).get("av") == "oos" and oos.get("chip", {}).get("off") is True, oos)
            ok("%s: and it is kept in the row and struck, exactly as True Classic strikes theirs" % name,
               oos.get("chip", {}).get("off") is True and oos.get("chip", {}).get("aria") == "true", oos.get("chip"))
            ok("%s: restoring availability clears the mark (no sticky state)" % name,
               oos.get("restored") == "ok", oos)

            # ------------------------------------------------- G. no regression
            print(" G. no regression")
            ok("%s: zero page errors" % name, not errs, errs[:4])
            av_errs = [c for c in cons if "clx-pack-avail" in c]
            ok("%s: the snippet logged no error" % name, not av_errs, av_errs[:4])
            fired = await pg.evaluate("""async () => { let n = 0;
              const h = () => { n++; }; document.addEventListener('clx-pack:change', h);
              const sec = document.querySelector('[class*="pp-section-"]');
              /* switch tier away and back - a real state change the widget must still broadcast */
              for (const v of ['1', '3', '6']) {
                const r = sec.querySelector('[data-pk-tier][value="' + v + '"]');
                if (r) { r.click(); await new Promise(x => setTimeout(x, 500)); }
              }
              await new Promise(r2 => setTimeout(r2, 700));
              document.removeEventListener('clx-pack:change', h); return n; }""")
            ok("%s: the widget still emits clx-pack:change (its own flow is untouched)" % name,
               fired > 0, fired)

            # phone width: the note must not push the column sideways
            pgm = await s.open(key, "m", wait_ms=7000)
            await pgm.evaluate(EXPAND_JS)
            orphan_m = await pgm.evaluate("""async () => {
              const sec = document.querySelector('[class*="pp-section-"]');
              const sid = sec.className.match(/pp-section-([\\w-]+)/)[1];
              const api = window.clxAvail[sid];
              const row = sec.querySelector('.bsc-family');
              if (row) { const hs = [...new Set([...row.querySelectorAll('[data-bsc-family-link]')]
                  .map(a => ((a.getAttribute('data-clx-av-href') || a.getAttribute('href') || '')
                    .match(/\\/products\\/([^/?#]+)/) || [])[1]).filter(Boolean))];
                await Promise.all(hs.map(h => api.load(h))); api.refresh(); }
              await new Promise(r => setTimeout(r, 400));
              const p = sec.querySelector('.clx-av-note');
              return {overflow: document.documentElement.scrollWidth - window.innerWidth,
                      note: p ? {w: Math.round(p.getBoundingClientRect().width),
                                 right: Math.round(p.getBoundingClientRect().right),
                                 fs: getComputedStyle(p).fontSize, hidden: !!p.hidden} : null,
                      rows: new Set([...sec.querySelectorAll('.pdp-size-option-block .pdp-option-button-grid .pdp-size-btn')]
                        .map(b => Math.round(b.getBoundingClientRect().y))).size};
            }""")
            ok("%s: 390 - no horizontal overflow" % name, orphan_m["overflow"] <= 0, orphan_m)
            ok("%s: 390 - the size chips are still one row" % name, orphan_m["rows"] == 1, orphan_m)
            await H.shot(pgm, ".pdp-size-option-block", "avail/%s_size_m" % name)
            await H.shot(pg, ".pdp-size-option-block", "avail/%s_size_d" % name)

    os.makedirs(DATA, exist_ok=True)
    out = os.path.join(DATA, "qa_avail%s.json" % ("_live" if LIVE else ""))
    with open(out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    print("\n%d checks, %d failed%s" % (n[0], len(fails), (": " + ", ".join(fails)) if fails else ""))
    print("report -> " + out)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
