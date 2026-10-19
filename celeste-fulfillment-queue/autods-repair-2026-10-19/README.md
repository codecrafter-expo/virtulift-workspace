# AutoDS repair — 19 October 2026

## Current task: Pocket Legging #1189 and #1206 — prepared, not connected

The live product **7988997128243** remains unchanged at its existing URL. Both AutoDS lines remain **Unmonitored**. Their Shopify variant IDs, Pink Power / 7/8 Length / L **44935881916467** and Blackberry Cordial / 7/8 Length / S **44935882178611**, are absent from AutoDS's cached 100 of 200 variants.

A draft backup **8021182611507** has been created and verified: 200 variants, 178 media entries and 49 metafields. Its title, description, options, prices, inventory settings, media assignments, SEO, template, collections and metadata match the original, excluding new IDs/handle/status. Judge.me's newly generated widget metadata was restored to the original value; existing review counts were preserved. The backup is DRAFT and unpublished.

The prepared repair retains the original's first 98 variants plus the two required variants, for 100 total. All seven product lines found across 171 accessible noncancelled orders use retained IDs. Historical read_all_orders scope was not independently verified. The copy would receive the existing live URL; the original would receive the same handle suffixed with `-prior-to-10-19-2026`. **The split and deletion have not been applied.** Specific approval to delete the other 100 original IDs is pending. Their options remain preserved on the draft, but deleted original IDs cannot be restored.

| Order | Amazon candidate | Selected fit | Current state |
|---|---|---|---|
| #1206 Blackberry Cordial / S | CRZ YOGA SecretSculpt, Deep Purple, [B07SM44ZVP](https://www.amazon.com/dp/B07SM44ZVP?th=1&psc=1), $32.00 | Small US 4–6, 25-inch inseam, waist 26.5, hip 37 | In stock when checked; close darker purple, side pockets and hidden scrunch verified. Not mapped. |
| #1189 Pink Power / L | IUGA PowerTight, Pink Power, [B0FTVQ5VY6](https://www.amazon.com/dp/B0FTVQ5VY6?th=1&psc=1), $26.99 | XL, 26.6-inch inseam, waist 31.5–34.5, hips 40–42.5 | In stock when checked; side pockets and hidden scrunch verified. Fit exception pending. Not mapped. |

The ordered Large's chart is waist 31–33.5, hips 40.5–43 and inseam 25 inches. IUGA XL is a closer body-measurement match than IUGA Large, but its inseam is 1.6 inches longer. This exceeds the earlier #1167 fit exception and awaits the user's specific decision. The ordered Small's chart is waist 27–28, hips 36.5–37.5 and inseam 25 inches.

No AutoDS supplier source changes, purchases, manual status changes or support contact occurred for these two lines in this preparation. The live landing page and theme remain untouched. Full evidence and the exact keep/delete lists: [backup and proposed split](pocket-backup-and-plan.json), [progress](pocket-progress.json), [order status check](pocket-orders-before.json). Local PNG evidence: `pocket-pink-iuga-chart.png`, `pocket-pink-iuga-xl.png`, `pocket-purple-crz-size-chart.png`, `pocket-purple-crz-small.png`.

## Previous completed product: #1167 connected and Pending

Verified around 14:45 EDT on 19 October 2026. The merchant approved the closest available Amazon blue. Sunzel Sunzfly **Midnight Blue / 28-inch Inseam / Medium**, child **B0FF1SVWMY**, was selected after checking its color photographs, pockets, hidden scrunch and selected length/size. It is somewhat darker than Vallarta Blue. Amazon showed $29.99 and in stock. Its Medium body chart lists a 29-inch waist and 39-inch hip; the shared chart's generic 25-inch inseam conflicts with the selected 28-inch option, which is also confirmed in the AutoDS supplier selection. This discrepancy is recorded in the order note.

The three-row connection returned **Import Successful**. The persisted AutoDS product editor shows exactly three variants, all **IN STOCK**:

| Shopify color, Full Length/M | Amazon child | Supplier selection | Order status |
|---|---|---|---|
| Hot Fudge | B0D9RYWVKD | Sunzel Seal Brown, 28-inch, Medium | Pending |
| Vallarta Blue | B0FF1SVWMY | Sunzel Midnight Blue, 28-inch, Medium | Pending |
| Pink Power | B0F6LW5V4W | IUGA Hot Pink, Standard, Medium | Pending |

All three existing #1167 order lines automatically changed from Unmonitored to **Pending**, and their Product editors confirm Amazon/United States plus matching Buy Product ID and Buy Variant ID. No purchase or manual fulfillment/status change was submitted. No AutoDS support contact occurred. The import enabled product stock/price monitoring; both were restored to the previously inspected off settings and verified. Auto Order retains its existing on setting.

The live copy **8021032337459** exactly matches its pre-connection Admin snapshot, including its existing handle, 200 variants, 169 media entries, options, prices, settings and metadata. The original keeps the three ordered variant IDs and $39.95 prices at its dated handle. AutoDS did alter the original's vendor apostrophe, media count (169 to 100), and inventory tracking/policy (untracked/CONTINUE to tracked/DENY); those changes did not affect the live copy. Existing Shopify order lines still refer to the three original IDs and remain UNFULFILLED, as expected before purchase. No theme changes were made. Rendered storefront/checkout parity was not re-tested.

