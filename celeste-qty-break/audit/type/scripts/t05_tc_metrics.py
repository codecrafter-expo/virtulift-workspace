"""Measure Sk-Modernist ("Modernist") on TC's own page after document.fonts.ready. ONE page load (tc3, m).
Writes data/type/tc_font_metrics.json and shots/type/specimen_tc.png. The font file itself is never saved."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tinv as T
from metrics_js import METRICS_JS, GLYPHS, REF, PANGRAM
from specimen import panel_html, PANEL_JS, BASELINE_JS, COMBOS
H = T.H
D = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/data/type"


async def main():
    specs = json.load(open(os.path.join(D, "tc_specs.json"), encoding="utf-8"))
    run = []
    for s in specs:
        base = {k: s[k] for k in ("text", "fs", "fw", "ffs", "fvn", "kern")}
        run.append(dict(base, id=s["id"], ls=s["ls"]))
        run.append(dict(base, id=s["id"] + "_0", ls="0px"))
    async with H.session() as ses:
        pg = await ses.open("tc3", "m")
        await pg.evaluate("() => document.fonts.ready")
        faces = await pg.evaluate("() => { const a = []; document.fonts.forEach(f => a.push([f.family, f.weight, f.status])); return a.filter(x => /modernist|mono/i.test(x[0])); }")
        m = await pg.evaluate(METRICS_JS, ["Modernist", [400, 700], run, GLYPHS, REF, PANGRAM, {"strip": True, "precise": True}])
        m["faces"] = faces
        m["baselines"] = await pg.evaluate(BASELINE_JS, ["Modernist", COMBOS])
        # check the inventory element widths against the span method for whole-string nodes
        await pg.evaluate(PANEL_JS, panel_html("Modernist", "True Classic - Sk-Modernist (live)"))
        await pg.wait_for_timeout(500)
        el = pg.locator("#clx-type-panel")
        p = os.path.join(H.SHOTS, "type", "specimen_tc.png")
        await el.screenshot(path=p)
        m["specimen"] = p
    for w in ("400", "700"):
        if w in m["strips"]:
            pass
    json.dump(m, open(os.path.join(D, "tc_font_metrics.json"), "w", encoding="utf-8"), ensure_ascii=False)
    w4, w7 = m["weights"]["400"], m["weights"]["700"]
    for w, v in (("400", w4), ("700", w7)):
        print(w, "check", v["check"], "xh", round(v["x"]["a"], 2), "cap", round(v["H"]["a"], 2), "asc(Hg)", round(v["Hg"]["a"], 2), "desc(Hg)", round(v["Hg"]["d"], 2),
              "fontBB", round(v["Hg"]["fa"], 2), round(v["Hg"]["fd"], 2), "avgRef", round(v["avgAdvanceRef"], 3), "avgPangram", round(v["avgAdvancePangram"], 3),
              "ink", round(v["ink"], 4), "l-stem", round(v["l"]["l"] + v["l"]["r"], 2), "digits", {k: round(x, 2) for k, x in v["digits"].items()})
    print("faces", faces)
    print("baselines", m["baselines"])
    print("specs measured", len(m["specs"]))

asyncio.run(main())
