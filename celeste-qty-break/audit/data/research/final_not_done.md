- The Size Guide (Height x Weight fit matrix) does not render on either pack page, deliberately. Halara publishes no matrix for either garment: 163228, the straight pack's counterpart on every axis, returns sizeGuideType=2 with an empty bodySizeGuide for all four length groups probed, and 187337 (plus) returns sizeGuideType=0, which is the type that suppresses the section on Halara's own PDP. The only matrix in the family belongs to bootcut 303582 - a 31 in inseam garment whose rows are Halara BODY-HEIGHT fit groups (Extra Petite..Extra Tall) that Celeste does not sell - so attaching it would assert another garment's fit. It is stored with provenance in audit/data/sizechart/halara_fit_matrix.json and the renderer reads a fit_matrix key off custom.pdp_size_chart_data the moment the owner supplies one. No bands invented.

- Flare's real garment measurements are still unsourced. halara.com has no 'High Waisted Back Pocket Flare Yoga Leggings' counterpart that I could locate (site search returns nothing usable; the bootcut's similarstyles feed lists flare products but none with back pockets, and the feed omits product ids). What flare publishes today are the PLUS product's numbers, inherited through the clone. tools/fix_cloned_size_chart.py therefore removes flare's unsellable 7/8 tab and corrects its EU ladder but deliberately leaves its inseam/outseam untouched and prints them as UNVERIFIED.

- No live push and no live QA run. audit/gallery/qa_sizechart.py --live is written and supported but was not run, because the snippet is not on the live theme.

- The mobile screenshot (audit/shots/sizechart/dev_pk_m_guide.png) failed to upload to Remote Control with a server 504, so on phone/web it is only visible in the desktop app on this machine. The desktop screenshot and the clone diff went through. Worth re-sending later.

- No git add / commit / push, per the task's instruction that the parent commits once at the end. The three files are untracked in the repo (git status shows them as ??).

- The sold-out and unresolved-handle branches are proven by a temporary fixture (documented under verified), but qa_family.py does not run that fixture itself - it would have to mutate config/family.json and push mid-run, which would race the six other agents on this tree. The fixture script lived in the scratchpad and the files were restored and re-pushed.

- Only 390 and 1440 are measured by the QA, as the task asked. 375 is the same two-column branch of the same fluid grid (343px column -> 2 x 165px) and was not separately measured.

- The card photos are the products' existing catalogue frames, chosen by exact colour match on 'Black'. Flare and bootcut have no ghost/product-only renders (bootcut has 0 product-only frames in 140 images), so the four photos are not a matched set - three on-model frames at different crops plus the straight pack's own render. config/family.json supports a per-card photo override for when proper renders exist; none was invented here.

- Nothing committed or pushed to git - the brief says the parent commits once at the end.

- The 'exists but sold out' branch has no live instance to test against: every variant on both pack copies is availableForSale and inventory is untracked. It is implemented and proven only through the snippet's _testSetAvailable QA hook.

- /products/<handle>.js caps at 250 variants, so when the STRAIGHT pack is the jump target its two capped colours (Woodsmoke, Buckskin) cannot be resolved to a variant id. Neither is a plus colour, so the case is unreachable today; when it does arise the tile falls back and the note drops the 'is not made' claim rather than stating something unproven. options[].values is not capped, so the in-range question is still answered correctly.

- No live (--live) run: the published theme's pack template does not carry 'avail' in pk_features, so the snippet is not on the live page yet. qa_avail.py supports --live and will report NOT DEPLOYED until it is.

- No pack photos exist for the plus page: assets/clx-pack-pl-* is 0 files on dev 146164154419, and none of the 11 line-ups in custom.pack_config carries an `image`/`hero`. All 11 therefore degrade to their first colour's model front in slot 1 (9 line-ups start on Black, 2 on Dawn Brown) - recorded under _meta.pack_photos in audit/gallery/role_map_plus.json. That is the designed degrade, not a hole, but the slot is standing in until the image-kit agent delivers.

- The plus page has no DETAILS callout and no fabric card. I deliberately left them empty rather than pointing them at the straight legging's clx-pack-us-details.jpg / clx-pack-us-fabric-card-*.jpg, which are a different garment. Plus packs therefore render 5-7 images against the straight page's 8-9.

