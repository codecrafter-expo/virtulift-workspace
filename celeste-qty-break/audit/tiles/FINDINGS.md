# Tiles audit: TC `<product-colors>` vs Celeste `.clx-pk__colors`

(Saved by the lead from the agent's final reply; the agent's own write was blocked.)

**Area.** The "Color:" / "Colors:" line and its "+N More" / "Hide" toggle; the Singles swatches and "More"; the pack tiles
(Top Seller pill, Customize bar, Custom Pack tile, the black "+" bar); the expanded state after "+".

**How it was measured.** 2026-10-06, `audit/harness.py`, own headless Chromium. TC `tc1`/`tc3`/`tc6`, Celeste `us`/`sc`,
at `m` (390) and `d` (1440), spot-check `m375`; 28 page loads. TC values are live computed styles; authored rules quoted
from `liquid-pdp.css`, `compiled_assets/styles.css`, `animations.css` and `base` (`012.css`). Snippet line numbers refer to
`clx-pack.liquid` at 85,051 bytes, md5 `cd30ff7b…`. `us@390` was re-run after the scroll-lock fix: identical values.

## 1. Summary

| severity | count |
|---|---|
| P1 | 2 |
| P2 | 7 |
| P3 | 6 |
| info (no fix) | 3 |

1. **Pack pictures are framed differently.** TC: one 4:5 product photo per pack, garment stack centred with margin, flat
   light grey (#e8e8e8 or #dedddb). Celeste: 1-3 side-by-side model crops bleeding off every edge on #d7dbde, running under
   the Customize bar. No way yet to show one pack photo per tile (F2).
2. **The colours line drops quantities.** TC: "3x White", "6x Black", "3x Black, 3x White", expanded "2x Black, 2x Navy, 2x White".
   Celeste: "Black" for a single-colour pack; 6-Pack Top Seller expands to three names for six leggings.
3. **The Custom Pack tile looks nothing like TC's.** TC: a photo (folded tees in a clear bag, wordmark, bold black "Custom Pack"
   baked in, mid-grey ground). Celeste: near-white #f2f2f2 card with colour bars, 6px wordmark, thin 9px grey label.
4. **Customize bar icon.** TC: U+270E text glyph at 14px → bar 25px (390) / 27px (1440). Celeste: 11px outline SVG → 23 / 26px.
5. **"+1 More" link and Top Seller pill set looser.** Link 6.2px from the names (TC 3.9px), underline 2.8px lower; pill has an
   extra space after the flame (6-7px wider, overhangs its tile on desktop).

## 2. Findings

