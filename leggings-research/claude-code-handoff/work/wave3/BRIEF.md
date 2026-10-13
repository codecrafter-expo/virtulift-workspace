# Wave 3 reviewer brief — all 20 lesson formats, up to 30 references each

Package root (work only here):
`C:\Users\keita\OneDrive\Desktop\.claude\worktrees\leggings-research-30-brands-a2857e\leggings-research\claude-code-handoff`

Waves 1 and 2 reviewed 2,457 creatives across 99 brands and filled two formats.
Wave 3 is the full sweep: a brand pool of ~1,800 advertisers, every one of the lesson's
**20 main formats**, target **up to 30 references each across as many different brands as possible**.

Read `references/FORMAT_GUIDE.md` in full before classifying. It is the authority.

## Rule one: the pixels decide

**Never classify from the brand name, the provider category, the headline or the ad copy.**
This has overturned real calls repeatedly:

- AYBL's headline reads `5,000+ 5 star reviews`; the image is a bare gym mirror selfie with no text.
- FIERCEPULSE, GORNATION, Luveon, Athleta and SilkSilky all advertise five-figure review counts in
  copy that appears **nowhere** on their pixels.
- Cellumove's `Trustpilot 4.8 | 5000+ reviews` — a perfect format-13 lockup — is over **bike shorts**.
- Girlfriend Collective's `4,000 ★★★★★ REVIEWS` is over a **sport skort**; Aerie's
  `200+ MILLION HAPPY BOOBS` is over a **bra**; the cleanest 13 construction found anywhere was
  selling **mushroom tinctures**.
- Dog and Country's provider category says "pet supplies"; the ad is branded leggings.
- Halara creatives captioned `TUMMY CONTROL` turned out to be wide-leg trousers, denim jeans,
  cuffed joggers and a straight-leg buttoned trouser. Eight such calls were overturned.

Your slice contains many wrong-entity name matches (fine art, food delivery, travel, supplements)
and many real apparel brands with no leggings in their window. **Reject them — but only after
looking.** Equally, a genuine leggings ad may never use the word.

**Eligible:** leggings, athletic tights, compression tights, yoga pants, flared/cropped-flare yoga
pants, leggings-cut base layers, shaping *tights*, jeggings (skin-tight, no fly/belt loops).
**Not eligible:** bike shorts, loose joggers, wide-leg or straight-leg trousers, denim jeans,
jumpsuits, dresses, skorts, sports bras alone, shaping *shorts*, bodysuits, hosiery/pantyhose.

## Rule two: judge eligibility and format separately

A creative can be a textbook example of a format and still fail because of the garment. Decide
"is this leggings?" first, then "which format?". Never let a strong format pull a non-leggings
garment through.

## The 20 formats

Identify by the dominant visual device. One primary format, plus secondary tags.

| # | Format | The defining visual |
|---|---|---|
| 01 | Features / benefits | Multiple explicit benefits attached to the product — arrows, leader lines, icon rows, checkmarks |
| 02 | Benefits (Notes) | A recognisable iPhone Notes interface or unmistakable informal note/checklist treatment. An ordinary benefit list is 01 |
| 03 | Ingredients | Composition callouts — for apparel, fabric/knit/construction named as composition |
| 04 | VIP list | Member/customer-only exclusivity is the central message. A general sale is 19 |
| 05 | Product-focused hero | Product dominates a clean or styled backdrop, minimal competing text |
| 06 | Simple product carousel | Multiple swipeable cards. **See the pipeline limit below** |
| 07 | Product drop | New release, restock, launch-date or "first-ever" messaging |
| 08 | Lifestyle | People wearing it in a recognisable real setting; the setting carries the ad |
| 09 | PR / review | Product plus an attributed third-party reviewer |
| 10 | Review / testimonial | One specific customer quote drives the creative |
| 11 | Samples / trial / welcome kit | Trial contents or an introductory kit |
| 12 | Google screenshot | Search bar / search-results styling |
| 13 | Social proof | **Aggregate** adoption or trust is the dominant on-image device: review count, rating with a count, customer/follower total, "trusted by N", trust badge |
| 14 | Combination | Several devices genuinely co-equal. Label the actual mix |
| 15 | #1 best seller | Prominent bestseller or sales-ranking claim |
| 16 | Product comparison | Side-by-side products, prices or aligned feature rows |
| 17 | Press / magazine | Editorial layout with a publication masthead as the centrepiece |
| 18 | Bundles | Multiple units with pack/value messaging |
| 19 | Special offer | A discount or quantity promotion is the loudest element |
| 20 | Gift | Product presented for a recipient or occasion |