- `profile` is absent for every plus colour: the plus shoot has no side-walk profile frame at all. The snippet's CHAIN stands front2 in. I did not invent one.

- I did not change audit/gallery/role_map.json or audit/gallery/qa_gallery.py - not my files. role_map.json is now a third copy of data that lives on the product.

- No images were generated - by instruction. The owner runs the two zips through ChatGPT; phase 2 produces 9 ghost leggings, phase 1 produces 13 pack images.

- refs/celeste/plus/_style-anchors/ is empty on purpose. The plus anchors cannot exist until phase 2 has run. The phase-1 chats name them in a chats[].setup_attach_if_present key that make_kit_zip deliberately does not resolve, so the phase-1 zip is buildable today; PLUS-START-HERE step 5 and plus_jobs.json runbook_delta tell the operator to drop the two best phase-2 finals in there and attach them to each phase-1 setup. Without them phase 1 still runs, just with a weaker anchor.

- Three colours get no reference and no job because they are in no pack preset: Night's Purple, Aura Orange, Grass Grey Green (the last deliberately). If a preset later adds one, re-run tools/plus_refs.py --write then tools/build_plus_jobs.py --write.

- No tile or hero sizing was done, since there are no finished images yet. tools/make_tiles.py is shipped in both zips but its Custom Pack crop constants were measured on the UltraSculpt render; they will need checking against the first plus bag.

- No QC harness run for the plus product - celeste-qty-break/audit/heroqc/ has no plus entry yet. Each job carries its qc block and heroqc's thresholds, but the numeric pass needs the generated files.

- === REQUESTED TABLE: straight-page guarantees the PLUS page does not yet meet (dev theme 146164154419, measured 2026-10-08 13:10) ===

- GUARANTEE (straight page) | PLUS PAGE | EVIDENCE / WHY

- Each pack tier opens on its own pack hero photo (pk-hero-3-a*, pk-hero-6-b*) | UNMET | no clx-pack-pl-* assets exist, so the 3-Pack and the 6-Pack both open on the same catalogue frame 29086872043571. qa_plus check FAILS.

- The Compare Lengths picture and its alt describe this product | UNMET | serves the XS-XL photo clx-pack-us-compare-lengths.jpg and the alt is hardcoded '25-inch vs 27-inch ... 2 inches longer'; plus is 25 vs 28, three inches. qa_plus check FAILS (clx-pack-guide.liquid L29).

- Exactly one current photo on the stage after a Singles round trip | UNMET - and the STRAIGHT page fails it too | 2-3 items keep clx-tcg-cur; elementFromPoint at the stage centre returns the stale single. qa_plus check FAILS; reproduced on pk, whose live file is byte-identical.

- The gallery follows True Classic's slot template per colour (role map) | UNMET | role_map.json and the role block in clx-pack-gallery.liquid are gated on product id 7999863226419, so the plus role map is {} and every tier falls back to product-order photos. Not asserted yet - the role data has to exist first.

- The DETAILS callout and the fabric card are the product's own art | PARTIAL | renders the shared pk-details-default and pk-fabric-default, not plus-specific cards.

- Tile art is the pack's own photography | PARTIAL | all tiles resolve (7 for the 3-Pack, 6 for the 6-Pack, derived from custom.pack_config and asserted) but the art is sliced from catalogue frames; no plus tile JPEGs exist.

- The visible axis label matches custom.pdp_axis_label | UNMET | the metafield says 'Inseam', the row prints 'Length:'. The straight product's metafield says 'Length', so only plus disagrees. Open decision in config/pages/plus-pack.json.

