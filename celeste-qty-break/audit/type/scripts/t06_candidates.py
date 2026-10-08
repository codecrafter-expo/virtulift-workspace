"""Load ~75 Google Fonts candidates in my OWN headless page and measure them exactly as Sk-Modernist was measured.
No True Classic / Shopify page loads. Writes data/type/cand_metrics.json (+ glyph strips to the scratchpad)."""
import celeste_qa_ua  # noqa: F401  -- tags store requests as CelesteQAbot so Shopify files test runs as bots
import asyncio, base64, json, os, re, sys, urllib.request, urllib.parse
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metrics_js import METRICS_JS, GLYPHS, REF, PANGRAM

HERE = os.path.dirname(os.path.abspath(__file__))
D = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/data/type"
STRIPS = os.path.join(HERE, "strips")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"

BRIEF = ["DM Sans", "Manrope", "Plus Jakarta Sans", "Figtree", "Outfit", "Sora", "Urbanist", "Lexend", "Albert Sans",
         "Red Hat Display", "Inter Tight", "Work Sans", "Hanken Grotesk", "Onest", "Instrument Sans", "Be Vietnam Pro",
         "Poppins", "Montserrat", "Rethink Sans", "Schibsted Grotesk", "Golos Text", "Mona Sans"]
EXTRA = ["Hubot Sans", "Inter", "Karla", "Mukta", "Jost", "Kumbh Sans", "Readex Pro", "Lexend Deca", "Questrial", "Mulish",
         "Nunito Sans", "Spline Sans", "Gantari", "Geologica", "Wix Madefor Display", "Wix Madefor Text", "Space Grotesk",
         "Epilogue", "Public Sans", "Rubik", "Commissioner", "Geist", "Gabarito", "Afacad", "Funnel Sans", "Host Grotesk",
         "Reddit Sans", "Bricolage Grotesque", "Archivo", "Raleway", "Red Hat Text", "Sen", "Familjen Grotesk",
         "Libre Franklin", "League Spartan", "Google Sans", "Google Sans Flex", "Zalando Sans", "Parkinsans", "SUSE",
         "Radio Canada Big", "Encode Sans", "Lato", "Open Sans", "Roboto", "Nunito", "Didact Gothic", "Gothic A1", "Heebo",
         "Assistant", "Alexandria", "Noto Sans", "IBM Plex Sans", "Source Sans 3", "Barlow", "Chivo", "Overpass", "Cabin",
         "Maven Pro", "Varela", "Prompt", "Kanit", "Sarabun", "Mada", "Kantumruy Pro", "Hind", "Arimo", "Tenor Sans"]
LOADED_ON_CELESTE = {"DM Sans": "400/500/600/700 (opsz pinned at 9)", "Figtree": "700/800 only", "Mukta": "300/400/500/700",
                     "Karla": "400/700", "Jost": "400/500/700"}


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40).read()


def css_for(meta, fam, opsz=False):
    x = meta[fam]
    axes = {a["tag"]: a for a in x.get("axes", [])}
    if "wght" in axes:
        tags, rng = [], []
        if opsz and "opsz" in axes:
            tags.append("opsz"); rng.append("%g..%g" % (axes["opsz"]["min"], axes["opsz"]["max"]))
        if "wdth" in axes:
            tags.append("wdth"); rng.append("%g..%g" % (axes["wdth"]["min"], axes["wdth"]["max"]))
        tags.append("wght"); rng.append("%g..%g" % (axes["wght"]["min"], axes["wght"]["max"]))
        q = "%s:%s@%s" % (fam, ",".join(tags), ",".join(rng))
        variable = True
    else:
        ws = sorted(int(k) for k in x["fonts"] if k.isdigit())
        q = "%s:wght@%s" % (fam, ";".join(str(w) for w in ws if 300 <= w <= 800))
        variable = False
    url = "https://fonts.googleapis.com/css2?family=" + urllib.parse.quote(q, safe=":,@;.") + "&display=block"
    return url, variable, axes


def latin_faces(css, alias):
    out = []
    for sub, body in re.findall(r"/\* ([\w-]+) \*/\s*@font-face \{(.*?)\}", css, re.S):
        if sub != "latin":
            continue
        body = re.sub(r"font-family: '[^']+';", "font-family: '%s';" % alias, body)
        out.append("@font-face {%s}" % body)
    return out


