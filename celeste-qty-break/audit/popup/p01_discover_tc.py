"""Discovery: TC 3-Pack at 390 - t-custom-pack markup before/after Customize, the popup, and TC's
authored CSS for every custom-pack / popup class. Read-only; no add to cart."""
import asyncio, json, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import harness as H

OUT = os.path.join(H.ROOT, "data", "popup")


async def main():
    async with H.session() as s:
        pg = await s.open("tc3", "m")
        info = await pg.evaluate("""() => {
          const q = s => document.querySelector(s);
          const tcp = q('t-custom-pack');
          const pc = q('product-colors');
          const out = {};
          out.tcp_exists = !!tcp;
          out.tcp_html = tcp ? tcp.outerHTML.slice(0, 6000) : null;
          out.tcp_len = tcp ? tcp.outerHTML.length : 0;
          out.pc_html = pc ? pc.outerHTML.slice(0, 5000) : null;
          // all buttons with "Customize"
          out.customize = [...document.querySelectorAll('button, a, [role=button]')].filter(b => /customi[sz]e/i.test(b.textContent||'')).map(b => ({tag: b.tagName, cls: b.className, txt: b.textContent.trim().slice(0,40), html: b.outerHTML.slice(0,400)}));
          // custom elements on the page
          const tags = new Set(); document.querySelectorAll('*').forEach(e => { if (e.tagName.includes('-')) tags.add(e.tagName.toLowerCase()); });
          out.custom_tags = [...tags];
          // size picker candidates
          out.size_inputs = [...document.querySelectorAll('input[type=radio]')].filter(i => /^(XS|S|M|L|XL|2XL|XXL|3XL)$/i.test(i.value)).map(i => ({name: i.name, value: i.value, id: i.id, cls: i.className, label: (i.labels && i.labels[0] ? i.labels[0].className : null)})).slice(0, 20);
          out.stylesheets = [...document.styleSheets].map(ss => ss.href).filter(Boolean);
          return out;
        }""")
        H.dump(info, "popup/p01_tc3_m_initial")
        print("custom tags:", info["custom_tags"])
        print("tcp exists:", info["tcp_exists"], info["tcp_len"])
        print("customize:", json.dumps(info["customize"], indent=1)[:2500])
        print("size inputs:", json.dumps(info["size_inputs"], indent=1)[:1500])
        print("sheets:", len(info["stylesheets"]))
        for h in info["stylesheets"]:
            print("  ", h[:160])

        # authored CSS: fetch every stylesheet in-page, keep rules that name custom-pack/popup classes
        css = await pg.evaluate("""async () => {
          const hrefs = [...document.styleSheets].map(ss => ss.href).filter(Boolean);
          const res = {};
          for (const h of hrefs) {
            try { const r = await fetch(h); res[h] = await r.text(); } catch (e) { res[h] = 'ERR ' + e; }
          }
          // inline <style> too
          res['__inline__'] = [...document.querySelectorAll('style')].map(s => s.textContent).join('\\n/* ---- */\\n');
          return res;
        }""")
        os.makedirs(OUT, exist_ok=True)
        tot = 0
        with open(os.path.join(OUT, "tc_all_css_index.txt"), "w", encoding="utf-8") as f:
            for h, t in css.items():
                f.write("%8d  %s\n" % (len(t), h)); tot += len(t)
        # save raw css (measurement only, kept under data/popup for grep)
        with open(os.path.join(OUT, "tc_all_css.raw.css"), "w", encoding="utf-8") as f:
            for h, t in css.items():
                f.write("\n\n/* ======== %s ======== */\n" % h)
                f.write(t)
        print("css bytes", tot)
        await H.page_shot(pg, "popup/_disc_tc3_m_top")

asyncio.run(main())
