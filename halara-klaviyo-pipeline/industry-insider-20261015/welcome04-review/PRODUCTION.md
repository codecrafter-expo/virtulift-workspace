# Welcome Email 4 — Fit and details

Standalone Klaviyo template **TREbDB**. Subject: **Find your fit. Your second pair is free.** Full mobile review: `REVIEW.html`. Welcome 03 design was accepted by the user and remains unchanged as the third email, template **UG8vLe**. Its exact HTML hash and acceptance are recorded in `../welcome03-review/approval.json`.

## Purpose and composition

Email 3 supplied selected store-review evidence. Email 4 helps a new subscriber evaluate the garment and select their two pairs: editorial hero, early BOGO CTA, waistband and pocket close-ups, three-step fit guide, three neutral color illustrations, short questions and answers, closing offer, service and legal footer. The approved Email 3 typography, narrow margins, live overlaid headline, dark buttons and cream service area provide continuity. No artificial deadline, fabricated performance proof or fit guarantee.

Offer and selector facts were checked on the live product page using CelesteQAbot: Buy 1, Get 1 Free, two pairs for $49.95, free shipping; six colors; XS–XXL; 7/8 or full length. Both pairs share the chosen size and length. The email links to the size guide rather than inventing measurement ranges or personalized sizing advice. Product CTA destination remains the user-selected `ultrasculpt-everyday-legging-b2g1f-49-95` page. Storefront aggregate review counts and free-return wording are not reused as new email claims.

## Assets and generation

`assets/editorial-hero.png` was generated with the built-in image tool. The new seated model and courtyard composition distinguish Email 4 from Email 3's standing lifestyle image. Inspected product references: Carbon rear/side garment construction and Hot Fudge front construction, from the existing product gallery. The prompt preserves Carbon color, broad high waistband, side pockets and full-length silhouette. `generation-prompt.txt` contains the exact production prompt. This is illustrative brand artwork, not customer evidence.

`editorial-assets.json` records the uploaded image ID, public URL and SHA-256. Original generation file: `C:/Users/keita/.codex/generated_images/01a14086-8130-78a2-b387-fe5d22b8c836/exec-dccafa65-a6a9-456d-a380-b7223919fb62.png`. The product close-ups reuse Hot Fudge gallery images 7 and 8 from `../welcome02-review/image-selection.json`. The three-color cutout row reuses Email 3's uploaded illustration. No customer quotes or photos were repeated in this email.

## Implementation and checks

`build_welcome.py` preserves the approved third email, verifies its acceptance hash, and builds separate fourth-email HTML/plain text/creative metadata. Hero uses live headline text with fixed responsive heights and a VML fallback. `save_draft.py` locates the exact template name or uses its receipt ID, saves the ID immediately after creation, and renders through Klaviyo. `verify_review.py` compares remote HTML/plain text, verifies four destination links using CelesteQAbot, and downloads the official opening preview. `browser-qa.json` records the complete mobile/desktop inspection.

Scope: standalone draft only, not attached to or activated in a flow; no sends. Browser and Klaviyo rendering do not establish inbox-client compatibility or checkout redemption. Address and preference/unsubscribe links resolve at send time and use placeholders in preview. The official preview PNG shows only the opening 1000px; the full mobile review page includes every section.
