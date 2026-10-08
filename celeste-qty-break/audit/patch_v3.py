"""Merge the audit fixes into theme/snippets/clx-pack.next.liquid (the working copy).

Each edit is an exact (old, new) replacement that must match exactly ONCE, so a stale edit fails loudly
instead of silently doing nothing. Run from anywhere:  python audit/patch_v3.py [--only BATCH]
Batches: tiers, popup, tiles, buy (this file); type / behaviour are applied by later scripts.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "theme", "snippets", "clx-pack.next.liquid")

E = []          # (batch, id, old, new)
def edit(batch, eid, old, new):
    E.append((batch, eid, old, new))

# =============================================================================================== tiers
edit("tiers", "T-02 block gap 20px",
"""  .clx-pk { container: clxpk / inline-size; margin: 16px 0 0; color: var(--clx-ink); }""",
"""  .clx-pk { container: clxpk / inline-size; margin: 20px 0 0; color: var(--clx-ink); }   /* TC --pdp-ui-gap: 20px */""")

edit("tiers", "T-01 selected sub-line inherits bold",
"""  .clx-pk__tier small { font-size: 13px; color: var(--clx-sub); text-align: center; line-height: 15px; font-weight: 400; }""",
"""  .clx-pk__tier small { font-size: 13px; color: var(--clx-sub); text-align: center; line-height: 15px; font-weight: inherit; }   /* TC sets no weight: 700 when selected */""")

edit("tiers", "T-10 translate=no on Singles",
"""      <label class="clx-pk__tier" for="clx-pk-t1-{{ pk_sid }}">""",
"""      <label class="clx-pk__tier" for="clx-pk-t1-{{ pk_sid }}" translate="no">""")

# =============================================================================================== shared button case
edit("popup", "F01/B-06 capitalize survives the button reset",
"""  .clx-pk button, .clx-pk-sheet button { font-family: inherit; letter-spacing: normal; text-transform: none; }""",
"""  .clx-pk button, .clx-pk-sheet button { font-family: inherit; letter-spacing: normal; text-transform: none; }
  /* TC's two CTAs are text-transform: capitalize ("Select A Size", "Add To Bundle"); the reset above out-ranks a bare class */
  .clx-pk .clx-pk__atc, .clx-pk-sheet .clx-pk-sheet__confirm { text-transform: capitalize; }
  /* TC: a, button { -webkit-tap-highlight-color: transparent } (its preset tiles and swatches are labels and keep the default) */
  .clx-pk__tile-edit, .clx-pk__plus, .clx-pk__more, .clx-pk__toggle, .clx-pk__tile-btn.is-custom, .clx-pk__dc-btn, .clx-pk__atc, .clx-pk__bundle-cta { -webkit-tap-highlight-color: transparent; }""")

# =============================================================================================== popup
edit("popup", "F02 CTA 56px",
"""    background: var(--clx-ink); color: #fff; font-size: 16px; font-weight: 700; line-height: 1.2; text-transform: capitalize; cursor: pointer;""",
"""    background: var(--clx-ink); color: #fff; font-size: 16px; font-weight: 700; line-height: 24px; text-transform: capitalize; cursor: pointer;""")

edit("popup", "F04 label->buttons 16px",
"""  .clx-pk-sheet__opt-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }""",
"""  .clx-pk-sheet__opt-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }   /* TC --pdp-variant-selector-gap */""")

edit("popup", "F06 label tracking",
"""  .clx-pk-sheet__opt-label, .clx-pk-sheet__colorhead { font-size: 14px; line-height: 1.4; font-weight: 400; color: var(--clx-muted); }""",
"""  .clx-pk-sheet__opt-label, .clx-pk-sheet__colorhead { font-size: 14px; line-height: 1.4; font-weight: 400; letter-spacing: .03em; color: var(--clx-muted); }""")

edit("popup", "F05 Size Guide link box",
"""  .clx-pk-sheet__guide { padding: 0; border: 0; background: none; color: var(--clx-ink); font-size: 14px; text-decoration: underline; cursor: pointer; }""",
"""  .clx-pk-sheet__guide { position: relative; top: 1px; padding: 0; border: 0; background: none; color: var(--clx-ink); font-size: 14px; line-height: 1; white-space: nowrap; text-decoration: underline; cursor: pointer; }""")

