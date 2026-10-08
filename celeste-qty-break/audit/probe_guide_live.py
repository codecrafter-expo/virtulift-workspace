# Read-only: what the pack page's own Size Guide / Compare popups render on LIVE.
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H

async def main():
    out = {}
    async with H.session() as s:
        pg = await s.open("pk_live", "d")
        await H.sweep(pg); await pg.wait_for_timeout(1200)
        out["theme"] = await pg.evaluate("() => ({id: Shopify.theme.id, role: Shopify.theme.role})")
        out["guide"] = await pg.evaluate(r"""async () => {
          const r = {};
          const opener = [...document.querySelectorAll('[data-pkm-open]')]
            .map(b => ({open: b.dataset.pkmOpen, txt: (b.innerText||'').trim().slice(0,40), vis: !!b.offsetParent}));
          r.openers = opener;
          const size = document.querySelector('[data-pkm="size"]');
          const cmp  = document.querySelector('[data-pkm="compare"]');
          r.exists = {size: !!size, compare: !!cmp};
          if (size) {
            r.size_cards = [...size.querySelectorAll('.clx-pkm__card')].map(c => ({
              size: (c.querySelector('.clx-pkm__size')||{}).textContent,
              us:   (c.querySelector('.clx-pkm__us')||{}).textContent,
              vals: [...c.querySelectorAll('.clx-pkm__val')].map(v => (v.innerText||'').trim())}));
            r.len_card = [...size.querySelectorAll('.clx-pkm__len-row')].map(e => (e.innerText||'').replace(/\s+/g,' ').trim());
            r.meta = ((size.querySelector('.clx-pkm__meta')||{}).innerText||'').trim();
            // the <pk-t> cm alternates, to prove both units are seeded
            r.len_card_attrs = [...size.querySelectorAll('.clx-pkm__len-row pk-t')].map(t => ({in: t.dataset.in, cm: t.dataset.cm}));
          }
          if (cmp) r.compare_img_alt = (cmp.querySelector('img')||{}).alt;
          return r;
        }""")
        # also: does the theme's own Size Chart modal still exist / open on this page?
        out["theme_modal"] = await pg.evaluate(r"""() => {
          const m = document.querySelector('[data-size-chart-modal]');
          if (!m) return null;
          return {enable_length: m.dataset.enableLength, default_length: m.dataset.defaultLength,
                  default_country: m.dataset.defaultCountry, default_unit: m.dataset.defaultUnit,
                  aria_hidden: m.getAttribute('aria-hidden'),
                  length_controls: [...m.querySelectorAll('[data-size-chart-length-controls]')].map(e => (e.innerText||'').trim())};
        }""")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    H.dump(out, "research/pk_live_guide_probe")

asyncio.run(main())