| ID | vp | state | element | property | TC value | Celeste value | sev | fix |
|---|---|---|---|---|---|---|---|---|
| T-01 | both | 3-/6-Pack, repeated colour | Colors line value | quantity prefix | "3x White", "6x Black", "3x Black, 3x White"; expanded "2x Black, 2x Navy, 2x White" | "Black" for a mono pack; 6-Pack Top Seller expanded = "Black, Dawn Brown, Tibetan Red" | **P1** | F1 |
| T-02 | both | 3-/6-Pack tiles | tile picture | composition / framing | one 4:5 photo, cover 50% 50%; group 83-89% wide, 60-66% tall, centred; ground #e8e8e8 (7/11) or #dedddb (4/11); garments end ~5px (390) / ~14px (1440) above the bar | 1-3 columns of 0.862 model photos at `50% 58%`; each shows the centre ~31%; bleed off all 4 edges, run under the bar; ground #d7dbde-#dadee1 | **P1** | F2 + §5 |
| T-03 | both | mono pack; every 6-Pack tile | tile picture | garments shown | "3x White" tile shows 3 tees; 6-Pack tiles show 6 | mono pack shows 1 photo; 6-Pack tiles reuse the 3-garment art | P2 | F2, F2b |
| T-04 | m, d | pack tiles | Customize icon | glyph, size → bar height | U+270E, `font-size:14px; line-height:1`; bar **25px** @390, **27px** @1440 | 11×11 outline SVG; bar **23px** / **26px** | P2 | F3 |
| T-05 | both | 3-/6-Pack | "+N More" / "Hide" | gap; underline offset | 3.9px (space only); `text-underline-offset: auto` | 6.2px (`margin-left:2px`); 2.8px from theme `base.css` `a { text-underline-offset: .2em }` | P2 | F4 |
| T-06 | both | 3-/6-Pack | Top Seller pill | flame-text spacing; width | no space; 84.6×20 @390, 102.3×23 @1440 | one space; 90.7×20 @390, **109.5×23 @1440 on a 104.6px tile** | P2 | F5 |
| T-07 | both | 3-/6-Pack | Custom Pack tile | ground | #e1e1e0 → #d7d7d7 left to right | flat #f2f2f2 | P2 | F6 |
| T-08 | both | 3-/6-Pack | "Custom Pack" label | size / weight / colour | baked in: bold, near-black, ~58% of tile width, ~10% of tile width as font-size, centred at 86% height | 9px / 400 / #2b2b2b | P2 | F6 |
| T-09 | both | 3-/6-Pack | Custom Pack art | content | photo: folded tees in a clear bag, wordmark at 13% height; separate 6-Pack image with 6 tees | drawn: 6px wordmark + 4 colour bars; same for 3 and 6 | P2 | §4, §5 (photo) |
| T-10 | both | tier switch | "+", "+N More", Singles "More" | state after a tier change | all collapsed (new page) | all kept | P3 | F7 |
| T-11 | m (touch) | all | Customize, "+", "More", "+N More", Custom Pack | tap highlight | transparent (`a, button { -webkit-tap-highlight-color: transparent !important }`) | default flash | P3 | F8 |
| T-12 | both | first scroll into view | `product-colors.anim-slide-up` | entrance | opacity 0→1 + translateY(40px)→0 over .6s, IO-triggered | none | P3 | F9 |
| T-13 | d | Singles | swatch | hover tooltip | none (aria-label only) | native tooltip from `title` | P3 | F10 |
| T-14 | both | 6-Pack | preset make-up | colours | Top Seller = 6 different colours; others 3+3, 6x1, 2+2+2 | 3-Pack presets doubled | P3, owner decision | F11 |
| T-15 | both | packs | value, toggle, Customize | font-weight | 600 (renders Bold) | 700 | P3 | none |
| I-1 | both | 6-Pack after "+" | tile count | count | 6 (5 curated + Custom) | 7 (6 derived + Custom) | info | catalogue-driven |
| I-2 | m | packs | tile size | width | 84.75px in a 370px column | 81.75px in 358px | info | page gutter |
| I-3 | both | tile body click | behaviour | in place vs navigate | swaps PDP in place to the pack product; URL → `/products/<pack-handle>` via history API | in place; URL unchanged; pushes the PDP colour to the pack's first colour | info | cart model |

**The colours line in every state.**

| state | TC | Celeste now | Celeste after F1 |
|---|---|---|---|
| Singles | Color: Black | Color: Black | same |
| 3-Pack Top Seller | Colors: Black, Navy +1 More | Colors: Black, Dawn Brown +1 More | same |
| 3-Pack, after "+1 More" | Black, Navy, Carbon Hide | Black, Dawn Brown, Tibetan Red Hide | same |
| 3-Pack, mono pack | **3x White** | **Black** | 3x Black |
| 6-Pack Top Seller | Black, Navy +4 More | Black, Dawn Brown +1 More | same |
| 6-Pack Top Seller, expanded | Black, Navy, Carbon, Military Green, Heather Gray, White | Black, Dawn Brown, Tibetan Red | 2x Black, 2x Dawn Brown, 2x Tibetan Red |
| 6-Pack 2+2+2 (TC) | expanded **2x Black, 2x Navy, 2x White** | n/a | same format |
| 6-Pack 3+3 / 6x1 (TC) | **3x Black, 3x White** / **6x Black** | **Black** | 6x Black |
| after Customize | Colors: Custom Colors | Colors: Custom Colors | same |

**Tile counts** (same at 375/390/1440): TC 3-Pack 4 + "+" / 7 expanded; TC 6-Pack 4 + "+" / 6; Celeste both 4 + "+" / 7.
Order matches: Top Seller, Custom Pack 2nd (both TC tiers), presets, "+". Neither has a collapse control.

## 3. Fixes (paste-ready)

### F1: colours line counts (T-01). `colourLine`, replace lines 942-947
```js
    /* TC (read live 2026-10-06): count each colour, prefix "Nx " when it repeats.
       <=2 colours -> the counted list, no toggle ("3x White", "3x Black, 3x White", "6x Black").
       >2 colours  -> first two names WITHOUT counts + "+N More"; expanded -> all WITH counts. */
    var count = Object.create(null), names = [];
    currentItems().forEach(function (it) { if (!it.colour) return; if (!count[it.colour]) { count[it.colour] = 0; names.push(it.colour); } count[it.colour]++; });
    var full = names.map(function (n) { return (count[n] > 1 ? count[n] + 'x ' : '') + n; }).join(', ');
    if (names.length <= 2) { val.textContent = full; tog.hidden = true; return; }
    tog.hidden = false;
    if (S.colorsOpen) { val.textContent = full; tog.textContent = 'Hide'; tog.setAttribute('aria-expanded', 'true'); }
    else { val.textContent = names.slice(0, 2).join(', '); tog.textContent = '+' + (names.length - 2) + ' More'; tog.setAttribute('aria-expanded', 'false'); }
```