edit("popup", "F08/F09/F10/F11/F12 gallery: 2.25-up swiper, overlay progress, desktop arrows, hover zoom, skeleton",
"""  .clx-pk-sheet__strip {
    display: flex; gap: 2px; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none;
    height: 206px; background: #fff;
  }
  .clx-pk-sheet__strip::-webkit-scrollbar { display: none; }
  .clx-pk-sheet__strip img { flex: none; height: 100%; aspect-ratio: 4 / 5; object-fit: cover; scroll-snap-align: start; background: var(--clx-img-3); }
  @media (min-width: 768px) { .clx-pk-sheet__strip { height: 280px; } .clx-pk-sheet__strip img { border-radius: 8px; } }
  .clx-pk-sheet__progress { height: 4px; background: rgba(12,10,9,.12); }
  .clx-pk-sheet__progress pk-t { display: block; height: 100%; width: 0; background: var(--clx-ink); transition: width .15s linear; }""",
"""  /* TC's swiper: 2.25 slides per view, 4:5, spaceBetween 4 (phone) / 8 (desktop) */
  .clx-pk-sheet__strip {
    display: flex; gap: 4px; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none; background: #fff;
  }
  .clx-pk-sheet__strip::-webkit-scrollbar { display: none; }
  .clx-pk-sheet__slide {
    position: relative; flex: none; display: block; width: calc((100% - 5px) / 2.25); aspect-ratio: 4 / 5; overflow: hidden;
    scroll-snap-align: start;
    /* TC's .skeleton-image shimmer under each photo, on a #dbdbdb ground */
    background: #dbdbdb linear-gradient(90deg, #e0e0e0 25%, #f5f5f5 50%, #e0e0e0 75%) 0 0 / 200% 100%;
    animation: clx-shimmer 1.5s linear infinite;
  }
  .clx-pk-sheet__slide.is-loaded { animation: none; background: #dbdbdb; }
  @keyframes clx-shimmer { from { background-position: 200% 0; } to { background-position: -200% 0; } }
  .clx-pk-sheet__slide img {
    display: block; width: 100%; height: 100%; object-fit: cover;
    transform-origin: var(--zx, 50%) var(--zy, 50%); transition: transform .1s ease-out;
  }
  @media (min-width: 768px) {
    .clx-pk-sheet__strip { gap: 8px; }
    .clx-pk-sheet__slide { width: calc((100% - 10px) / 2.25); border-radius: 8px; }
  }
  /* TC: .zoomable-container.zoomed .zoomable-img { transform: scale(3) }, following the pointer, desktop only */
  @media (min-width: 768px) and (hover: hover) {
    .clx-pk-sheet__slide { cursor: zoom-in; }
    .clx-pk-sheet__slide.is-zoomed img { transform: scale(3); }
  }
  /* TC's swiper progress bar: over the photos' bottom 4px, (index + 1) / N, phones only */
  .clx-pk-sheet__progress { position: absolute; left: 0; right: 0; bottom: 0; z-index: 1; height: 4px; background: #dbdbdb; pointer-events: none; }
  .clx-pk-sheet__progress pk-t { display: block; height: 100%; width: 0; background: #000; transition: width .3s; }
  @media (min-width: 500px) { .clx-pk-sheet__progress { display: none; } }
  /* TC's .liquid-pdp__gallery-arrows: 20x60 pills, 8px in, centred on the photos; hidden at 500px and below */
  .clx-pk-sheet__arrows {
    position: absolute; top: 0; bottom: 0; left: 0; right: 0; z-index: 2; height: 60px; margin: auto;
    display: flex; justify-content: space-between; padding: 0 8px; pointer-events: none;
  }
  .clx-pk-sheet__arrow {
    pointer-events: auto; display: flex; align-items: center; justify-content: center; width: 20px; height: 100%; padding: 1px 6px;
    border: 1px solid #dbdbdb; border-radius: 6px; background: rgba(255,255,255,.6); color: #000; cursor: pointer;
  }
  .clx-pk-sheet__arrow svg { display: block; width: 6px; height: 11px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
  @media (max-width: 500px) { .clx-pk-sheet__arrows { display: none; } }""")