Evidence: [completed connection receipt](everyday-connected-2026-10-19.json), [final order statuses](everyday-orders-connected.json), and local screenshot `everyday-three-variants-connected.png`. The remaining six lines on the other four products have not been repaired by this connection. The attempt history below is superseded by this result where it describes #1167 as unresolved.

## Latest direction and one-product progress

### Approved three-variant repair applied

The merchant explicitly approved the one-row Pink Power import. It was uploaded and applied. AutoDS first accepted the submission, then failed with **100 Out of 100 Variations Could not be Imported**. The published CSV example confirms the submitted headers and supplier formatting. The one-row import did not bypass the cached-100 mapping requirement. All three #1167 lines were rechecked afterward and remain Unmonitored; the saved pink and brown Amazon URLs persist.

Renew Token was also attempted on the existing Shopify connection. AutoDS returned **5k20rb 1r store was already added**, not a confirmed renewal. No support message or purchase was sent.

The merchant explicitly approved the three-variant repair. It was applied on 19 October 2026 around 14:17 EDT. Copy **8021032337459** is now ACTIVE and published on the same Online Store publication at the existing `ultrasculpt-everyday-legging-b2g1f-49-95-old-version-v2` handle. Its 200 variants, 169 media entries and assignments, 48 metafields, prices, inventory settings, SEO, description, options, template, tags, vendor, product type and collections were compared after publication and match the verified draft. The copied Judge.me data still references the original product ID; no review counts or review content were altered. Rendered storefront, checkout, and third-party app parity remain unverified.

Original **7989623783475** now uses `ultrasculpt-everyday-legging-b2g1f-49-95-old-version-v2-prior-to-10-19-2026`. Exactly 197 approved non-ordered original variant IDs were deleted. The retained IDs are Hot Fudge 44938469572659, Vallarta Blue 44938472030259, and Pink Power 44938472357939, all Full Length/M. A fresh order query confirms all three #1167 lines still reference those original IDs and remain unfulfilled. Before deletion, a paginated audit of all 171 non-cancelled orders exposed by the connector found only these three lines on this exact product; historical read_all_orders scope was not independently verified.

AutoDS resync was accepted around 14:18 EDT. A later fresh view now shows **three variants**, including the formerly missing Pink Power and Vallarta Blue Full Length/M. This repairs the cached variant inventory. Retrying the approved Pink CSV produced import 164207025: **2 Out of 3 Variations Could not be Imported**. Pink now shows IN STOCK in AutoDS, but the product remains Untracked. The UI mapping form successfully retrieved and selected exact Brown B0D9RYWVKD (28-inch/Medium/Seal Brown) and Pink B0F6LW5V4W (Standard/Medium/Hot Pink). With blue unmapped, Connect stays disabled even if only pink and brown are selected. The two selections are an unsaved preview, preserved in the browser; no completed connection is claimed. Proof: `everyday-two-mappings-blue-required.png`. See [applied mutation and verification receipt](everyday-split-APPLIED.json), [exact deletion plan](everyday-split-PREPARED.json), and [complete source/copy backup](everyday-draft-backup.json). Proof: `everyday-three-variants-synced.png`.

Vallarta Blue remains unsourced under the Amazon-only rule. Ewedoos Blue is navy; Sunzel Classic Blue switched to a 21-inch child, while selecting 28 inches switched color; Sunzel Ash Blue/28-inch/Medium is visibly charcoal/navy. OMKAGI Bright Blue was also checked and is visibly too pale. None was assigned as a color match.

See [approved import result](pink-power-import-result.json), [exact proposed reduction](everyday-split-PREPARED.json), and [source/copy backup](everyday-draft-backup.json). Local proof: `pink-power-csv-import-failed.png`, `renew-token-store-already-added.png`.

The merchant now requires **Amazon only**, superseding all earlier Halara fallback instructions below. Work is restricted to one product at a time, currently Everyday Scrunch Legging (7989623783475) and its three lines on #1167.

Two exact Halara order-source links were temporarily saved, then removed immediately when the merchant changed the sourcing rule. Both prior Amazon supplier/US region/ASIN combinations were restored and verified. A third unsaved Halara edit was discarded. Subsequently, the merchant approved the stated small IUGA fit differences. Pink Power / Full Length / M on #1167 now has IUGA Hot Pink / Standard / Medium Amazon child B0F6LW5V4W saved in its order source fields (supplier Amazon, warehouse United States, Buy Product ID and Buy Variant ID). Hot Fudge / Full Length / M now has Sunzel Sunzfly Seal Brown / 28-inch Inseam / Medium, B0D9RYWVKD. Reopening each Product editor confirmed persistence. The Sunzel selected option is 28 inches; its generic chart shows 25 inches for every size, so the note explicitly flags this discrepancy for final supplier-child verification before purchase. All three lines remain Unmonitored because the product connection is unresolved. Those source edits did not change the original catalog; the subsequently approved Shopify split is documented above. No purchase was made and no support message was sent.

