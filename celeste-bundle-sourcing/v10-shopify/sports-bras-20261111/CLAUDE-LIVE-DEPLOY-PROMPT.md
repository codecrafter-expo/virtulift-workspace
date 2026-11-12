# Claude Code — deploy the reviewed cart and V10 updates

Use this prompt with the attached package when explicitly instructed to push the reviewed files live. Possession of the prompt alone is not publishing authorization. Do not publish or swap the draft theme.

Package: C:/Users/keita/OneDrive/Desktop/celeste-bundle-sourcing/v10-shopify/sports-bras-20261111

## Phase 1 — establish the exact current state

1. Read README.md, ARCHITECTURE.md, DEPLOY-FILES.json and polish-review-20261111/README.md. Read the user's latest instructions before making changes. Draft theme **147176914995** is UNPUBLISHED. Last observed live theme is **146022301747**; discover MAIN afresh.
2. Preview: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995. Every automated storefront request must identify as **CelesteQAbot**. Do not submit an order or charge payment.
3. The fresh whole-theme inventory contained **620 draft files**, **618 live files**, and **seven differences**. Read polish-review-20261111/theme-inventory-before.json and theme-inventory-after.json. Final readback confirms all six staged hashes and all 618 live-file hashes unchanged. Six differences are the deployable scope below. The seventh is the draft-only **snippets/sb-tank-trio-config.liquid**, belonging to the superseded tank offer. The reviewed cart disables that feature and renders the sports-bra configuration. Do not deploy this obsolete snippet simply to make inventories equal; only revisit if a real required dependency is demonstrated.
4. Download fresh live and draft versions of the six scoped files, save timestamped exact backups and hashes, and inspect readable diffs. Reconcile any newer live edits. Never overwrite unrelated work or copy a whole theme.

## Phase 2 — merge only these six theme keys

| Theme key | Permitted change |
|---|---|
| assets/sb-cart.js | Reviewed cart rendering, native sports-bra pack, optional protection, pricing presentation and return navigation |
| assets/sb-cart.css | Reviewed cart layout, compact imagery, sticky elements, typography and controls |
| sections/sb-cart.liquid | Initial cart markup, configuration and matching initial UI |
| snippets/sb-bra-pack-config.liquid | The verified sports-bra catalog and approved image mapping |
| assets/theme.js | Only the marked last-visited-product tracking block |
| sections/clx-square-pdp-v10.liquid | Only approved V10 main-benefit markup, under-ATC assurances and their scoped CSS |

