# Audit brief — True Classic pack system vs Celeste `clx-pack` (read this first)

## Goal

Find **every** inconsistency between True Classic's (TC) live pack system and Celeste's rebuild of
it. Cover design, spacing, typography, missing components or states, behaviour, and copy, on mobile
**and** desktop. The owner wants an *exact* replica of TC's winning system. Report what differs and
give a concrete fix for each item. **You do not apply fixes.** The lead agent merges every area's
fixes into the one snippet, so nobody else may edit it.

## The two things being compared

**True Classic (the reference)**, crew long sleeve, the page the owner pointed at:

| key | page | what it shows |
|---|---|---|
| `tc1` | `/products/black-triblend-long-sleeve` | Singles |
| `tc3` | `/products/classic-long-sleeve-crew-neck-tee-3-pack` | 3-Pack |
| `tc6` | `/products/the-staple-long-sleeve-6-pack` | 6-Pack |

- On TC each tier is a **separate product**, so picking a tier navigates. Measure each tier state
  by opening its page directly.
- TC's elements:
  - `<product-pack-selector>` is the tiers.
  - `<product-colors>` is the colour swatches and pack tiles.
  - `<t-custom-pack>` is "Your Bundle" plus the customize popup. It appears after you click a
    tile's "Customize" or the "Custom Pack" tile, and the popup opens when you click a slot.
  - The price row is `.liquid-pdp__price-row`, the code row is `manual-discount-code`, the
    delivery line is `.cart-summary__expected-shipping`, and the button area is
    `.liquid-pdp__builder-button-wrapper`. These may have changed: confirm them in the live DOM.
- Size and Length pickers sit **above** the quantity section on TC.
- Pick a size (e.g. M) to reach the "size chosen" states.

**Celeste (the replica):** `theme/snippets/clx-pack.liquid`, about 85 KB. Markup is at the top,
`<style>` runs roughly lines 353-717 and `<script>` lines 719-1447. It renders inside the theme's
PDP on the **unpublished dev theme 146164154419**.

| key | page |
|---|---|
| `us` | UltraSculpt, `/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146164154419` |
| `sc` | Sculpt Scrunch, `/products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings?preview_theme_id=146164154419` |

- Tiers switch in-page.
- The root is `.clx-pk`, and the popup is `.clx-pk-sheet`, which is moved to `<body>`.
- Class map: `__tiers / __tier / __tierbadge`, `__swatches / __sw / __more`,
  `__tiles / __tile / __tile-edit / __plus / __custom-*`,
  `__bundle / __bundle-head / __slots / __slot(--empty|--filled|--off)`,
  `__price-row / __per / __pd / __dc*` (the code row), `__ship*`, `__qtysel / __atc`,
  and `clx-pk-sheet__*` for the popup.
- Size is picked with the theme's `.pdp-option-selector` buttons.
- Read `PACK-README.md` section 0 for what v2 claims to match, then check every claim.

## Tools: use ONLY these

- **`audit/harness.py`**: shared headless Chromium (Python Playwright).
  - `async with H.session() as s: pg = await s.open("tc3", "m")`. Viewports: `m` is 390x844 at
    DPR 2 with touch, `m375` is 375x812, `d` is 1440x900.
  - `open()` declines cookies, removes capture popups and the preview bar, and refuses any Celeste
    page that is not on theme 146164154419.
  - Helpers:
    - `H.to(pg, sel)` scrolls to an element.
    - `H.styles(pg, [selectors], all_matches=False)` returns computed styles plus the rect.
    - `H.pseudo(pg, sel, "::before")` reads a pseudo-element.
    - `H.shot(pg, sel, "<area>/<name>", pad=8)` and `H.page_shot(pg, "<area>/<name>")` take
      screenshots.
    - `H.dump(obj, "<area>/<name>")` writes JSON to `audit/data/`.
  - Run your scripts with `python` (never `python3`, which is a broken alias on this machine).
    Put a timeout on each run.
- **PIL** for side-by-side composites: TC on the left, Celeste on the right, same scale, label each.
- The owner's earlier partial build of this, from theme 145484972083, is in
  `C:/Users/keita/AppData/Local/Temp/claude/C--Users-keita-OneDrive-Desktop/371bc74f-0688-460b-8e4c-5a102be6bed3/scratchpad/ref/`
  (`snippets__pdp-pack.liquid`, `assets__pdp-pack.css`, `assets__pdp-pack.js`). Use it for ideas
  only: TC live is the truth.

## Hard rules

1. **Read-only.**
   - Edit no project file except your own outputs under `audit/<your-area>/`, `audit/data/<your-area>/`
     and `audit/shots/<your-area>/`.
   - Never touch `theme/snippets/clx-pack.liquid`.
   - No Shopify writes of any kind: no theme files, metafields, discounts or publishing. Never run
     `tools/push_*.py` or `tools/set_*.py`.
2. **Your own headless browser only.** Six agents run in parallel, so never use the shared browser
   pane (`mcp__Claude_Browser__*`), Claude in Chrome, chrome-devtools or the Playwright MCP.
3. **Keep load light.**
   - Use one browser per script run and close it.
   - Make no reload loops. Use about 40 page loads at most per agent; TC and Shopify both rate-limit.
4. **Don't buy or submit.**
   - Never add to cart on TC.
   - On Celeste, add to cart only if your area brief says so, and never check out.
   - Submit no forms, sign in nowhere, and type into no email or SMS popups.
5. **Measure, don't take.** Don't copy TC's font files or images into the project. Screenshots for
   comparison are fine.

## Known deliberate differences

Don't report these as defects. Do report anything *around* them that still differs.

- **Font family.** TC uses Sk-Modernist; its licence is unclear, so DM Sans stands in through
  `--clx-pk-font`. Still report size, weight, line-height, letter-spacing, case and colour
  differences.
- **Cart model.** Celeste is one product with N lines, not a pack product.
- **Desktop column width.** Celeste's buy column is narrower than TC's (about 34% of the page), so
  compare structure, proportions, sizes and spacing, not absolute desktop widths.
- **Exact-cent promo prices.** Celeste shows $79.84 where TC rounds to "$80". The owner asked that
  the math make sense.
- **Product data.** Leggings have a Length option, so the popup has a Length row. The tile
  photography is being regenerated separately; judge tile *framing* (crop, background, fit), not
  the photos themselves.
- **Unbacked claims.** Don't propose copy Celeste can't back. There are no free exchanges, and
  there is no membership program, so TC's "Insiders Club" doesn't exist at Celeste. List such
  modules as **missing — needs an owner decision**, never as a drop-in fix.

## Output (each area)

`audit/<area>/FINDINGS.md`:

1. **Summary:** counts by severity, plus the 5 most visible differences in plain English.
2. **Findings table:** ID | viewport (m/d/both) | state | element | property | TC value |
   Celeste value | severity | fix.
   - **P1:** a visibly or functionally wrong thing a shopper would notice.
   - **P2:** noticeable side by side.
   - **P3:** a nit.
3. **Fixes** concrete enough to paste: a CSS selector plus declarations, quoting the current rule
   and its line number in `clx-pack.liquid`, or a JS change naming the function and what changes,
   or the markup change. Where a value comes from TC's authored CSS rather than a computed value,
   say so.
4. **Missing components:** anything TC renders in your area that Celeste doesn't, with its exact
   structure and measurements, so it can be built.
5. **Images:** side-by-side composites in `audit/<area>/` (`sbs_<state>_<vp>.png`).

Your final reply to the lead: no more than 40 lines, with the top findings and the path to
FINDINGS.md.