edit("popup", "F10 arrows markup",
"""          <div class="clx-pk-sheet__strip" data-pk-strip></div>""",
"""          <div class="clx-pk-sheet__strip" data-pk-strip></div>
          <div class="clx-pk-sheet__arrows">
            <button type="button" class="clx-pk-sheet__arrow" data-pk-arrow="-1" aria-label="Previous image"><svg viewBox="0 0 8 14" aria-hidden="true"><path d="M7 1L1 7l6 6"/></svg></button>
            <button type="button" class="clx-pk-sheet__arrow" data-pk-arrow="1" aria-label="Next image"><svg viewBox="0 0 8 14" aria-hidden="true"><path d="M1 1l6 6-6 6"/></svg></button>
          </div>""")

edit("popup", "F14 close icon",
"""<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M2 2l10 10M12 2L2 12"/></svg></button>""",
"""<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 4l16 16M20 4L4 20"/></svg></button>""")

edit("popup", "F15 CTA arrow glyph",
"""<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9c4-4 10-4 13 1 1.6 2.6 1.4 5.2-.4 7.2"/><path d="M12.6 15.2l3 2.6 2.8-3"/></svg>""",
"""<svg viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3Q14 3 14 14"/><path d="M11 11l3 3.5 3-3.5"/></svg>""")

edit("popup", "F17 slot text padding",
"""    width: 100%; padding: 0 2px 4px; overflow: hidden; font-size: 12px; font-weight: 700; line-height: 1; color: #000; text-align: center;""",
"""    width: 100%; padding: 0 0 4px; overflow: hidden; font-size: 12px; font-weight: 700; line-height: 1; color: #000; text-align: center;""")

edit("popup", "F18 slot framing centred",
"""    position: relative; z-index: 0; display: block; width: 100%; aspect-ratio: 4 / 5; object-fit: cover; object-position: 50% 40%; pointer-events: none;""",
"""    position: relative; z-index: 0; display: block; width: 100%; aspect-ratio: 4 / 5; object-fit: cover; object-position: 50% 50%; pointer-events: none;""")

edit("popup", "F20 desktop slot grid: TC's one-row 6-Pack / 5-col 3-Pack",
"""  @container clxslots (min-width: 581px) { .clx-pk__slots[data-count="3"] { grid-template-columns: repeat(5, 1fr); --colw: calc((100cqw - 32px) / 5); } }""",
"""  @container clxslots (min-width: 581px) { .clx-pk__slots[data-count="3"] { grid-template-columns: repeat(5, 1fr); --colw: calc((100cqw - 32px) / 5); } }
  /* TC's desktop look (its column is 588px, so its own >=581px rules fire): 6-Pack = one row of six, 3-Pack = 5 columns.
     Celeste's desktop column is ~450px, under that threshold, so key the same layout on the viewport instead. */
  @media screen and (min-width: 768px) {
    .clx-pk__slots { grid-template-columns: repeat(6, 1fr); --colw: calc((100cqw - 40px) / 6); }
    .clx-pk__slots[data-count="3"] { grid-template-columns: repeat(5, 1fr); --colw: calc((100cqw - 32px) / 5); }
    .clx-pk__slots .clx-pk__slot-text { font-size: 11px; }
    .clx-pk__slots .clx-pk__slot-text > pk-t:first-child { text-wrap: balance; }
  }""")

# =============================================================================================== tiles
edit("tiles", "T-05 +N More link",
"""  .clx-pk__toggle { margin-left: 2px; color: var(--clx-ink); font-weight: 700; text-decoration: underline; cursor: pointer; }""",
"""  /* TC: #toggle-colors { text-decoration: underline; color: #0c0a09; font-weight: 600 } - no margin; the theme's
     a { text-underline-offset: .2em } would otherwise drop the underline 2.8px lower */
  .clx-pk__toggle { color: var(--clx-ink); font-weight: 700; text-decoration: underline; text-underline-offset: auto; cursor: pointer; }""")