A selected-only connection preview still loaded all 100 cached variants; assigning one supplier variant left Connect disabled. Nothing in that preview was saved. The Pink Power CSV targeted its missing SKU directly. After explicit approval it was uploaded and failed, as documented above. The IUGA Hot Pink / Standard / Medium child B0F6LW5V4W has a 27.4-inch inseam, 28-30-inch waist and 37-39-inch hips, and the merchant accepted these small fit differences. Blue sourcing remains unresolved. Amazon supplier defaults were inspected read-only: price/stock monitoring off, FBA and automatic ordering on. A connection must not inadvertently submit a purchase. See [current one-product evidence](everyday-amazon-only-progress.json). Local receipts: everyday-pink-power-amazon-saved.png and everyday-hot-fudge-amazon-saved.png.

## Earlier attempt, before the Amazon-only correction

Status: **incomplete**. No supplier connections were saved, no items purchased, and no orders marked fulfilled. No AutoDS support message was sent; the user explicitly declined support contact.

The Orders tab is filtered to the five exact product IDs and Unmonitored status. It shows exactly nine lines; all nine sell-line IDs and existing buy ASINs were rechecked. This is a viewing filter, not a change to order status.

## What was tested

- Store resynchronization was accepted twice, with integration progress shown. AutoDS still exposed the old 100-variant lists when checked. A resync receipt is not proof of a completed repair; AutoDS documents that a store resync can take up to two hours.
- A reversible test moved Everyday Scrunch's ordered Vallarta Blue / Full / M and Pink Power / Full / M to Shopify positions 99 and 100. All 200 variants, option order, default variant, prices, IDs, inventory fields, handle and content were verified unchanged otherwise.
- AutoDS's reconnect preview continued showing its old first 100 (no Pink Power, and Vallarta only in 7/8). The temporary Shopify ordering test was then restored. A fresh complete query exactly matched the pre-test snapshot.
- AutoDS's untracked reconnect screen required mappings for its 100 displayed variants. No wrong supplier choices were saved.
- Exact Halara source retrieval through the Shopify supplier option returned to Untracked without a connection. No specific error reason was captured. Halara was not a named supported supplier in the list.
- CSV import exposes ProductId, BuyId, Supplier, SupplierRegion and VariantSKU. The initial workflow inspection did not apply a CSV. The later approved one-row attempt failed; partial-variant connection remains unproven.

## Remaining order-level blocks

| Product ID | Order(s) | Remaining problem |
|---|---|---|
| 7989623783475 Everyday Scrunch | #1167, three lines | RESOLVED: all three Amazon variants connected, IN STOCK and Pending. |
| 7989624733747 Sculpt Scrunch Lift | #1186, #1189 | Untracked even though the ordered Carbon and Vallarta variants fall within the first 100. |
| 7844806524979 Sculpt Scrunch Training | #1187 | Untracked; ordered Carbon/M is already within first 100. |
| 7988997128243 Sculpt Scrunch Pocket | #1189, #1206 | Required Pink Power and Blackberry Cordial variants are beyond AutoDS's cached 100. |
| 7990595289139 High-Rise Pocket | #1189 | Shopify order's historical variant 44945502535731 was already deleted before this task. Current equivalent is 45045000962099; AutoDS lacks Majolica and cannot expose a sell-variant relink in the inspected editor. |

See [result.json](result.json) and the earlier [order-to-product map](../legging-audit-2026-10-19/order-product-map.csv).

## Amazon-first source checks

The user permits other brands if color, measurements, length, pockets and scrunch style match, including a different fabric blend. Neither IUGA family checked met the ordered inseams. ODODOS had the correct 25-inch inseam and features, but Charcoal visibly differs from the blue-gray Carbon image. No new Amazon alternative was verified for assignment. This is **not** a claim that no matching Amazon product exists.

A final Heathyoga Horizon Blue check also did not establish a Vallarta Blue match: the displayed shade is brighter royal blue than the original product image. See additional-amazon-check.json.

The prior exact Halara selections remain in [halara-candidates.json](../legging-audit-2026-10-19/halara-candidates.json) solely as historical evidence. They are unpurchased candidates. The current instruction is Amazon only; do not use these Halara links.

## Preserved storefront

The earlier completed split still owns the original ad URL with duplicate product 8020789329971; its dated original is 7990595289139. That earlier ordering test was restored. The separately approved Everyday Scrunch split is documented above. No theme files were edited.

## Next direct repair requirements

A safe reconnect requires both a supported way to map only verified required variants (or a complete verified mapping for the imported set) and correct supplier child IDs. The deleted Majolica order reference separately needs a supported relink. Do not fabricate links, perform further destructive changes beyond the approved repair, purchase substitutes, or mark orders fulfilled to make the status appear resolved. Do not contact AutoDS support unless the user later reverses their explicit refusal.

Evidence files include exact before/after snapshots, rollback safety checks and the cached AutoDS variant text. PNG receipts remain local because the repository ignores PNG files.
