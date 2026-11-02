# Celeste UltraSculpt V6 — implementation brief for Claude Code

You are implementing a Shopify product-page experiment for Celeste L'Amour. Execute this brief in phases. Make a NEW product and NEW product template based on V3; preserve V3. This package is a design/source handoff, not an already-installed Shopify theme or working bundle backend.

## Required references and precedence

1. Existing source: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0
2. Approved interactive offer module: http://127.0.0.1:8771/ . This localhost link works only on the owner's computer while its server is running. A portable frozen copy is in `offer-reference/`; serve it with `python -m http.server 8772 --bind 127.0.0.1 --directory offer-reference` if needed. Do not overwrite or restart port 8770 or 8771.
3. `preserve-references/01-intro-copy-desktop.png`, `02-header-gallery-mobile.png`, `03-intro-benefits-mobile.png`: these regions MUST retain the original V3 design and content.
4. Resilia structural inspiration only: https://resilia.shop/products/oregano-otp?count=2 . The supplied local implementation is the approved offer behavior. Do not copy Resilia branding, supplements, subscription logic, gift values, claims, or prices.

The intended result is V3's real storefront with the approved offer selector and customization module transplanted into its purchase area. It is NOT the whole local mockup pasted over V3. In particular, do NOT replace V3's heading/description with the mockup's "Your everyday sculpt" intro or replace its real hero gallery with the mockup hero.

## Scope and release boundary

Create a DRAFT V6 product, an isolated V6 JSON product template and V6-specific theme dependencies in an UNPUBLISHED duplicate theme. Do not publish a theme or product, make V6 available to sales channels, alter live V3, overwrite shared theme assets, change existing discounts, purchase inventory, submit an order, or activate supplier/AutoDS mappings. Prepare reviewable previews and a release checklist. Ask the owner for approval only at the final publishing step. If draft product preview is unavailable through ordinary preview URLs, use Shopify's supported authenticated admin preview; do not activate the product merely to get a public URL.

## QA traffic requirement — mandatory

All scripted storefront requests to celestelamour.com or 5k20rb-1r.myshopify.com MUST append `(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)` to the User-Agent request header. Existing module: `C:\Users\keita\OneDrive\Desktop\celeste-qa-ua\`.

- Node Playwright: immediately after importing Playwright, `require('celeste-qa-ua').install(chromium);`.
- Python Playwright: `import celeste_qa_ua  # noqa: F401` near the top.
- curl/requests/other tools: set the tagged User-Agent header explicitly.
- Browser tools without a supported header override must NOT load the storefront for automated QA. Use a tagged browser instead.
- No real checkout submission. Keep QA outside live analytics. If reporting metrics, exclude bot sessions and owner traffic from The Bronx.

## Phase 1 — inspect and freeze the source

1. Read the repository AGENTS.md and inventory the existing theme/app toolchain and authenticated Shopify capabilities. Do not embed credentials in files, the zip, prompts, or logs.
2. Retrieve V3 from Shopify Admin and record its actual ID, title, handle, status, template_suffix, description HTML, options, every variant, media, metafields, tags, vendor, product type, collections, inventory policy, tax/shipping settings, SEO, app references, selling plans and fulfillment integrations. Public snapshot is only a baseline: source ID was 8021469331507; title `UltraSculpt High-Waisted Tummy Control Leggings`; 96 variants; 62 images; options Color, Length, Size. Refresh instead of assuming these are still current.
3. Pull the currently assigned JSON template plus every referenced section, snippet, CSS/JS dependency, locale string, font, and app block setting through authorized Admin/CLI access. `source-v3/` contains public rendered HTML/media/assets, NOT the private Liquid/JSON theme source. Do not attempt to reconstruct the original theme exclusively from rendered HTML.
4. Capture tagged desktop and mobile V3 baseline screenshots and DOM/computed-style measurements. Record preservation boundaries by actual selectors/section IDs. Compare with the three screenshots in this package.
5. Save a source manifest and immutable baseline; note any drift or missing access. Continue independently on local assets if Admin access is unavailable. Never invent a template suffix, variant IDs or successful writes.

Deliverable: source inventory, current assigned template name, dependency map, baseline images, and explicit target names.

## Phase 2 — duplicate as V6, with no V3 side effects

Naming:
- New handle: `ultrasculpt-high-waisted-tummy-control-leggings-v6-0`.
- New product title: replace a version token V3/v3 with V6/v6 if the Admin title contains one. The observed title has no version token; in that case use `UltraSculpt High-Waisted Tummy Control Leggings V6.0`. Preserve the on-page brand line and marketing heading shown in screenshots; the administrative version suffix need not be injected into that hand-styled heading.
- New template: derive the name from the REAL assigned source template suffix, changing only its V3 token to V6 while preserving other characters. If the source suffix has no V3 token, append `-v6` to that suffix (use `ultrasculpt-v6` if the source uses default `product.json`). Record the actual mapping rather than assuming the product handle equals the template filename.
- Check for an existing V6 product/template first. Resume a known matching draft; never create duplicates silently or overwrite an unrelated V6 resource.

