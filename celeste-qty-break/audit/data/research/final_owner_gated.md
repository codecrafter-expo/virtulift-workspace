- flare 7847409844275 and bootcut 7844806590515 custom.pdp_size_chart_data: repaired payloads are computed and diffed but NOT written. Both are ACTIVE customer-facing PDPs. tools/fix_cloned_size_chart.py is dry-run by default and refuses to write unless BOTH --write and --i-know-these-are-live are passed; it snapshots the current value into backup/ first and read-back verifies. --delete-legacy additionally removes the dead, contradictory custom.pdp_size_chart_body_measurements from both.

- Live theme 146022301747: nothing pushed. The snippet exists only on dev 146164154419. Preview: https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=146164154419&no_popup=1 and .../ultrasculpt-plus-pocket-legging-packs?preview_theme_id=146164154419&no_popup=1

- No metafield was written on anything, including the two UNLISTED copies I was permitted to write. The canonical shape is built in Liquid at render time, so no product data had to change.

- Nothing about this row is on the live theme. snippets/clx-pack-family.liquid exists only on DEV 146164154419. tools/push_one.py refuses a MAIN theme outright and was never asked to write one.

- Preview URLs for the owner: https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=146164154419&no_popup=1 and https://celestelamour.com/products/ultrasculpt-plus-pocket-legging-packs?preview_theme_id=146164154419&no_popup=1

- No metafield, product, discount or collection was written on any product - active or unlisted. The row is read-only against Shopify data.

- custom.pdp_plus_size_links on the straight pack copy 7999863226419 still points at the LIVE donor plus PDP (hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings), not at the plus pack copy. The plus copy already points back at the straight pack, so the pairing is half-wired. Re-pointing it is a metafield write on an unlisted copy, which the brief permits - but that product's page IS live on 146022301747, so the write would immediately change where live 1X-4X shoppers land, onto a pack page that has not been approved. NOT applied. No code change is needed when it is: the snippet reads the target handle from the href.

- Pushing snippets/clx-pack-avail.liquid to the published theme 146022301747. Dev only, per the standing order: stage, send the preview URL, wait. Both dev templates already pass 'avail' in pk_features, and config/pages/*.json deploy.features already lists it, so the live push is a single file through tools/push_tc_pack.py once approved.

- Nothing was applied to a live surface. The snippet is on DEV only. Preview URLs: https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=146164154419&no_popup=1 and https://celestelamour.com/products/ultrasculpt-plus-pocket-legging-packs?preview_theme_id=146164154419&no_popup=1

- No metafield, product, discount or theme belonging to an ACTIVE product was touched. build_role_map.py hard-refuses an ACTIVE owner for --write.

- Nothing was applied to a live surface. The 26 theme asset names the finished images will become (clx-pack-pl-3pack-{top-seller,all-black,core,stealth,classic,earth}.jpg, clx-pack-pl-6pack-{staple,black-light,all-black,classic,earth}.jpg, clx-pack-pl-custom{3,6}.jpg and the matching clx-pack-pl-hero-* set) are recorded in plus_jobs.json under each job's theme_assets. No theme file was written and no asset uploaded - the images do not exist yet.

- custom.pack_config on 8003770712115 says 'Images are added per entry once the clx-pack-pl-* assets exist'. I did not write that metafield even though the product is an unlisted copy I am allowed to write: the plus page config is another agent's surface this run (celeste-qty-break/config/pages/plus-pack.json and theme/snippets/clx-pack.liquid are both modified in the working tree). The name map is in handoff_requests instead.

- Bootcut 7844806590515 (ACTIVE) - 10 metafield corrections prepared and diffed, NOT applied: offer_type (delete), offer_primary_label -> ["Buy 2, Save 10%"], offer_secondary_label -> "Buy 3, Save 20%", offer_quantity_primary 3->2, offer_quantity_secondary 6->3, offer_collection and pdp_promo_collection buy-3-for-99 -> offer-volume-break, promo_text / pdp_promo_text "Mix & Match: 3 For $99" -> "Buy 2, 10% Off | Buy 3, 20% Off", promo_text_short. Run: python tools/fix_offer_metafields.py --diff  then  --write --allow-live. Rollback: --rollback audit/data/defects/SNAPSHOT-offer-metafields-<ts>.csv

- The fit-cue correction on templates/product.buy-2-get-1-free.json. The tool patches it on any unpublished theme with --fit-cue --theme <id> --write and refuses MAIN outright; I did not run --write on ANY theme, including the dev sandbox, because that file is push_tc_pack.py's src_template and another agent is deriving from it this run.

- Removing bootcut from the dead buy-3-for-99 collection, or unpublishing that collection (6 other ACTIVE products are members, 5 of them also carrying promo_text "Mix & Match: 3 For $99"). Needs a collection write.

- Removing/retiring the bootcut product tag "promo: Mix & Match: 3 For $99", which ships in the Klaviyo item payload so email copy can repeat a price nothing honours. Needs a product tag write.

- The store-wide class, from tools/fix_offer_metafields.py --cohort: 96 ACTIVE volume products whose offer_primary_label still says "Buy 2 Get 1 free"; 96 whose offer_secondary_label says "Buy 4 Get 2 Free"; 98 (96 ACTIVE) whose offer quantities say 3/6 instead of 2/3; 13 products (7 ACTIVE) claiming "3 For $99". Bootcut is in five of six buckets - approve the class, not the one product.

- Clearing custom.pdp_rating / custom.pdp_review_count on the two UNLISTED pack copies is within my permission, but I did not do it: on its own it only reveals the template fallback 4.7 (2,385), so it would hide the defect rather than fix it. Reported instead, as instructed.