edit("tiles", "T-04 Customize glyph css",
"""  .clx-pk__tile-edit svg { width: 11px; height: 11px; flex: none; }""",
"""  .clx-pk__tile-edit-icon { font-size: 14px; line-height: 1; flex: none; }   /* TC: U+270E text glyph, 14px */""")
edit("tiles", "T-04 Customize glyph hidden <=389",
"""  @media (max-width: 389px) { .clx-pk__tile-edit svg { display: none; } }
  @container clxpk (max-width: 330px) { .clx-pk__tile-edit { font-size: 11px; padding: 5px 2px; } .clx-pk__tile-edit svg { display: none; } }""",
"""  @media (max-width: 389px) { .clx-pk__tile-edit-icon { display: none; } }
  @container clxpk (max-width: 330px) { .clx-pk__tile-edit { font-size: 11px; padding: 5px 2px; } .clx-pk__tile-edit-icon { display: none; } }""")

edit("tiles", "T-07/T-08 Custom Pack ground + label",
"""  .clx-pk__tile-btn.is-custom { background: #f2f2f2; }""",
"""  /* TC's custom-pack image ground, measured from its corners (#e1e1e0 left, #d7d7d7 right) */
  .clx-pk__tile-btn.is-custom { background: linear-gradient(90deg, #e1e1e0, #d7d7d7); container-type: inline-size; }""")
edit("tiles", "T-08 Custom Pack label scales with the tile",
"""  .clx-pk__custom-label { font-size: 9px; font-weight: 400; color: #2b2b2b; white-space: nowrap; }""",
"""  /* TC's label is baked into its image: bold, near-black, ~58% of the tile width, centred at 86% height */
  .clx-pk__custom-label { font-size: 10cqw; font-weight: 700; line-height: 1; color: var(--clx-ink); white-space: nowrap; }
  .clx-pk__custom-brand { font-size: 5.5cqw; }""")

edit("tiles", "T-02 single pack photo per tile",
"""  .clx-pk__tile-media img { flex: 1 1 0; min-width: 0; width: 100%; height: 100%; object-fit: cover; object-position: 50% 58%; display: block; background: var(--clx-img); }""",
"""  .clx-pk__tile-media img { flex: 1 1 0; min-width: 0; width: 100%; height: 100%; object-fit: cover; object-position: 50% 58%; display: block; background: var(--clx-img); }
  .clx-pk__tile-media.is-pack img { object-position: 50% 50%; }   /* TC: one pack photo, cover, centred */
  .clx-pk__tile-btn.is-custom.has-img .clx-pk__custom-art { display: none; }
  .clx-pk__tile-btn.is-custom.has-img img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }""")

edit("tiles", "T-06 Top Seller pill 15px keyed on the column",
"""  @media screen and (min-width: 1200px) { .clx-pk__badge { font-size: 15px; } }""",
"""  /* TC reaches 15px only on its 139px desktop tiles; Celeste's desktop tile is ~105px, so key it on the column */
  @container clxpk (min-width: 560px) { .clx-pk__badge { font-size: 15px; } }""")

# =============================================================================================== buy
edit("buy", "B-05/B-07 total 400 with a code row; Singles price left",
"""  .clx-pk__pi { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-left: auto; min-height: 25.2px; font-size: 17px; line-height: 1.4; font-weight: 700; color: var(--clx-ink); }
  .clx-pk__pi s { font-weight: 400; font-size: 17px; color: var(--clx-slate); }
  .clx-pk__pi.is-code-on { font-weight: 400; }""",
"""  .clx-pk__pi { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; min-height: 25.2px; font-size: 17px; line-height: 1.4; font-weight: 700; color: var(--clx-ink); }
  .clx-pk__pi s { font-weight: 400; font-size: 17px; color: var(--clx-slate); }
  /* TC authored: .pdp-product-price-wrapper--manual-discount-active .pdp-product-price-inner { font-weight: 400 } */
  .clx-pk__pd:has(.clx-pk__dc) .clx-pk__pi { font-weight: 400; }""")

edit("buy", "B-08 code row: the button gives way before the offer wraps",
"""  .clx-pk__dc-details { flex: 1 1 auto; min-width: 0; }""",
"""  /* TC fits "$80 20% OFF with FALLSALE" + a 140px button on one line in its 370px phone column. Celeste's column is
     358px and "$79.84" is wider than "$80", so let the button give up to 36px first (shrink 1 vs .01) and only
     then wrap the offer - TC itself wraps at 375. */
  .clx-pk__dc-details { flex: 1 .01 auto; min-width: 0; }""")
