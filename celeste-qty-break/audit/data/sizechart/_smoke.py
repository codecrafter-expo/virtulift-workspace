"""First-look smoke test for snippets/clx-pack-sizechart.liquid on the dev theme."""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request)
import asyncio, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import harness as H  # noqa: E402

SITE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "pk"


async def main():
    async with H.session() as s:
        for vp in ("d", "m"):
            pg = await s.open(SITE, vp)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            out = await pg.evaluate("""() => {
              const sid = (document.querySelector('[data-clx-pk]') || {}).dataset
                ? document.querySelector('[data-clx-pk]').dataset.sectionId : null;
              const root = document.querySelector('.clx-sc');
              const api = window.ClxPackSizeChart && sid ? window.ClxPackSizeChart[sid] : null;
              const link = document.querySelector('.pdp-size-chart-link');
              const strip = document.querySelector('[id^="bsc-size-measure-"]');
              const secs = root ? [...root.querySelectorAll('[data-clx-sc-sec]')].map(e => ({k: e.dataset.clxScSec, hidden: e.hidden})) : null;
              const tb = root ? [...root.querySelectorAll('[data-clx-sc-table] tbody')].map(t => ({
                  table: t.closest('table').dataset.clxScTable, len: t.dataset.length,
                  rows: [...t.rows].map(r => r.dataset.size)})) : null;
              return {sid, hasRoot: !!root, inBody: root ? root.parentElement === document.body : null,
                      api: !!api, state: api ? api.state() : null, cfg: api ? api.config() : null,
                      secs, tb,
                      link: link ? {text: link.textContent.trim(), open: link.getAttribute('data-clx-sc-open'),
                                    legacy: link.getAttribute('data-size-chart-open')} : null,
                      strip: strip ? {text: strip.innerText.replace(/\\s+/g,' ').trim(), legacy: strip.getAttribute('data-size-chart-open'),
                                      mine: strip.getAttribute('data-clx-sc-mine'), hidden: strip.hidden} : null,
                      pills: root ? [...root.querySelectorAll('[data-clx-sc-length]')].map(b => b.textContent.trim() + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')) : null};
            }""")
            print("=== %s %s" % (SITE, vp))
            print(json.dumps(out, indent=1, ensure_ascii=False)[:4500])
            print("pageerrors:", errs[:4])


asyncio.run(main())