Closing-funnel approaches may be used as secondary tags: 21 founder story, 22 viral-style UGC,
23 problem/solution, 24 value-based education, 25 before & after, 26 product demo,
27 still-interested/reminder, 28 urgency.

**Boundaries that decide most disputes:** one person's quote is 10, aggregate adoption is 13, a
publication is 09/17, a sales ranking is 15. Multiple benefit arrows are 01, not 05. A large
discount is 19, not 05. A real-life setting is 08, not 05. When two devices are genuinely
co-equal, the answer is 14 with secondary tags — not a stretched primary.

**Carousels are fully captured.** Every card of every carousel ad has been downloaded in order,
with each card's own headline, description, link description, title and CTA preserved. A carousel
unit appears in your sheets as a **filmstrip**: one wide tile with the cards left to right, labelled
`card 1/N`, under a dark header saying CAROUSEL. That strip is a derived review aid — the original
card images are stored individually and are the real assets.

So judge a carousel as a whole ad: read the cards in order and classify the sequence, not the first
frame. Formats that only make sense across cards (06 Simple product carousel, and often 16
Comparison or 01 Features spread over cards) are now genuinely evidenceable. Use 06 when the cards
are straightforward product photographs across styles, colours, angles or variants; if the sequence
is doing something else — a benefit per card, a comparison, a before/after — classify that instead
and tag `carousel` as secondary. Note in `why` how many cards you saw.

## Method

1. Read every contact sheet in your slice, tile by tile. Triage: leggings / not / needs a look.
2. **Open at full size** every unit you intend to classify as one of the scarce formats —
   02, 03, 04, 06, 09, 11, 12, 13, 15, 16, 17, 18, 20, 21, 23, 25, 26, 27, 28 — and every 05 or 01
   you would put forward as a best example. Thumbnails hide badges, star rows, review counts and
   hemlines, which is exactly what these calls turn on.
3. Record every unit exactly once, in `entries` or `rejections`, with a reason.

## Keep everything

The user wants the whole reviewed corpus retained, not only the winners. A leggings creative that
is genuinely format 19 but not a top-30 pick is still a full entry with its real format. Only
non-leggings or non-ad material goes to `rejections`.

## Copy fields on carousels

A carousel's cards each carry their own copy. `link_description` **does exist at card level**, even
though single-image ad records have no such field. When you quote copy for a carousel, say which
card it came from. Never merge card copy into the parent ad's `primary`/`headline`.

## Evidence language

`days` / `live` are the provider's recorded run duration and status — never spend, ROAS, purchases
or profit. Label everything **longevity-based candidate**. Any review count, rating, customer total
or endorsement inside a competitor creative is **that advertiser's own source claim**, never a
verified fact and never a claim Celeste may make. Flag health, medical or drug-comparison claims in
a `claim_warning` field.

## Hard rules

- **No API calls, no network, no downloads, no image generation.** Everything is on local disk.
- Write ONLY `work/wave3/<YOUR LETTER>/classifications.json` and `.../report.md`.
- Copy `headline` and `primary` byte-for-byte from `assignment.json`. Missing = `null`. Never
  paraphrase, translate or invent.

## Output

```json
{"agent":"W3-A","reviewed_at":"2026-10-12","units_assigned":0,"units_reviewed":0,
 "entries":[{"code":"V0007","id":"...","brand_listed":"...","brand_verified":"...",
   "brand_evidence":"destination host / on-image logo","leggings":true,
   "leggings_evidence":"what you actually saw","primary_format":"05","format_name":"...",
   "secondary_tags":[],"confidence":"high","why":"tied to what is visible",
   "visible_text_ocr":"manual OCR: ...","claim_warning":null,
   "days":0,"live":true,"started":"","evidence_label":"longevity-based candidate",
   "reviewed_full_size":true}],
 "rejections":[{"code":"V0101","reason":"sports bra and bike shorts only","reviewed_full_size":false}]}
```

`report.md`: counts (assigned / reviewed / eligible / rejected / opened full size); your best
candidates **per format** with a one-line reason each; formats you found **zero** of, stated as
`not found in reviewed sample`; brand-verification catches; and any judgement calls you want
overruled.

Be conservative and exact. A short honest list beats a padded one — every entry has to survive an
adversarial verification pass.
