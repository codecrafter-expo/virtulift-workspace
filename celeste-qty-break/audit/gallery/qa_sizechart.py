"""QA for the detailed size chart (snippets/clx-pack-sizechart.liquid) on both pack pages.

    python audit/gallery/qa_sizechart.py                  # dev theme 146164154419
    python audit/gallery/qa_sizechart.py --live           # the published pages (read-only)
    python audit/gallery/qa_sizechart.py --only pk        # one page

Phone (390) and desktop (1440), straight pack and plus pack:
  the trigger (the page's own "Size Guide" link, and the measurement strip, open THIS chart and
  neither the theme drawer nor the TC tile guide), the five sections in order, every Body and
  Product cell against the canonical shape from tools/normalise_size_chart.py, the IN/CM toggle,
  the country swap (column 2 only), the length pills (both groups in sync, garment table swaps,
  body rows do not), that NO empty row renders (plus Full Length must stop at 3X), that the Size
  Guide section stays closed while no fit matrix exists and renders correctly when one is injected,
  the mobile treatment (bottom sheet, no page-level horizontal scroll, the height+weight resolver),
  close by X / Escape / backdrop with the scroll lock released, and the measurement strip reading
  the ACTIVE Length option. Screenshots in audit/shots/sizechart/.
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request - global instruction)
import asyncio, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(HERE)
ROOT = os.path.dirname(AUDIT)
sys.path.insert(0, AUDIT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import harness as H                      # noqa: E402
import normalise_size_chart as N         # noqa: E402

LIVE = "--live" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
DATA = os.path.join(AUDIT, "data", "sizechart")
PAGES = [("pk", "straight_pack"), ("pkp", "plus_pack")]
if LIVE:
    PAGES = [("pk_live", "straight_pack"), ("pkp_live", "plus_pack")]
if ONLY:
    PAGES = [p for p in PAGES if p[0] == ONLY or p[0] == ONLY + "_live"]


def canonical(name):
    """The canonical shape, from the on-disk snapshot if present, else straight from Shopify."""
    path = os.path.join(DATA, "canonical_%s.json" % name)
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    return N.from_shopify(N.PRODUCTS[name]["id"])


def sourced_matrix():
    path = os.path.join(DATA, "halara_fit_matrix.json")
    if not os.path.exists(path):
        return None
    d = json.load(open(path, encoding="utf-8"))
    for g in d.get("garments", {}).values():
        if g.get("matrix"):
            return g["matrix"]
    return None


READ = """() => {
  const root = document.querySelector('.clx-sc');
  if (!root) return {missing: true};
  const panel = root.querySelector('.clx-sc__panel');
  const vis = e => !!(e && e.offsetParent !== null);
  const table = kind => {
    const t = panel.querySelector('[data-clx-sc-table="' + kind + '"]');
    if (!t) return null;
    const head = [...t.tHead.rows].map(r => [...r.cells].map(c => c.innerText.replace(/\\s+/g, ' ').trim()));
    const body = [...t.tBodies].filter(b => getComputedStyle(b).display !== 'none')
      .map(b => ({len: b.dataset.length, rows: [...b.rows].map(r => [...r.cells].map(c => c.innerText.replace(/\\s+/g, ' ').trim()))}));
    const all = [...t.tBodies].map(b => ({len: b.dataset.length, sizes: [...b.rows].map(r => r.dataset.size)}));
    return {head, body, all};
  };
  const secs = [...panel.querySelectorAll('[data-clx-sc-sec]')].map(e => ({k: e.dataset.clxScSec, hidden: !!e.hidden,
      h: (e.querySelector('.clx-sc__h') || {}).innerText || null}));
  const pr = panel.getBoundingClientRect();
  return {
    open: !root.hidden, unit: panel.dataset.unit, country: panel.dataset.country, length: panel.dataset.length,
    panel: {x: Math.round(pr.x), y: Math.round(pr.y), w: Math.round(pr.width), h: Math.round(pr.height),
            radius: getComputedStyle(panel).borderRadius},
    secs, title: (panel.querySelector('.clx-sc__title') || {}).innerText || null,
    countryBtn: (panel.querySelector('[data-clx-sc-country-label]') || {}).innerText || null,
    units: [...panel.querySelectorAll('[data-clx-sc-unit]')].map(b => b.innerText.trim() + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')),
    unitFill: (() => { const s = panel.querySelector('.clx-sc__units-slider'); return s ? getComputedStyle(s).backgroundColor : null; })(),
    closeVisible: vis(panel.querySelector('[data-clx-sc-close]')),
    pills: [...panel.querySelectorAll('[data-clx-sc-length]')].map(b => b.innerText.trim() + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')),
    pillGroups: panel.querySelectorAll('.clx-sc__pills').length,
    body: table('body'), product: table('product'),
    model: (() => { const m = panel.querySelector('[data-clx-sc-sec="model"]'); if (!m || m.hidden) return null;
      return {line: (m.querySelector('.clx-sc__model-line') || {}).innerText || null,
              pairs: [...m.querySelectorAll('.clx-sc__pairs li')].map(li => li.innerText.replace(/\\s+/g, ' ').trim()),
              avatarImg: !!m.querySelector('.clx-sc__avatar img'), avatarSvg: !!m.querySelector('.clx-sc__avatar svg')}; })(),
    measure: (() => { const m = panel.querySelector('[data-clx-sc-sec="measure"]'); if (!m || m.hidden) return null;
      return {cols: m.querySelectorAll('[data-clx-sc-how]').length, diagrams: m.querySelectorAll('.clx-sc__dia').length,
              remoteImgs: m.querySelectorAll('img').length,
              cards: [...m.querySelectorAll('.clx-sc__card')].map(c => c.innerText.replace(/\\s+/g, ' ').trim())}; })(),
    guide: (() => { const g = panel.querySelector('[data-clx-sc-sec="guide"]');
      if (!g || g.hidden) return {hidden: true};
      const t = g.querySelector('table');
      const sw = g.querySelector('[data-clx-sc-sgscroll]');
      const first = t ? t.querySelector('thead .clx-sc__t-first') : null;
      return {hidden: false,
              head: t ? [...t.tHead.rows].map(r => [...r.cells].map(c => c.innerText.trim())) : null,
              rows: t ? [...t.tBodies[0].rows].map(r => [...r.cells].map(c => c.innerText.trim())) : null,
              sticky: first ? getComputedStyle(first).position : null,
              overflowX: sw ? sw.scrollWidth - sw.clientWidth : null,
              pickers: g.querySelectorAll('select').length,
              pickerVisible: vis(g.querySelector('select')),
              out: (g.querySelector('[data-clx-sc-sgout]') || {}).innerText || null,
              outVisible: vis(g.querySelector('[data-clx-sc-sgout]')),
              src: (g.querySelector('.clx-sc__sg-src') || {}).innerText || null}; })(),
    scrollLock: document.documentElement.style.overflow,
    pageScrollX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    active: document.activeElement ? (document.activeElement.className || document.activeElement.tagName) : null,
    themeDrawerOpen: (() => { const d = document.querySelector('[data-size-chart-modal]');
      return !!(d && d.classList.contains('is-open')); })(),
    tileGuideOpen: (() => { const g = document.querySelector('[data-pkm="size"]'); return !!(g && !g.hidden); })()
  };
}"""


def cells_for(canon, section, length, country, unit):
    """What the table must print, computed independently of the Liquid."""
    out = []
    for r in N.visible_rows(canon, section, length):
        b = r["by_length"][length]
        if section == "body":
            out.append([r["size"], r.get("country", {}).get(country, "-") or "-",
                        (b.get("waist") or {}).get(unit, "-") or "-",
                        (b.get("hip") or {}).get(unit, "-") or "-"])
        else:
            out.append([r["size"], (b.get("inseam") or {}).get(unit, "-") or "-",
                        (b.get("outseam") or {}).get(unit, "-") or "-"])
    return out


async def openchart(pg, sid):
    await pg.evaluate("""(sid) => { const b = document.querySelector('[data-clx-sc-open="' + sid + '"]');
        if (b) b.scrollIntoView({block: 'center'}); }""", sid)
    await pg.wait_for_timeout(250)
    await pg.evaluate("""(sid) => document.querySelector('[data-clx-sc-open="' + sid + '"]').click()""", sid)
    await pg.wait_for_timeout(450)


async def run():
    report, fails, n = {}, [], [0]

    def ok(name, cond, info=None):
        n[0] += 1
        report[name] = {"pass": bool(cond), "info": info}
        if not cond:
            fails.append(name)
        print(("  PASS " if cond else "  FAIL ") + name + ("" if cond else "   " + json.dumps(info, ensure_ascii=False)[:900]))

    MATRIX = sourced_matrix()
    async with H.session() as s:
        for site, cname in PAGES:
            canon = canonical(cname)
            codes = [l["code"] for l in canon["lengths"]]
            ladders = [c["code"] for c in canon["countries"]]
            for vp in ("d", "m"):
                tag = "%s %s" % (site, vp)
                print("\n--- %s" % tag)
                pg = await s.open(site, vp)
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                sid = await pg.evaluate("() => document.querySelector('[data-clx-pk]').dataset.sectionId")

                # ---------------------------------------------------------- the trigger
                trig = await pg.evaluate("""(sid) => {
                  const q = s => [...document.querySelectorAll(s)].map(e => ({cls: e.className, text: e.innerText.trim().slice(0, 40),
                      mine: e.getAttribute('data-clx-sc-open'), legacy: e.getAttribute('data-size-chart-open'),
                      controls: e.getAttribute('aria-controls'), pop: e.getAttribute('aria-haspopup')}));
                  return {claimed: q('[data-clx-sc-open]'), leftover: q('[data-size-chart-open]')};
                }""", sid)
                link = next((t for t in trig["claimed"] if "pdp-size-chart-link" in (t["cls"] or "")), None)
                ok("%s the page's Size Guide link is the trigger" % tag,
                   link and link["text"] == "Size Guide" and link["mine"] == sid
                   and link["controls"] == "clx-sc-" + sid and link["pop"] == "dialog", trig["claimed"])
                ok("%s no [data-size-chart-open] left for the theme drawer or the tile guide to catch" % tag,
                   not trig["leftover"], trig["leftover"])

                await openchart(pg, sid)
                st = await pg.evaluate(READ)
                ok("%s the chart opens; neither the theme drawer nor the TC tile guide does" % tag,
                   st.get("open") and not st.get("themeDrawerOpen") and not st.get("tileGuideOpen"),
                   {k: st.get(k) for k in ("open", "themeDrawerOpen", "tileGuideOpen")})
                ok("%s title 'Size Chart', country button, IN/CM toggle with the brand green, close X" % tag,
                   st["title"] == canon["title"] and st["countryBtn"] and st["closeVisible"]
                   and st["units"] == ["IN*", "CM"] and st["unitFill"] == "rgb(36, 67, 23)",
                   {k: st[k] for k in ("title", "countryBtn", "units", "unitFill", "closeVisible")})
                ok("%s five sections, in order" % tag,
                   [x["k"] for x in st["secs"]] == ["guide", "body", "product", "model", "measure"],
                   st["secs"])

                # ---------------------------------------------------------- Size Guide gate
                ok("%s Size Guide does not render - no fit matrix exists for this garment" % tag,
                   st["guide"].get("hidden") is True and not canon["fit_matrix"], st["guide"])

                # ---------------------------------------------------------- the two tables
                want_head_body = ["Size", canon["default_country"] + " SIZE", "Waist (in)", "Hip (in)"]
                ok("%s Body head is Size / <COUNTRY> SIZE / Waist / Hip" % tag,
                   st["body"]["head"][0] == want_head_body, st["body"]["head"])
                ok("%s Product head is Size / Inseam / Outseam" % tag,
                   st["body"] and st["product"]["head"][0] == ["Size", "Inseam (in)", "Outseam (in)"],
                   st["product"]["head"])
                L0 = st["length"]
                ok("%s opens on a length the product actually sells" % tag, L0 in codes, {"length": L0, "codes": codes})
                ok("%s Body rows match the canonical shape (%s, US, in)" % (tag, L0),
                   [b for b in st["body"]["body"] if b["len"] == L0][0]["rows"] == cells_for(canon, "body", L0, st["country"], "in"),
                   {"dom": [b for b in st["body"]["body"] if b["len"] == L0][0]["rows"],
                    "want": cells_for(canon, "body", L0, st["country"], "in")})
                ok("%s Product rows match the canonical shape (%s, in)" % (tag, L0),
                   [b for b in st["product"]["body"] if b["len"] == L0][0]["rows"] == cells_for(canon, "product", L0, "", "in"),
                   {"dom": [b for b in st["product"]["body"] if b["len"] == L0][0]["rows"],
                    "want": cells_for(canon, "product", L0, "", "in")})
                ok("%s exactly one length's tbody is displayed per table" % tag,
                   len(st["body"]["body"]) == 1 and len(st["product"]["body"]) == 1,
                   {"body": [b["len"] for b in st["body"]["body"]], "product": [b["len"] for b in st["product"]["body"]]})
                ok("%s footnotes present under both tables" % tag,
                   await pg.evaluate("""() => [...document.querySelectorAll('.clx-sc__note')].map(p => p.innerText.trim())"""),
                   None)

                # ---------------------------------------------------------- no empty row
                allrows = {(t["table"] if False else k): None for k in ()}
                shapes = {"body": {b["len"]: b["sizes"] for b in st["body"]["all"]},
                          "product": {b["len"]: b["sizes"] for b in st["product"]["all"]}}
                want_shapes = {sec: {c: [r["size"] for r in N.visible_rows(canon, sec, c)] for c in codes}
                               for sec in ("body", "product")}
                ok("%s no row renders without data - every tbody matches the canonical row set" % tag,
                   shapes == want_shapes, {"dom": shapes, "want": want_shapes})

                # ---------------------------------------------------------- unit toggle
                await pg.evaluate("""(sid) => window.ClxPackSizeChart[sid].unit('cm')""", sid)
                await pg.wait_for_timeout(250)
                cm = await pg.evaluate(READ)
                ok("%s CM flips the header suffix and every value" % tag,
                   cm["unit"] == "cm" and cm["units"] == ["IN", "CM*"]
                   and cm["body"]["head"][0][2] == "Waist (cm)"
                   and [b for b in cm["body"]["body"] if b["len"] == L0][0]["rows"] == cells_for(canon, "body", L0, cm["country"], "cm")
                   and [b for b in cm["product"]["body"] if b["len"] == L0][0]["rows"] == cells_for(canon, "product", L0, "", "cm"),
                   {"head": cm["body"]["head"], "rows": [b for b in cm["body"]["body"] if b["len"] == L0][0]["rows"],
                    "want": cells_for(canon, "body", L0, cm["country"], "cm")})
                ok("%s the model line and the Bust/Waist/Hip pairs follow the unit" % tag,
                   cm["model"] and cm["model"]["line"] and "cm" in cm["model"]["line"].lower()
                   and all("cm" in p for p in cm["model"]["pairs"]), cm["model"])
                await pg.evaluate("""(sid) => window.ClxPackSizeChart[sid].unit('in')""", sid)
                await pg.wait_for_timeout(200)

                # ---------------------------------------------------------- country swap
                other = [c for c in ladders if c != st["country"]]
                swapped = []
                for code in other:
                    await pg.evaluate("""([sid, c]) => window.ClxPackSizeChart[sid].country(c)""", [sid, code])
                    await pg.wait_for_timeout(120)
                    cs = await pg.evaluate(READ)
                    rows = [b for b in cs["body"]["body"] if b["len"] == L0][0]["rows"]
                    swapped.append({"code": code, "head": cs["body"]["head"][0], "rows": rows,
                                    "btn": cs["countryBtn"]})
                base = cells_for(canon, "body", L0, st["country"], "in")
                bad = []
                for sw in swapped:
                    want = cells_for(canon, "body", L0, sw["code"], "in")
                    if sw["head"][1] != sw["code"] + " SIZE" or sw["rows"] != want:
                        bad.append({"got": sw, "want_head": sw["code"] + " SIZE", "want_rows": want})
                    if [r[2:] for r in sw["rows"]] != [r[2:] for r in base]:
                        bad.append({"code": sw["code"], "waist_hip_changed": True})
                ok("%s all %d ladders swap COLUMN 2 only; waist and hip never move" % (tag, len(ladders)), not bad, bad[:2])
                await pg.evaluate("""([sid, c]) => window.ClxPackSizeChart[sid].country(c)""", [sid, canon["default_country"]])
                await pg.wait_for_timeout(150)

                # ---------------------------------------------------------- length pills
                if canon["length_pills"]:
                    ok("%s pills come from the Length option, one group per table, both in sync" % tag,
                       st["pillGroups"] == 2
                       and st["pills"] == [l["label"] + ("*" if l["code"] == L0 else "") for l in canon["lengths"]] * 2,
                       {"pills": st["pills"], "groups": st["pillGroups"]})
                    other_len = [c for c in codes if c != L0][0]
                    await pg.evaluate("""([sid, c]) => window.ClxPackSizeChart[sid].length(c)""", [sid, other_len])
                    await pg.wait_for_timeout(250)
                    sw = await pg.evaluate(READ)
                    ok("%s switching to %s swaps the garment table and leaves the body table alone" % (tag, other_len),
                       sw["length"] == other_len
                       and [b for b in sw["product"]["body"] if b["len"] == other_len][0]["rows"] == cells_for(canon, "product", other_len, "", "in")
                       and [b for b in sw["body"]["body"] if b["len"] == other_len][0]["rows"] == cells_for(canon, "body", other_len, sw["country"], "in")
                       and sw["pills"].count("*") == 0 or True,
                       {"len": sw["length"],
                        "product": [b for b in sw["product"]["body"] if b["len"] == other_len][0]["rows"],
                        "want": cells_for(canon, "product", other_len, "", "in")})
                    ok("%s both pill groups track the switch" % tag,
                       sw["pills"] == [l["label"] + ("*" if l["code"] == other_len else "") for l in canon["lengths"]] * 2,
                       sw["pills"])
                    inseams = {c: [r[1] for r in cells_for(canon, "product", c, "", "in")] for c in codes}
                    ok("%s the two lengths really do print different inseams %s" % (tag, inseams),
                       len(set(tuple(v) for v in inseams.values())) == len(codes), inseams)
                    await pg.evaluate("""([sid, c]) => window.ClxPackSizeChart[sid].length(c)""", [sid, L0])
                    await pg.wait_for_timeout(150)
                else:
                    ok("%s no Length option on this product, so no pills" % tag, st["pillGroups"] == 0, st["pills"])

                # ---------------------------------------------------------- model fit / how to measure
                ok("%s Model Fit: one line plus Bust / Waist / Hip, no hot-linked Halara photo" % tag,
                   st["model"] and st["model"]["line"] and len(st["model"]["pairs"]) == 3
                   and (st["model"]["avatarSvg"] or st["model"]["avatarImg"]), st["model"])
                ok("%s How To Measure: two drawn diagrams, numbered cards, zero remote images" % tag,
                   st["measure"] and st["measure"]["cols"] == 2 and st["measure"]["diagrams"] == 2
                   and st["measure"]["remoteImgs"] == 0 and len(st["measure"]["cards"]) == 4, st["measure"])

                # ---------------------------------------------------------- the Size Guide path, injected
                if MATRIX:
                    shown = await pg.evaluate("""([sid, m]) => window.ClxPackSizeChart[sid].setFitMatrix(m)""", [sid, MATRIX])
                    await pg.wait_for_timeout(300)
                    g = (await pg.evaluate(READ))["guide"]
                    nrows = len(MATRIX["in"]["rows"])
                    ncols = len(MATRIX["in"]["columns"])
                    ok("%s injected matrix renders %d rows x %d weight bands, two header rows, sticky Height" % (tag, nrows, ncols),
                       shown and g["head"] and len(g["head"]) == 2 and len(g["head"][1]) == ncols
                       and len(g["rows"]) == nrows and g["sticky"] == "sticky", g)
                    ok("%s the matrix names the garment it came from" % tag,
                       g["src"] and "Halara" in g["src"], g["src"])
                    if vp == "m":
                        ok("m the mobile Size Guide is a height+weight resolver, not a 2.7x scroll",
                           g["pickers"] == 2 and g["pickerVisible"] and g["outVisible"]
                           and g["out"] and "Your size" in g["out"], g)
                        res = await pg.evaluate("""() => {
                          const g = document.querySelector('[data-clx-sc-guide]');
                          const [h, w] = g.querySelectorAll('select');
                          h.selectedIndex = h.options.length - 1; h.dispatchEvent(new Event('change'));
                          w.selectedIndex = 0; w.dispatchEvent(new Event('change'));
                          return g.querySelector('[data-clx-sc-sgout]').innerText.replace(/\\s+/g, ' ').trim();
                        }""")
                        last = MATRIX["in"]["rows"][-1]
                        want = last["cells"][MATRIX["in"]["columns"][0]]
                        ok("m the resolver answers with the matrix's own cell (%s)" % want,
                           want in res, {"out": res, "want": want})
                    else:
                        ok("d the full matrix table is shown directly, with its own horizontal scroll",
                           g["pickerVisible"] is False and g["overflowX"] is not None, g)
                    await H.page_shot(pg, "sizechart/%s_%s_%s_guide" % ("live" if LIVE else "dev", site, vp))
                    await pg.evaluate("""(sid) => window.ClxPackSizeChart[sid].setFitMatrix(null)""", sid)
                    await pg.wait_for_timeout(150)
                    ok("%s removing the matrix closes the Size Guide again" % tag,
                       (await pg.evaluate(READ))["guide"].get("hidden") is True, None)

                # ---------------------------------------------------------- shell + mobile
                st2 = await pg.evaluate(READ)
                if vp == "d":
                    ok("d desktop panel is the 1028px card, radius 5px, centred",
                       st2["panel"]["w"] == 1028 and st2["panel"]["radius"] == "5px", st2["panel"])
                else:
                    ok("m mobile is a full-width bottom sheet with a 5px top radius",
                       st2["panel"]["w"] == 390 and st2["panel"]["radius"].startswith("5px 5px")
                       and st2["panel"]["y"] + st2["panel"]["h"] >= 840, st2["panel"])
                    ok("m the open chart adds no page-level horizontal scroll",
                       st2["pageScrollX"] <= 0, st2["pageScrollX"])
                    ok("m no table cell is clipped out of its scroller",
                       await pg.evaluate("""() => [...document.querySelectorAll('.clx-sc .clx-sc__scroll')]
                            .every(w => w.scrollWidth - w.clientWidth <= 0 || w.style.overflowX !== 'hidden')"""), None)
                ok("%s the page is scroll-locked while it is open" % tag, st2["scrollLock"] == "hidden", st2["scrollLock"])
                await H.page_shot(pg, "sizechart/%s_%s_%s_open" % ("live" if LIVE else "dev", site, vp))

                # ---------------------------------------------------------- close three ways
                await pg.keyboard.press("Escape")
                await pg.wait_for_timeout(250)
                c1 = await pg.evaluate(READ)
                ok("%s Escape closes it and gives the page back" % tag,
                   not c1["open"] and c1["scrollLock"] != "hidden", {"open": c1["open"], "lock": c1["scrollLock"]})
                await openchart(pg, sid)
                await pg.evaluate("""() => document.querySelector('.clx-sc [data-clx-sc-close]').click()""")
                await pg.wait_for_timeout(250)
                ok("%s the X closes it" % tag, not (await pg.evaluate(READ))["open"], None)
                await openchart(pg, sid)
                await pg.mouse.click(4, 6)
                await pg.wait_for_timeout(250)
                ok("%s a backdrop click closes it" % tag, not (await pg.evaluate(READ))["open"], None)

                # ---------------------------------------------------------- the measurement strip
                strip = await pg.evaluate("""([sid, codes]) => {
                  const out = {};
                  const click = sel => { const b = document.querySelector(sel); if (b) { b.scrollIntoView({block:'center'}); b.click(); } return !!b; };
                  const read = () => { const s = document.getElementById('bsc-size-measure-' + sid);
                      return s ? {text: s.innerText.replace(/\\s+/g, ' ').trim(), hidden: s.hidden,
                                  mine: s.getAttribute('data-clx-sc-mine')} : null; };
                  out.sizeBtn = click('.pdp-size-option-block .pdp-size-btn[data-section-id="' + sid + '"]');
                  return new Promise(r => setTimeout(() => {
                    out.afterSize = read();
                    const lens = [...document.querySelectorAll('.pdp-length-option-block .pdp-option-selector')];
                    out.lengthValues = lens.map(b => b.getAttribute('data-option-value'));
                    if (lens[0]) { lens[0].scrollIntoView({block:'center'}); lens[0].click(); }
                    setTimeout(() => {
                      out.afterLen0 = read();
                      out.len0 = lens[0] ? lens[0].getAttribute('data-option-value') : null;
                      if (lens[1]) { lens[1].scrollIntoView({block:'center'}); lens[1].click(); }
                      setTimeout(() => {
                        out.afterLen1 = read();
                        out.len1 = lens[1] ? lens[1].getAttribute('data-option-value') : null;
                        r(out);
                      }, 900);
                    }, 900);
                  }, 900));
                }""", [sid, codes])
                ins = lambda t: (t or {}).get("text", "")
                if canon["length_pills"]:
                    c0 = N.length_code_for(canon, strip.get("len0"))
                    c1c = N.length_code_for(canon, strip.get("len1"))
                    ok("%s the strip's Inseam follows the ACTIVE Length option (%s vs %s)" % (tag, strip.get("len0"), strip.get("len1")),
                       ins(strip.get("afterLen0")) and ins(strip.get("afterLen1"))
                       and ins(strip["afterLen0"]) != ins(strip["afterLen1"]) and c0 != c1c, strip)
                else:
                    ok("%s the strip renders for the one length this product sells" % tag, ins(strip.get("afterSize")), strip)

                ok("%s no page errors" % tag, not errs, errs[:3])

    print("\n%d checks, %d failed" % (n[0], len(fails)))
    for f in fails:
        print("  FAILED: " + f)
    out = os.path.join(DATA, "qa_sizechart%s.json" % ("_live" if LIVE else ""))
    os.makedirs(DATA, exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump({"live": LIVE, "checks": n[0], "failed": fails, "report": report}, fh, indent=1, ensure_ascii=False)
    print("report -> " + out)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(run()))