- Colour and length survive the cross-family jump | UNMET (same shape as the straight page's 1X-4X row) | the XS-XL row hrefs are five consecutive variant ids of ONE fixed colour+length (44977043800115, ...832883, ...865651, ...898419, ...931187): size survives, colour and length are reset.

- Singles matches the chosen colour exactly | AT RISK, passes today | singlesSet() in clx-pack-gallery.liquid still substring-matches the alt and this product carries Black AND Hazelnut Black; currently masked by the 6-photo cap, so the qa_plus check passes. It will break the moment the cap rises or Black loses a photo.

- The sizechart / family / avail features render from their own snippets | IN FLIGHT (other agents) | clx-pack-sizechart.liquid went from a 242-byte stub to the full detailed chart DURING this run; clx-pack-family.liquid (227 B) and clx-pack-avail.liquid (278 B) are still stubs, so the XS-XL row and the 4X-unavailable state come from the theme's own PDP code.

- --- UNTESTED on plus (not known-broken, simply no coverage - these live in qa_gallery.py, which another agent owns) ---

- Singles baseline per colour (qa_gallery --baseline: 12 colours x 2 viewports) | UNTESTED | no baseline has ever been captured for the plus product.

- Deeplink ?pack=3 / ?pack=6 never paints the Singles photos before the pack's | UNTESTED | needs the sampler installed before any page script, which is qa_gallery's machinery.

- The 40-random size/length click sampler (the theme never repaints a non-pack set mid-interaction) | UNTESTED.

- The Customize / Your Bundle sheet: one front per colour, the Custom Pack photo, no 80x80 colour chip in the photo strip | UNTESTED.

- The zoom's model-fit note (present on a model photo, absent on a pack photo) | UNTESTED - hover zoom x3 itself IS asserted and passes.

- 'None of our pop-ups appear on the donor PDP' for the live plus PDP 7988999553075 | UNTESTED - qa_guide does this for the two straight donors only.

- --- MET (for contrast) --- widget renders + buy-2-get-1-free membership asserted against the Admin API; TC Size and Length rows at 1440 and 390; the 1X-4X ladder with the W map from the metafield, cross-checked against the owner's own screenshots; the whole price ladder ($139.80 / $209.70 / $23.30 per legging / Save $97 / Save $48) recomputed from the widget's attributes; the pack price holds through four size/length clicks and under Full Length; 4X marked unavailable under Full Length; Bundle & Save shows once; Singles/6-Pack round trip; TC gallery geometry (527px 4:5 photo, 69x87 rail at gap 12, 20x60 arrows 8px in, hover zoom x3); mobile strip pairing and progress bar; Compare pop-up at 620/366 with Escape, backdrop and close; the new detailed size chart's content; desktop sticky gallery and released column width; cart truth at 2/3/4/5/6/7/12 units with and without FALLSALE.

- I did not add plus coverage for the six UNTESTED rows above: they belong to audit/gallery/qa_gallery.py and audit/guide/qa_guide.py, which are not files I own in this run.

- Nothing was applied with --write anywhere: no metafield, no collection, no tag, no theme file, no discount. Both deliverables are gated tools plus the report, as the task required.

- The fit-cue patch was not run even on the dev theme 146164154419. templates/product.buy-2-get-1-free.json is not a file I own and it is push_tc_pack.py's src_template, so writing it mid-run could change what another agent derives.

- Bootcut's cart was not probed by adding units. The discount objects plus collection membership establish the offer definitively, and the house rule caps live-product cart work at read-only price probing, so I did not create a cart on a live PDP. If the owner wants the arithmetic confirmed at the till, audit/price_probe.py does it under the CelesteQAbot UA.

- OCR coverage is bounded, stated rather than papered over: 568 of 678 media were OCR'd; 110 were skipped as swatches under 300px (--min-px). A brand mark inside an 80x80 or 128x128 swatch would be missed, though at that size it would also be illegible to a shopper.

- A clean OCR result means "nothing found at 900px, re-checked at 1600px" - not proof. The two products reporting zero pixel hits (straight pack copy, bootcut) should be treated as unconfirmed rather than cleared.

- offer_type is planned as a DELETE rather than a corrected value. The store only uses 'buy_x_get_y' (203 products) and 'bundle_price' (37), a percentage volume break is neither, and no file on the MAIN theme reads the field - so inventing a third term would put a word in the data that nothing understands. If a surface ever needs it, add a real vocabulary term then.

- Review-count removal needs all four sources cleared together (product metafields, the template settings pair, the rating_bar blocks, and the celeste-product-reviews section with its two CDN CSVs). Three of the four are theme-wide and outside my ownership, so this is reported, not fixed.