Reviewed files are under **after/**. Validate their hashes against DEPLOY-FILES.json and current draft readback. For assets/theme.js, merge only the marked tracker into the fresh live file; preserve every unrelated byte. Its original baseline is sticky-footer/before/assets__theme.js (104,757 bytes, MD5 04145f7c13539dad9ccc7f79a2939c9c); the reviewed tracker appends 2,061 bytes. A historical baseline match does not authorize overwriting later work.

The PDP builders preserve the section schema and all unrelated content. **Do not rerun the earlier protection builder over the newer main-benefit changes.** Do not alter the hero gallery, product offers, product prices, other templates or the main desktop layout. Authoring scripts, QA files and image originals are not theme file uploads.

## Phase 3 — preserve the reviewed behavior exactly

### Cart presentation

- Keep **Your bag / Keep shopping** and the footer pinned. Items scroll between them. Hide only the visual scrollbar; preserve wheel, touch, keyboard scrolling and reachable content.
- The compact **You've unlocked FREE SHIPPING!** bar appears above items only when eligible and scrolls with items. Do not restore the old sticky savings banner.
- Footer order: **Total → Savings → Shipping → Checkout Securely**. Put the existing aggregate struck-through comparison immediately left of payable. Both are **15px**, comparison weight **400**, payable **600**. Savings is a minus amount; Savings/Shipping labels are **#07594b**. Payable appears once, never in the button. A centered decorative white 16×18px lock precedes **Checkout Securely** with an 8px gap; keep that exact accessible label.
- Title every leggings cart row **UltraSculpt™ Leggings**. Keep the existing walking-pose images and $0.00 free-item treatment.
- **Keep shopping** returns to the last same-origin product, including its selected variant. Prefer a valid direct product referrer on normal navigation; use the recorded product through collection/cart/reload routes. BFCache/history restores prefer newer recorded history. Track all product pages, reject external/cart/checkout destinations, tolerate disabled storage and fall back to /collections/all when no valid product history exists.

### Sports-bra offer and fulfillment

- **UltraSculpt™ Sports Bras**, **BUY 1, GET 2 FREE**, **$39.95** with **$69.99** pack comparison, explicit S/M/L/XL, Size chart and **+ Add**.
- Use native product **8065744306227**, handle **ultrasculpt-sports-bras-3-pack**, UNLISTED, with the existing **52 exact variants = 13 supplier packs × four sizes**. Each child ASIN/pack/size is mapped in catalog/shopify-autods-pack-map.csv. Do not recreate the product, rename the old tank or publish the DRAFT reference.
- The catalog has 13 packs; the visible selector recommends **only three**, ranked by first-legging color, color overlap and selected-size availability. No invented color combinations or inferred bra sizes. Keep the compact approximately 150px card and 36px inline controls. Preserve the upsell’s existing supplier-pack hero frame. The added individual bra rows inherit the leggings’ square image sizes: 76px normally, 64px when viewport height is at most 820px, and 56px when height is at most 660px. These are height breakpoints, not desktop/mobile width breakpoints. Use only the approved mapped assets; do not stretch portrait images or invent a pose.
- Adding the offer creates **one real Shopify variant line, quantity 1**, while displaying three customer-facing component rows: one paid and two $0.00. The paid row offer text is exactly **Buy 1, Get 2 FREE**. The $69.99 compare-at counts **once**, producing $30.04 savings once. All Remove bundle links target the same native pack line. AutoDS connection is not performed by this theme package.
- Preserve native server price authority, duplicate-submit prevention, available size validation, identity/quantity/price verification and rollback of only the attempted pack. An unconfirmed rollback must keep checkout blocked until fresh cart verification.
- Preserve the exact supplier cup chart, accessible mobile sheet/desktop dialog, focus trapping, Escape/close and focus restoration. Invent no size ranges.
- All 12 colors are covered. Blue originates from an exact supplier photo, ten colors are generated edits, and White is the explicitly authorized garment-masked manual recolor—not a photographed white sample. Use approved square display derivatives only as mapped in the latest config and audit; retain source provenance. The invalid historical images/individual/grey.png must never be used. Grey's valid source is images/individual/grey-matching-pose.png, and its reviewed square derivative is images/cart-square-grey/grey.png.

### Optional package protection

- Existing nonphysical product **8066080047155**, variant **45331661324339**, **$2.99**, UNLISTED. Do not recreate it or change the old $4.95 product. Do not map this service to AutoDS.
- Default ON for a new eligible cart, with a visible immediate opt-out. The label is **Package Protected** and the short description is **Covers damage, loss & theft in transit.** Celeste L’Amour handles claims.
- Detail copy must be exact: **We've Got You Covered** — **For loss, damage, theft, missing or wrong items, return to sender, and other carrier mistakes.** Then **No-Hassle Replacements** — **Get fast replacements on easily approved claims.** The dedicated UNLISTED service product description has already been aligned with this copy; verify polish-review-20261111/protection-product-description.html and protection-product-copy-audit.json, and do not recreate or reprice the product. The old $4.95 product is unchanged.
- Persist explicit opt-out in cart/local storage. Add exactly one native service line with quantity 1. Remove it when merchandise is removed. Do not add it to an empty cart or beside a legacy protection charge. Keep the $4.95 blocked-handle safeguard and the duplicate-protection guard.
- Reflect confirmed server state, disable checkout during mutations or unconfirmed rollback, and fail closed for unavailable or changed-price protection. Never silently leave a fee after a failed opt-out.
- Exclude the fee from merchandise counts, recommendation matching and free-shipping eligibility. Count it once in payable and its undiscounted value once in aggregate comparison, so it generates **zero promotional savings**.
- Cart reassurance: dollar outline icon and **30-day money-back guarantee**.

### V10 main benefits and separate under-button assurances

- Main benefits are exactly **Tummy Control Waistband**, **Anti-Slip Waistband**, **Ultra-Stretch Comfort**, **Perfect Fit For All**, in that row-major order. Two columns/two rows, each label one line, no clipping. Retain **#009370** outline icons. Type is 12.5px desktop, 12px ordinary mobile, 11.5px at ≤379px; the narrow layout slightly widens column 1 to fit exact wording.
- The separate under-ATC strip is unchanged: **Secure Payments / Customer Support / 30-Day Guarantee / Free Shipping**, four equal columns, maximum two text lines, 24px outline icons **#07594b**. Do not claim 24/7 support.

## Phase 4 — prove the native cart and remaining release requirements

Local layout/behavior simulations, full draft readback and focused native cart verification have passed. Focused real Shopify draft QA passed at 393px and 430px for the four-legging offer plus the Black/Blue/Green sports-bra pack (variant 45330716229683). Four leggings plus default-on protection totaled $117.94; adding exactly one native $39.95 bra pack produced $157.89 and three visual bra rows, with Your bag (7). Opting out of protection produced $154.90 and persisted after reload. Removing one visual bra row removed the whole native pack, returning to $114.95. Final cleanup returned HTTP 200 and an empty cart was verified. No rate limit, checkout submission or order occurred. See polish-review-20261111/qa-draft/results.json. This supersedes the prior 429 gap for this focused cart path only; actual 2/6-legging-tier combinations, all other pack/size combinations and checkout-stage pricing remain release checks.

Run the remaining bounded isolated **CelesteQAbot** release checks, without purchasing. Use the passing four-legging test as a regression baseline:

1. Inspect 320/393/430px and desktop at normal and reduced 480px heights. Verify compact images, all exact labels, no wrap/clipping/overflow, pinned header/footer, scrolling, shipping-bar eligibility, details popup and 15px totals. Keep the original PDP gallery/layout unchanged.
2. For each 2/4/6-legging offer, choose a supported bra pack and explicit size, add through the real UI, and verify /cart.js contains one native $39.95 pack line, quantity 1, while the drawer shows three correct component rows.
3. Verify expected clean cart/checkout totals with protection OFF **$104.90 / $154.90 / $199.90** and ON **$107.89 / $157.89 / $202.89**, before separately eligible tax/discount effects. Check $69.99 comparison and $30.04 savings for the pack counted once.
4. Test protection default-on, explicit opt-out, refresh persistence, empty-cart cleanup, legacy protection collision, rapid taps and network failure; verify no duplicate fee or unconfirmed charged state. Remove the bra pack through any displayed component and verify one backend line is removed.
5. Test Keep shopping via a different product+variant, collection, cart, reload and history. Inspect the theme.js diff to confirm only the marked tracker changed.
6. Recheck native availability/price and child variants; do not set inventory to CONTINUE or change Shopify Functions/discount rules to force success. The bra product is outside legacy B2G1 collection 300378325043; other promotion interactions still need checkout validation. If 429 or another block prevents proof, stop the affected test, record the gap and do not deploy based only on simulations.
7. Resolve the concrete customer-facing policy mismatches before release: current refund policy excludes sale items while these sale bundles promise 30-day money back; shipping policy still says free over $75 while the eligible offers promise free shipping. No policy edits are included in this package.

Existing bra publications include Online Store 142076444723 and auto-enabled Microsoft Copilot 155926724659 / Meta AI 162645049395. Do not claim Online Store-only visibility. A connector removal was blocked against accidental unpublishing; do not bypass it. Owner-admin removal of those optional channels is separate from theme deployment.

## Phase 5 — install live only within current authorization

Prepare the concrete fresh diff, backup manifest, exact six-file scope, final QA results and any unresolved limitations. If the active user instruction expressly asks Claude to deploy these reviewed files live, that authorizes this scope; do not ask again. Otherwise, provide the prepared result for publishing approval under workspace rules.

Once authorized and required actual draft checks pass, upload **only the six reviewed keys** to the freshly identified MAIN theme. Merge the marked theme.js tracker; preserve unrelated edits. Do not publish/swap the draft theme, copy the obsolete tank snippet, deploy Functions, alter inventory/AutoDS, or replace other templates/settings.

Re-read uploaded files and verify hashes/content. Repeat focused live CelesteQAbot cart/add/remove/price/checkout and responsive checks without purchasing. If a regression occurs, restore exact scoped backups; remove a new key only when its backup proves it was absent. Verify rollback. Report live theme ID, files, backups, verification outcomes and links. Commit/push inspected non-secret work according to AGENTS.md and identify repository/branch.
