"""Step 1 - pull True Classic's custom-element sources (read-only) into audit/behaviour/tc-src/.
One TC page load (tc3, desktop). Never clicks anything that adds to cart."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import harness as H

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tc-src")
os.makedirs(OUT, exist_ok=True)
NAMES = ["t-custom-pack", "product-pack-selector", "product-colors", "manual-discount-code"]


async def main():
    async with H.session() as s:
        pg = await s.open("tc3", "d")
        info = await pg.evaluate("""(names) => {
          const out = {ctors: {}, tags: {}, scripts: [], inline: []};
          for (const n of names) { const c = customElements.get(n); out.ctors[n] = c ? c.toString() : null; }
          // every custom tag on the page and whether it is defined
          const seen = new Set();
          for (const el of document.querySelectorAll('*')) { const t = el.tagName.toLowerCase(); if (t.includes('-')) seen.add(t); }
          for (const t of seen) { const c = customElements.get(t); out.tags[t] = c ? (c.name || '(anon)') + ' len=' + c.toString().length : null; }
          for (const s of document.scripts) {
            if (s.src) out.scripts.push(s.src);
            else if (s.textContent && /custom-pack|pack-selector|product-colors|manual-discount|TCustomPack/i.test(s.textContent)) out.inline.push(s.textContent.slice(0, 200000));
          }
          // also performance entries (scripts loaded via import())
          out.perf = performance.getEntriesByType('resource').filter(e => /\\.js(\\?|$)/.test(e.name)).map(e => e.name);
          return out; }""", NAMES)
        for n, src in info["ctors"].items():
            if src:
                with open(os.path.join(OUT, "ctor__%s.js" % n), "w", encoding="utf-8") as f:
                    f.write(src)
        for i, t in enumerate(info["inline"]):
            with open(os.path.join(OUT, "inline_%02d.js" % i), "w", encoding="utf-8") as f:
                f.write(t)
        urls = []
        for u in info["scripts"] + info["perf"]:
            if u not in urls:
                urls.append(u)
        # fetch each script's text in-page (already-loaded assets, cached) and keep those that define the elements
        hits = []
        for u in urls:
            if not re.search(r"trueclassic|cdn\.shopify|/cdn/shop|/s/files", u):
                continue
            try:
                txt = await pg.evaluate("async (u) => { try { const r = await fetch(u); return await r.text(); } catch (e) { return ''; } }", u)
            except Exception:
                txt = ""
            keys = [k for k in ["t-custom-pack", "product-pack-selector", "product-colors", "manual-discount-code", "TCustomPack",
                                "applyMainSizeToAllSlots", "customElements.define"] if k in txt]
            if any(k in keys for k in ["t-custom-pack", "product-pack-selector", "product-colors", "manual-discount-code", "TCustomPack", "applyMainSizeToAllSlots"]):
                name = re.sub(r"[^\w.-]", "_", u.split("/")[-1].split("?")[0])[:80]
                p = os.path.join(OUT, "asset__" + name)
                with open(p, "w", encoding="utf-8") as f:
                    f.write("// source: %s\n" % u)
                    f.write(txt)
                hits.append({"url": u, "keys": keys, "len": len(txt), "file": os.path.basename(p)})
        info2 = {k: v for k, v in info.items() if k not in ("ctors", "inline")}
        info2["ctor_lengths"] = {k: (len(v) if v else None) for k, v in info["ctors"].items()}
        info2["hits"] = hits
        info2["inline_count"] = len(info["inline"])
        H.dump(info2, "behaviour/s01_tc_src_index")
        print(json.dumps({"ctor_lengths": info2["ctor_lengths"], "hits": hits, "inline": len(info["inline"]),
                          "tags": info["tags"]}, indent=1)[:6000])

asyncio.run(main())