edit("buy", "B-08 code button flexible",
"""    flex: 0 0 140px; width: 140px; min-width: 0; margin-top: 4px; padding: 6px 12px;""",
"""    flex: 0 1 140px; width: 140px; min-width: 104px; margin-top: 4px; padding: 6px 12px;""")

edit("buy", "B-15 spinner margin",
"""  .clx-pk__dc-btn.is-loading::after { content: ""; width: 1rem; height: 1rem; border: 2px solid; border-inline-end-color: transparent; border-radius: 50%; animation: clx-spin .8s linear infinite; }""",
"""  .clx-pk__dc-btn.is-loading::after { content: ""; width: 1rem; height: 1rem; margin-inline-start: .2rem; border: 2px solid currentColor; border-inline-end-color: transparent; border-radius: 50%; animation: clx-spin .8s linear infinite; }""")

edit("buy", "B-11 delivery row metrics",
"""  .clx-pk__ship-text { display: flex; align-items: center; justify-content: center; font-size: 14px; line-height: 1.4; color: var(--clx-ink); }
  .clx-pk__ship-text svg { width: 26px; min-width: 26px; height: auto; margin-right: 8px; }
  .clx-pk__ship-date { font-weight: 700; }""",
"""  .clx-pk__ship-text { display: flex; align-items: center; justify-content: center; font-size: 14px; line-height: 1.5; color: var(--clx-ink); }
  .clx-pk__ship-text svg { width: 26px; min-width: 20px; height: 26px; margin-right: 8px; }   /* TC: square icon in a 26px box */
  .clx-pk__ship-text > pk-t > pk-t:first-child { margin-right: 2px; }                          /* TC: "Arrives" carries margin-right 2px */
  .clx-pk__ship-date { font-weight: 700; white-space: nowrap; }""")

edit("buy", "B-04 ships-free badge hidden below the threshold (TC)",
"""  .clx-pk__ship-free[data-state="add"] { color: #000; }""",
"""  /* TC keeps the badge in place but invisible below its threshold (expected-shipping__ships-free--hidden) */
  .clx-pk__ship-free { transition: opacity .3s ease-in-out; }
  .clx-pk__ship-free.is-hidden { opacity: 0; animation: none; pointer-events: none; }""")
edit("buy", "B-04 badge markup",
"""    <pk-t class="clx-pk__ship-free" data-pk-shipfree data-state="add"></pk-t>""",
"""    <pk-t class="clx-pk__ship-free is-hidden" data-pk-shipfree data-state="" aria-hidden="true"></pk-t>""")

edit("buy", "B-11 truck icon: square box truck with speed lines (own artwork)",
"""      <svg viewBox="0 0 26 18" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" aria-hidden="true"><path d="M1.5 3.2h13v9.6h-13z"/><path d="M14.5 6.4h5.2l3.6 3.6v2.8h-8.8z"/><circle cx="6" cy="14.6" r="1.9" fill="#fff"/><circle cx="19" cy="14.6" r="1.9" fill="#fff"/></svg>""",
"""      <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7.5 7.5h10v9.5"/><path d="M7.5 7.5v2"/><path d="M17.5 10.5h3.4l3 3.3v3.7h-2"/><path d="M17.5 17.5h-6.2"/><path d="M8.6 17.5H7.5v-1.4"/><circle cx="10" cy="18.3" r="1.6"/><circle cx="20.4" cy="18.3" r="1.6"/><path d="M1.5 10.5h4"/><path d="M2.5 13h3"/><path d="M3.5 15.5h2"/></svg>""")

def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    src = open(F, encoding="utf-8").read()
    applied = 0
    for batch, eid, old, new in E:
        if only and batch != only:
            continue
        n = src.count(old)
        if n != 1:
            if src.count(new) == 1:
                print("  skip (already applied)  [%s] %s" % (batch, eid)); continue
            raise SystemExit("FAIL [%s] %s: old text found %d times" % (batch, eid, n))
        src = src.replace(old, new); applied += 1
        print("  ok   [%s] %s" % (batch, eid))
    open(F, "w", encoding="utf-8", newline="").write(src)
    print("%d edit(s) applied -> %s (%d bytes)" % (applied, os.path.relpath(F, ROOT), len(src.encode("utf-8"))))

if __name__ == "__main__":
    main()
