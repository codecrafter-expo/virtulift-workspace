# Celeste email rebuild — 15 October 2026

Status: built in Klaviyo as drafts. Activation and sending remain gated on user approval.

## Research actually inspected

- [SKIMS lifecycle board](https://www.figma.com/design/xmgCIy5OOD0tz2QSe8GGhf/Skims?node-id=7515-566): Industry Insider's Welcome & Abandonment Emails page. Visually inspected the January 2026 cart sequence at 12% canvas zoom. First follow-up shown at 2 hours, then 1 day, then 2 days. Strong fashion hero, short recovery headline, individual abandoned item, primary purchase CTA, a smaller related-product row, and compact service footer. The displayed timings are reference observations, not evidence of optimal Celeste timing.
- [Gymshark welcome reference](https://www.figma.com/design/7c3yBQ3OMBcxdWbatkmYCE/GymShark?node-id=6377-83): April 2026 welcome email, shown 3 minutes after signup. Lifestyle hero, large welcome headline, simple CTA, a separate coupon block, brief brand introduction and product/category navigation. Observed WELCOME10 is Gymshark's offer and will not be copied.
- [Gymshark seasonal/product-launch board](https://www.figma.com/design/7c3yBQ3OMBcxdWbatkmYCE/GymShark?node-id=6432-3): visually inspected April 3 and April 13, 2026 launches. One uses a training photograph followed by a concise collection explanation and 3-column product grid; the other uses a close-up shorts hero, brief new-colors explanation, then a 2-column color grid. Build Celeste campaign templates around focused product, color, and use-case stories.

Source portal: https://all.myindustryinsider.com/industries/fashion-apparel. No competitor conversion or revenue data was available. These are design references, not proven performance winners. No competitor pictures, logos, or full copy will ship in Celeste drafts.

## Verified scope

Official API inventory: 10 flows total; 9 email flows containing 32 messages, and 1 SMS-only flow. Seven email flows are live and two are drafts. There is one historical sent email campaign. The 122 saved templates contain archived pre-rebrand, original, v2, and September correction versions; they are not 122 distinct customer-journey messages.

Rebuild scope: 32 email messages mapped one-to-one to the 9 existing email flows; retain their timing, triggers, filters and Smart Sending in new drafts. Add rebuilt reusable birthday (2), VIP (3), and winback (4) templates represented in the existing library, without inventing new flow triggers. Add 8 reusable campaign formats, including a replacement for the historical promotion. Existing templates and original flows remain as the rollback source.

## Truth checks and draft changes

- WELCOME15: Shopify admin verified ACTIVE, $5 off one-time purchase products, once per customer, no end date. Existing 5% wording is stale. Do not claim stacking without a checkout check.
- FRE100: Shopify admin verified EXPIRED, formerly $8 off, ended 2026-10-07T08:41:31Z (04:41:31 EDT). Remove from draft recovery copy.
- Existing flow copies include free returns/exchanges and unsupported sell-out urgency. Use neutral help/fit copy and links to current policies instead.
- Current public return policy: 30 days after receipt to request a return; unworn/unused, tags, original packaging, proof of purchase; sale items excluded. No blanket free-return promise.
- Current public shipping policy says US orders $75+ receive complimentary Standard shipping. Keep draft footer neutral to avoid using a policy claim where checkout behavior has not been checked.
- Current UltraSculpt product description supports high waist, side pockets, four-way stretch, medium compression and listed care instructions. Do not invent technology names or testimonials.
- All storefront verification requests are labelled CelesteQAbot. URLs, response statuses, product JSON and policy text are saved under backup/.

## Design adaptation

Preserve Celeste forest/cream palette and Oswald/Jost intent with email-safe font fallbacks. Use one dominant action, large readable type, generous spacing, actual Celeste product photography, and a short service footer. Alternate photo-led, split editorial, product-detail, plain-note and dynamic-product formats so the sequence does not repeat one composition. Use text-based headings and buttons, not text baked into pictures.

Draft launch gate: user reviews designs; test real event preview data for cart, viewed-product and restock messages; confirm discount behavior and sending audience; explicitly approve activation. Original live emails are not fixed by creating drafts.

## Delivery and verification

- 49 new saved HTML templates: 32 flow-message replacements, 9 reusable lifecycle templates, and 8 campaign formats. Each includes plain text, a preheader, and three subject options in creative-manifest.json. The first subject is attached to each new flow message; campaign subject options are in the review package.
- 9 new draft flows with 32 draft messages. Existing timing, triggers, filters, Smart Sending and tracking settings were preserved. New draft senders consistently use the existing Celeste sender address; two legacy drafts formerly used a different brand domain.
- 66 Klaviyo render cases cover all 49 templates plus empty-event cases for 17 dynamic emails; checkout fixtures include two items. These are synthetic data checks, not real customer previews or inbox delivery tests.
- Saved library HTML/plain text and flow-owned HTML copies are compared with local sources after harmless Klaviyo serialization normalization. Original nine flow definitions/statuses and 32 email-template bodies are compared with their initial backups.
- Desktop welcome layout and mobile split, grid, dynamic checkout, offer, note, feature and photo layouts were visually reviewed. HTML footer links now use explicit high-contrast styles. No cross-client inbox service or live send was used.
- Klaviyo identifiers and links are in DELIVERY.md and klaviyo-receipts.json. Local browser review: REVIEW.html. Render fixtures show a sample address; saved templates use the actual organization address variable.

## Review before activation

Review the copy, photography and subject lines; preview representative real events inside Klaviyo; confirm WELCOME15 redemption/eligibility at checkout; confirm overlap and audience exclusions; then explicitly approve a cutover. Do not activate these alongside their original flows, which would create duplicate journeys. Birthday/VIP/winback content remains reusable templates because no corresponding active flow triggers existed in this account. SMS was outside the requested email scope and is unchanged.

Original live flows still contain the stale offer/policy wording identified above. Draft creation does not repair those active emails. CODE templates are editable HTML, not native drag-and-drop blocks. No emails were sent.

## Individual review update — 2026-10-15

The user requested one email at a time, with more visual design and substance. Welcome 01 is now the only revised email under active review, saved as standalone template WQ5rri; it is not attached to a flow. Its 11 sections follow the observed apparel welcome structure while using Celeste photography, product facts and brand colors. No claim of competitor conversion performance is made.

The user selected Buy 1, Get 1 Free as the main offer. The exact linked page currently presents two pairs for $49.95 and free shipping, six colors, XS–XXL, and 7/8 or full length. Both pairs share the selected size and length. These offer-specific facts supersede the older generic welcome-coupon approach for this revision. Price, availability and policy facts should be refreshed before sending. No checkout redemption test was performed.

The new draft includes a two-product hero, offer and terms, three shopping steps, three product benefits, six color swatches, a two-card color edit, brand introduction, fit FAQs, closing CTA, service links and compliance footer. It deliberately excludes unsupported review counts, testimonials, urgency and blanket free-return claims. Four public destinations returned HTTP 200 with CelesteQAbot identification. Klaviyo HTML and plain text match the local source; Klaviyo render passed. Web-font stylesheet links are removed by Klaviyo, so the saved design uses email-safe fallback fonts. No cross-client inbox testing or sends occurred.

A scoped Shopify collection sample was saved in welcome01-review/catalog-context.json for later emails, including leggings, shorts, tops, joggers, dresses/skirts and denim. This is not a full catalog inventory.

The nine superseded initial draft flows were archived with explicit user approval; archived flags were read back and verified. Their corrected FINAL copies remain draft and unarchived.