async def main():
    os.makedirs(STRIPS, exist_ok=True)
    meta = {x["family"]: x for x in json.load(open(os.path.join(HERE, "gf_meta.json"), encoding="utf-8"))}
    specs = json.load(open(os.path.join(D, "tc_specs.json"), encoding="utf-8"))
    run = []
    for s in specs:
        base = {k: s[k] for k in ("text", "fs", "fw", "ffs", "fvn", "kern")}
        run.append(dict(base, id=s["id"], ls=s["ls"]))
        run.append(dict(base, id=s["id"] + "_0", ls="0px"))
        if re.search(r"\d", s["text"]):
            for suf, fvn in (("_t", "tabular-nums"), ("_p", "proportional-nums")):
                run.append(dict(base, id=s["id"] + suf, ls=s["ls"], fvn=fvn))
                run.append(dict(base, id=s["id"] + suf + "0", ls="0px", fvn=fvn))
    cands, faces = [], []
    for fam in BRIEF + EXTRA:
        if fam not in meta:
            cands.append({"name": fam, "error": "not on Google Fonts"}); continue
        variants = [(fam, False)]
        if fam == "DM Sans":
            variants = [("DM Sans", False), ("DM Sans (opsz auto)", True)]
        for name, opsz in variants:
            url, variable, axes = css_for(meta, fam, opsz)
            alias = "C_" + re.sub(r"\W", "", name)
            try:
                css = fetch(url).decode("utf-8")
                ff = latin_faces(css, alias)
                if not ff:
                    raise RuntimeError("no latin face")
                faces += ff
                srcs = re.findall(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", "\n".join(ff))
                cands.append({"name": name, "family": fam, "alias": alias, "css_url": url, "variable": variable,
                              "axes": {k: [v["min"], v.get("defaultValue"), v["max"]] for k, v in axes.items()},
                              "src": srcs, "faces_css": ff, "loaded_on_celeste": LOADED_ON_CELESTE.get(fam)})
            except Exception as e:
                cands.append({"name": name, "family": fam, "error": str(e)[:200]})
    html = "<!doctype html><html><head><meta charset=utf-8><style>%s\nbody{margin:0;background:#fff}</style></head><body></body></html>" % "\n".join(faces)
    open(os.path.join(HERE, "candidates.html"), "w", encoding="utf-8").write(html)
    print(len([c for c in cands if "alias" in c]), "candidates with faces;", [c["name"] for c in cands if "error" in c])

    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1, user_agent=UA)
        pg = await ctx.new_page()
        await pg.set_content(html, wait_until="load")
        for c in cands:
            if "alias" not in c:
                continue
            rng = c["axes"].get("wght")
            nominal = [400, 700]
            if rng:
                sweep = [w for w in (300, 350, 375, 425, 450, 500, 550, 600, 625, 650, 675, 725, 750, 800) if rng[0] <= w <= rng[2]]
            else:
                avail = sorted(int(k) for k in meta[c["family"]]["fonts"] if k.isdigit())
                sweep = [w for w in avail if w in (300, 500, 600, 800)]
                c["static_weights"] = avail
            try:
                m = await pg.evaluate(METRICS_JS, [c["alias"], nominal, run, GLYPHS, REF, PANGRAM, {"strip": True, "precise": True}])
                for w, data in m.pop("strips").items():
                    open(os.path.join(STRIPS, "%s_%s.png" % (c["alias"], w)), "wb").write(base64.b64decode(data.split(",", 1)[1]))
                sw = await pg.evaluate(METRICS_JS, [c["alias"], sweep, [], GLYPHS, REF, PANGRAM, {"strip": False, "precise": False}]) if sweep else {"weights": {}}
                c["metrics"] = m
                c["sweep"] = {w: {"ink": v["ink"], "check": v["check"], "avgAdvanceRef": v["avgAdvanceRef"]} for w, v in sw["weights"].items()}
                print("%-28s ok  check400=%s check700=%s xh=%.3f" % (c["name"], m["weights"]["400"]["check"], m["weights"]["700"]["check"], m["weights"]["400"]["px1000"]["x"]["top"]))
            except Exception as e:
                c["error"] = str(e)[:300]
                print(c["name"], "ERR", c["error"])
        await b.close()
    json.dump(cands, open(os.path.join(D, "cand_metrics.json"), "w", encoding="utf-8"), ensure_ascii=False)

asyncio.run(main())