Duplicate the source theme to an unpublished working theme, then duplicate the product and its assigned template. Copy product fields, options and variant/media relationships through supported APIs. Shopify creates NEW IDs; build an old-to-new mapping. Do not copy identity IDs. Inventory, SKU reuse, fulfillment, app-managed metafields and supplier automation require explicit inspection: keep the duplicate draft and disconnected from supplier actions until mappings are deliberately verified. Do not pretend copied images/options establish correct inventory fulfillment.

Clone shared dependencies before modifying them, e.g. V6-specific main product section and namespaced assets/snippets. Scope all new CSS and JS to the V6 section/root. Assign the new template suffix only to the V6 product. Preserve V3 references, files, status and variants. Avoid global search-and-replace of the character sequence `v3` inside unrelated assets or libraries.

Deliverable: draft V6 ID, target handle, unpublished theme ID, new template suffix and dependency manifest, variant/media ID map, source unchanged check.

## Phase 3 — preserve these V3 regions exactly

Use the source theme components rather than recreating them from screenshots:
- Header/navigation, logo, account/search/bag icons, responsive behavior and announcement bar.
- Original hero model photo, gallery order, thumbnails, model-size caption, gallery swipe/zoom, and top color selector. Preserve the source color-to-gallery behavior and its selected labels.
- Star row, rating presentation, review link, brand line, product heading, subtitle, introductory paragraph and four benefit rows/icons. Preserve current source content, emphasis, spacing, font family/weight/size, color and breakpoints. The screenshots document the requested appearance; do not fabricate review counts or rewrite product claims.
- Original lower-page sections, size guide, reviews, FAQ and footer remain in order unless the new purchase module directly replaces an overlapping original purchase control.
- Keep existing app integrations intact in the duplicate theme. Screenshot browser chrome, phone frame, clock and incidental popup position are not page components to rebuild. Do not hard-code a bag count of 2 or a calendar date from a screenshot.

Insert the new offer module after the preserved intro/benefits, at the existing purchase-selector boundary. Replace only the old BOGO/purchase selection controls necessary to avoid duplicate competing add-to-cart flows. Leave the preserved top gallery color selector intact; reconcile it with bundle pair selection so a gallery preview never silently overwrites other pairs.

## Phase 4 — port the approved offers and interactions

Read `offer-reference/index.html`, `style.css`, and `app.js` together. They are a working visual demo with layered responsive CSS. Port their final computed appearance into clean V6-scoped theme code, not every old override uncritically. Reference is one-time purchase, no subscription.

| Tier | Order total USD | Paid standard pairs | Free standard pairs | Additional free products | Total physical items |
|---|---:|---:|---:|---|---:|
| Buy 1, Get 1 FREE | 109.99 | 1 | 1 | none | 2 |
| Buy 2 + 2 FREE Gifts | 159.00 | 2 | 1 | 1 black pocket shorts | 4 |
| Buy 3 + 3 FREE Gifts | 189.00 | 3 | 1 | 1 black pocket shorts + 1 black flare leggings | 6 |

