"""Recon: TC <product-pack-selector> DOM, neighbours and stylesheet list (one page load: tc3 @ m)."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import harness as H

OUT = os.path.join(H.ROOT, "data", "tiers")


async def main():
    async with H.session() as s:
        pg = await s.open("tc3", "m")
        await H.to(pg, "product-pack-selector")
        info = await pg.evaluate("""() => {
          const pps = document.querySelector('product-pack-selector');
          if (!pps) return {found: false};
          const chain = []; let el = pps;
          for (let i = 0; i < 6 && el; i++) { chain.push({tag: el.tagName, cls: el.className && el.className.baseVal === undefined ? el.className : '', id: el.id}); el = el.parentElement; }
          const par = pps.parentElement;
          const sibs = [...par.children].map(c => ({tag: c.tagName, cls: (c.className && c.className.baseVal === undefined) ? c.className : '', id: c.id,
                rect: (r => ({x: r.x, y: r.y, w: r.width, h: r.height}))(c.getBoundingClientRect()), text: (c.innerText || '').trim().slice(0, 60)}));
          const classes = new Set(); pps.querySelectorAll('*').forEach(n => { if (n.classList) n.classList.forEach(c => classes.add(c)); });
          const sheets = [...document.styleSheets].map(ss => { let n = -1; try { n = ss.cssRules.length; } catch (e) {} return {href: ss.href, owner: ss.ownerNode && ss.ownerNode.tagName, rules: n}; });
          return {found: true, chain, sibs, classes: [...classes], html: pps.outerHTML.slice(0, 30000), sheets,
                  attrs: [...pps.attributes].map(a => [a.name, a.value.slice(0, 200)])};
        }""")
        H.dump(info, "tiers/tc_recon_tc3_m")
        print(json.dumps({k: info[k] for k in ("found", "chain", "classes", "attrs")}, indent=1)[:6000])
        print("SIBS", json.dumps(info.get("sibs"), indent=0)[:3000])
        print("SHEETS", len(info.get("sheets", [])))
        for sh in info.get("sheets", []):
            print("  ", sh)
        await H.page_shot(pg, "tiers/_recon_tc3_m")

asyncio.run(main())