### F2: one pack photo per tile when it exists (T-02, T-03)
TC renders one `<img>` per tile, `object-fit: cover`, centred, `transform: translateY(-13px)`.
1. Line 869 (PRESETS mapper): add `img: p.image || '', img6: p.image6 || ''` to the returned object.
2. Line 966 (renderTiles): when `(S.qty === 6 ? p.img6 : p.img)` exists, render
   `<pk-t class="clx-pk__tile-media is-pack"><img src="…" alt="" loading="lazy" decoding="async"></pk-t>`, else today's columns.
3. CSS after line 473: `.clx-pk__tile-media.is-pack img { object-position: 50% 50%; }`
4. Data: `custom.pack_config.presets[n].image` (3-Pack photo) and `.image6` (6-Pack photo) — needs uploaded hero photos + a metafield write (owner).

### F2b: interim until F2's photos exist (T-03). `tileMedia`, line 953
```js
    /* TC's single-colour packs still show three garments ("3x White" = three white tees) */
    return (uniq.length >= 3 ? uniq.slice(0, 3) : cycle(uniq, 3)).map(function (c) { return '<img src="' + esc(imgFor(c)) + '" alt="" loading="lazy" decoding="async">'; }).join('');
```

### F3: Customize glyph (T-04). TC authored values
1. Line 967: replace `PENCIL` in the tile button with `<pk-t class="clx-pk__tile-edit-icon" aria-hidden="true">&#x270E;</pk-t>` (keep `PENCIL` for the slot hover).
2. Line 481: `.clx-pk__tile-edit svg { … }` → `.clx-pk__tile-edit-icon { font-size: 14px; line-height: 1; flex: none; }`
3. Lines 483-484: `.clx-pk__tile-edit svg { display: none; }` → `.clx-pk__tile-edit-icon { display: none; }`
Result: 25px @390-767, 27px @1440, 23px ≤389 (TC's set). Neither font has U+270E, so it falls back to the system font on both sites.

### F4: "+N More" / "Hide" (T-05). Line 432
```css
  .clx-pk__toggle { color: var(--clx-ink); font-weight: 700; text-decoration: underline; text-underline-offset: auto; cursor: pointer; }
```
TC authored: `#toggle-colors { text-decoration: underline; color: rgb(12,10,9); font-weight: 600 }`, no margin.

### F5: Top Seller pill (T-06)
1. Line 964: remove the space after the flame `</pk-t>` (TC: `<span>[flame]</span>Top Seller`, no whitespace).
2. Optional, line 497: `@media screen and (min-width: 1200px) { .clx-pk__badge { font-size: 15px; } }` →
   `@container clxpk (min-width: 560px) { .clx-pk__badge { font-size: 15px; } }` (TC only reaches 15px on 139px tiles; Celeste's desktop tile is 104.6px).
3. Nit: line 493 `z-index: 3` vs TC 1; no visible effect.

### F6: Custom Pack tile ground and label (T-07, T-08). Lines 485 and 491
```css
  /* TC's custom-pack image ground, measured from its corners (#e1e1e0 left, #d7d7d7 right) */
  .clx-pk__tile-btn.is-custom { background: linear-gradient(90deg, #e1e1e0, #d7d7d7); container-type: inline-size; }
  /* TC's label is baked into the image, so it scales with the tile: ~58% of the width, bold, near-black */
  .clx-pk__custom-label { font-size: 10cqw; font-weight: 700; color: var(--clx-ink); white-space: nowrap; }
```
The real fix is a Custom Pack photo per tier (§4, §5): a cover `<img>`, not translated, no Customize bar.

### F7: collapse on tier change (T-10). `setQty`, line 1129
```js
    if (q !== S.qty) { S.tilesOpen = false; S.colorsOpen = false; S.swAll = false; }   /* TC: each tier is its own page */
```

### F8: tap highlight (T-11). After line 388
```css
  .clx-pk__tile-edit, .clx-pk__plus, .clx-pk__more, .clx-pk__toggle, .clx-pk__tile-btn.is-custom { -webkit-tap-highlight-color: transparent; }
```

### F9: entrance animation (T-12). Optional; TC `animations.css` `anim-slide-up` (opacity + translateY(40px), .6s, IO), JS-added class.

### F10: swatch tooltip (T-13). Line 915: remove `title="…"` from `swatchHtml`; keep `aria-label`.

### F11: per-tier presets (T-14). Owner decision. Sketch: `presets6` next to `presets` (line 345), `PRESETS6` built with the
same mapper, chosen via `S.qty === 6`. A 6-colour preset needs 6-garment pack photos (F2 `image6`).

## 4. Missing components

1. **A Custom Pack photo, one per tier.** TC markup:
   ```html
   <button class="liquid-pdp__product-colors-button-wrapper liquid-pdp__custom-pack-button-wrapper" data-tcp-byo data-has-product-image aria-label="Build your own pack">
     <span class="liquid-pdp__product-colors-button liquid-pdp__custom-pack-button">
       <img src="custom-pack.png?width=300" width="150" loading="lazy">
       <span class="strikethrough"></span>
       <span class="liquid-pdp__color-button-edit liquid-pdp__color-button-edit--byo"><span>Custom Pack</span></span>
     </span>
   </button>
   ```
   The text span is `display:none` under `[data-has-product-image]` (the label is in the picture). Same geometry as other
   tiles, `transform: none`, no Customize bar. Image 300×372 (0.806); 3-Pack shows 3 folded tees, `custom-6-pack` shows 6.
2. **A pack photo per preset, per tier** (F2, §5).
3. **The "Nx" quantity format** (F1).
4. **The scroll-in entrance animation** (F9).

## 5. Pack-hero photo spec, measured from TC's live tile images (in-page canvas stats; no TC images saved)

- **Format.** One photo per pack, **4:5** (600×750 source; served at `width=150`). Make 3-Pack and 6-Pack versions; TC's 6-Pack photos show 6 garments.
- **Ground.** Flat, identical corners, no vignette: **#e8e8e8** (7 of 11) or warm **#dedddb** (4 of 11, incl. both Top Sellers). Tile fallback #dfe1df. Celeste today #d7dbde-#dadee1 (cool, darker).
- **Garment group.** Left 4-10%, right 92-93% → **83-89% wide**, centred. Top 17-21%, bottom 81-84% → **60-66% tall**, centre 50-51%. Pixel coverage 20-44%. Ghost-mannequin, fanned diagonally, overlapping.
- **In the tile.** `object-fit: cover`, centred, `translateY(-13px)`. 390: tile 79.7×100.6, garments y≈5-71, 25px bar from 75.6. 1440: 130.9×165.4, garments y≈17-124, 27px bar from 138.4. **Keep ≥~16% clear at the bottom.**
- **Custom Pack image.** 0.806; ground #e1e1e0→#d7d7d7; wordmark at 12-14% height, ~41% width; product between ~15% and 80% height; bold near-black "Custom Pack" centred at **86%** height, ~**58%** width; no lift, no bar.
- **Resolution.** Tiles are 80-140 CSS px, so serve ~300w for 2× screens (TC's `width=150` is soft at 2×).

## 6. Verified identical (leave as is)

Grid `repeat(4, 1fr) max-content`, gap `8px 2px`, expanded `repeat(4, 1fr)`; expand when the checked pack is hidden. Tile
wrapper 4:5, button 94%×95%, radius 5, ground #dfe1df, `translateY(-13px)` (none on Custom Pack), selected 2px ink outline,
hover 1px. Bundle mode: preset loses outline, Custom Pack 2px, line "Custom Colors". Customize bar (except icon): absolute
bottom, white, 1px #e6e7e9 sides/bottom, radius 0 0 5 5, 13px/6px 12px → 12px/5px 9px ≤767, gap 3, hover #f5f5f5, icon hidden
≤389. Pill (except spacing): top -6, padding 4px 7px, radius 100, ink, 14/15/12px, glow ::after as TC. "+" bar 20px + 3px
margin, 95% height, radius 5, ink, 20px/700. Colours line 14px/1.4/.03em/#595959, value bold ink, 16px to swatches/tiles,
20px above/below. Swatches 32/28px, gap 4, inner −4 with 1px #dbdbdb (#acacac light), ring 2px #b54708, 9 + "More" pill,
"Less" white/#bcbcbc/#474747.

## 7. Data

`audit/data/tiles/`: `tc_m.json`, `tc_d.json`, `tc_m375.json` (incl. `*_imgstats`, `tc3_tileclick`), `tc6_colour_lines_m.json`,
`cl_us_m.json`, `cl_us_d.json`, `cl_sc_m.json`, `cl_sc_d.json`, `cl_us_m375.json`, `crop_analysis.json`. Composites in
`audit/tiles/` (`sbs_<state>_<vp>.png`); raw shots in `audit/shots/tiles/`.
