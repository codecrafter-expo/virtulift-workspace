"""Pull TC's authored gallery CSS (same-origin sheets) + computed styles of the paired slide, the
MODEL_INFO overlay caption and the progress bar, on one mobile load of the Short single (it carries
MODEL_INFO alts)."""
import asyncio, json, sys
from gal import *
from act import Run, NOSMOOTH

RULES_JS = r"""(pat) => { const re = new RegExp(pat); const out = []; const seen = new Set();
  const walk = (rules, media) => { for (const r of rules) {
      if (r.cssRules && (r.media || r.conditionText)) { walk(r.cssRules, (r.media && r.media.mediaText) || r.conditionText); continue; }
      if (r.selectorText && re.test(r.selectorText)) { const t = (media ? '@media ' + media + ' { ' : '') + r.cssText + (media ? ' }' : ''); if (!seen.has(t)) { seen.add(t); out.push(t); } } } };
  for (const sh of document.styleSheets) { let rules; try { rules = sh.cssRules; } catch (e) { continue; } if (rules) walk(rules, null); }
  return out; }"""

COMP_JS = r"""() => { const g = [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack'));
  const pick = (el, props) => { if (!el) return null; const s = getComputedStyle(el); const r = el.getBoundingClientRect(); const o = {rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]}; for (const p of props) o[p] = s[p]; return o; };
  const P = ['display', 'gridTemplateColumns', 'gap', 'position', 'top', 'bottom', 'left', 'right', 'padding', 'margin', 'fontFamily', 'fontSize', 'fontWeight', 'lineHeight', 'letterSpacing', 'color', 'backgroundColor', 'borderRadius', 'textTransform', 'textAlign', 'zIndex', 'opacity', 'width', 'height', 'objectFit', 'aspectRatio', 'transition', 'animation'];
  const ov = document.querySelector('.gallery-image-text-overlay');
  return {paired: pick(g.querySelector('.liquid-pdp__gallery-paired-items'), P), pairedItem: pick(g.querySelector('.liquid-pdp__gallery-paired-item'), P),
          overlay: pick(ov, P), overlayText: ov ? ov.innerText : null, overlayParent: ov ? ov.parentElement.className : null,
          pag: pick(g.querySelector('.swiper-pagination'), P), fill: pick(g.querySelector('.swiper-pagination-progressbar-fill'), P),
          skeleton: pick(g.querySelector('.skeleton-image'), P), main: pick(document.querySelector('.liquid-pdp__gallery-main'), P), wrapper: pick(g.querySelector('.js-swiper .swiper-wrapper'), P),
          gallerySection: pick(document.querySelector('.liquid-pdp__gallery'), P)}; }"""


async def main(url):
    run = Run("g09", "m")
    async with H.session() as s:
        pg = await gopen(s, url, "m")
        await pg.evaluate(NOSMOOTH)
        await run.snap(pg, "load", "Short single (MODEL_INFO alts)")
        # move to the slide carrying the overlay so its computed style is live
        await pg.evaluate("() => { const g = [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')); g.swiper.slideToLoop(1, 0); }")
        await pg.wait_for_timeout(600)
        comp = await pg.evaluate(COMP_JS)
        rules = await pg.evaluate(RULES_JS, r"gallery|paired|thumb-active|video-thumb-play|skeleton-image|zoomable|zoomed|swiper-pagination-progressbar|swiper-button-(prev|next)|js-carousel-video")
        run.log.append({"step": "computed", "comp": comp})
        run.log.append({"step": "rules", "rules": rules})
        await run.gshot(pg, "overlay_slide")
        print(json.dumps(comp, indent=0)[:4000])
        print("rules:", len(rules))
        run.save("g09_css_m")
        with open(os.path.join(DATA, "tc_gallery_css_rules.css"), "w", encoding="utf-8") as f:
            f.write("/* TC authored CSS rules matching gallery selectors, read from document.styleSheets on %s (mobile 390). Analysis only. */\n" % url)
            f.write("\n".join(rules))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