Current approved prices are $109.99/$159/$189. A prior $99 change was explicitly undone. Do not reintroduce $99 or $199 without a new instruction. Gift count includes the free standard leggings pair. Standard leggings count is 2/3/4, not 2/4/6. Display cost per standard pair exactly as the demo: $54.99/$53.00/$47.25 (first value is the demo's rounding; confirm a consistent rounding convention if changing it).

Appearance/behavior:
- Stacked horizontal cards: paid imagery, plus sign, free group imagery on left; aligned title and per-pair price in center; total right. Same column starts, price right edges, text baselines and badge locations across all tiers. Preserve rounded corners, green selected tint, borders and compact spacing.
- Default selected middle tier. Exactly one selected card expanded. Middle panel lists free leggings and shorts beneath divider. Top panel lists 3 paid standard pairs, then PLUS FREE GIFTS separator and free leggings/shorts/flares. First panel lists its free leggings. Others collapse on selection. Keyboard activation and aria-expanded/controls must work.
- Recommended/Best Value badges remain as reference; do not introduce unsupported sales-volume claims or invented compare-at prices or gift retail values.
- Use ONE coordinated duo/trio photo in the free-image area; do not re-layer the original shorts/flare cutouts there. Preserve paid group and plus sign. No folded-leggings art.
- Gifts Unlocked updates with tier selection. Extra leggings always unlocked; shorts unlock on middle/top; flares only on top. Locked gifts visually muted. Keep separate product images in this section.
- Pair tiles display all 2/3/4 standard pairs in one row on mobile; last pair marked FREE. Select a tile to edit that pair's color using shared labeled swatches. Next pair and copy-color-to-all work. Preserve per-pair selections when moving between tiers wherever possible.
- Shared size/length checkbox and individual fit mode; require every delivered pair's real color/size/length. Gift shorts and flares have independent size selectors and fixed black color. Supplier sizes S–2XL in the DEMO ARE PLACEHOLDERS: replace with verified Shopify variant options and availability, not invented choices.
- Keep free/express shipping UI only if actual checkout rates support it. Delivery dates must use existing rolling store logic, not screenshot dates. Installment display only if genuinely supported.
- Do not ship preview toolbar, reset button, simulation bag, local asset paths, design labels, technical caveats, supplier links, or localhost links to customers.

Deliverable: responsive V6 purchase module in the draft theme, preserved V3 content above it, complete states for all tiers.

## Phase 5 — real bundle/cart implementation (demo code is NOT production logic)

The supplied `app.js` only opens a simulated cart. Do not copy it as a functioning Shopify checkout. Inventory and prices must be enforced by the server/platform.

1. Inspect existing cart scripts, bundle apps, Shopify Functions/discounts and platform capabilities. Choose a supported mechanism that represents paid/free variants and fixes the TOTAL to each offer, without changing V3 pricing. An order note or line-item property cannot make a product free. Client-side price values cannot set Shopify checkout prices.
2. Resolve every standard pair and gift selection to a verified V6/gift variant ID; include actual fulfillment SKUs. No references to V3 variant IDs in the V6 standard-pair mapping. Gift products may reuse verified existing gift variants only after inspecting eligibility and fulfillment effects.
3. Add the complete bundle atomically or show a recoverable error with no partial duplicate bundle. Use a consistent bundle identifier and role properties for readability; do not rely on those properties alone for discounts. Guard double clicks and retry duplication.
4. Ensure changing/removing bundle contents cannot retain ineligible free products. Test gift removal, paid-item removal, quantity edits, two bundles in cart, mixed colors, identical variants merging, stock failure and discount stacking. Distinguish standard leggings from flare gift leggings in the cart and order record.
5. Validate actual cart/checkout totals, taxes and shipping separately. "FREE" gifts must really be free within the advertised total. No purchase/order submission during QA. If implementation requires an app plan, permissions or capability not available, deliver the complete visual draft and a precise blocker; do not claim checkout works.
6. Keep all new discount/bundle configuration inactive or isolated to V6 draft testing until release approval. Do not affect live V3 or other products.

Deliverable: implementation explanation and evidence of genuine cart totals/line mappings, or explicit unimplemented backend gap.

## Phase 6 — visual and functional acceptance

Use tagged QA at 360, 390, 430px mobile and 1280/1440px desktop. Test each selected tier. Compare the PRESERVED regions against source V3 baseline at matching widths, and compare only the OFFER module against the local reference.

- Header, original gallery/photos/caption, color selector, rating row, brand/headline, description and four benefit icons retain source styling/content.
- Cards align titles, unit prices and totals; no text/image overlap, clipping or horizontal overflow. Selected borders do not shift text. Badges do not cover titles/prices. Images load and retain transparency/aspect ratio.
- Only selected panel expanded; no duplicate gift rows from legacy code. Gifts/standard pair counts match table. All colors and sizes, individual fit and shared fit, tier switching and back navigation work.
- Keyboard focus remains usable after selection/re-render; labels and expanded states correct; readable contrast; touch targets usable. Test real iOS-style mobile dimensions, not just desktop screenshots.
- Genuine cart behavior from Phase 5 passes; stock/failed request messaging correct; no stale totals; no accidental subscription.
- No real order, no live source mutations, no credentials or analytics pollution. Confirm V3 product/template diffs are empty, excluding intentional unpublished cloned files.

Deliverable: screenshots for middle/top expanded on mobile and desktop, validation report, changed-file list, source-vs-target naming map, remaining limitations, rollback plan.

## Phase 7 — handoff, backup and release gate

Commit only this work after `git status --porcelain`, inspect staged files and run a secret scan; exclude .env, keys, tokens and credentials. Follow the owner's repository AGENTS.md and push completed source to its correct upstream. Do not force push, stage unrelated work, weaken media exclusions, or treat GitHub push as publishing.

Provide the owner: V6 draft product admin link, unpublished theme preview link (or authenticated preview method), actual template filename, screenshots, final offer totals and contents, QA results, backend readiness, rollback instructions and any blockers. Ask for explicit approval before publishing. Stop at review-ready draft, not after merely writing a plan.
