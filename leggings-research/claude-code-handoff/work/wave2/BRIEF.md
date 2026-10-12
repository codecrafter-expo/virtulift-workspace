# Wave 2 worker brief — 56 newly fetched brands (2026-10-11)

Package root (work only here):
`C:\Users\keita\OneDrive\Desktop\.claude\worktrees\leggings-research-30-brands-a2857e\leggings-research\claude-code-handoff`

Wave 1 reviewed 849 units from the old cache. Wave 2 covers everything fetched since: 56 brands that
were not in the cache at all, spanning deliberately different sizes — global (lululemon, Gymshark,
Nike Women, Under Armour Women, Old Navy, Aerie, SKIMS, Spanx, Decathlon, Athleta, Vuori, Alo Yoga),
mid-market (Oner Active, Alphalete, Buffbunny, POPFLEX, TALA, Set Active, Carbon38, Splits59,
Girlfriend Collective, Beyond Yoga, Outdoor Voices, Varley, Lorna Jane, Nimble, CRZ Yoga, Yvette),
and small DTC (Peachista, Frilla, Luveon, Paragon, Thrivin, GORNATION, BoomBooty, Contur, Elastura,
Preggo Leggings, Snoga, Berlook, Sand Cloud, Zasuwa, Bombshell).

## The one rule that matters most

**Decide from the pixels. Never from the brand name, the category field, the headline or the copy.**

This is not a formality — it has already overturned real calls in wave 1:

- AYBL's headline reads `5,000+ 5 star reviews`; the image is a bare gym mirror selfie with **no text
  on it at all**. Not social proof.
- FIERCEPULSE copy repeatedly claims `2200+ 5-star reviews` and `Over 100,000 Leggings Sold!!`;
  opened at full size, **none of those numbers are on the pixels**.
- Cellumove's creative has perfect leggings copy; the model is holding a **sealed poly bag** and the
  garment is never visible. Failed the leggings test.
- Dog and Country's provider category says **"pet supplies"**; the ad is branded leggings.
- Sand Cloud's headline is a competitor comparison and its primary text is a star-rated quote; the
  image is a quiet, text-free crop of a pocket legging — a clean product hero that neither field
  predicted.

Many of these new brands sell far more than leggings. Gymshark, Nike, Old Navy, Spanx, SKIMS, Aerie,
Decathlon and Vuori will have shorts, bras, jackets, shoes, denim, swim and accessories in this set.
**Reject those on sight — but only after you have actually looked.** Equally, a lululemon or Alo ad
may show tights with no word of copy naming them; that still counts.

Leggings / athletic tights / compression tights / yoga pants / full-length leggings-cut base layers
and shaping *tights* all count. Bike shorts, loose joggers, wide-leg trousers, jumpsuits, denim,
sports bras alone, shaping *shorts* and bodysuits do not.

## Your inputs

- `work/wave2/<YOUR LETTER>/assignment.json` — your exclusive slice of visual units (one per unique
  media file; `dup_ids` lists every ad id sharing that exact file). Code prefix `W`.
- `work/wave2/<YOUR LETTER>/sheets/sheet-NN.jpg` — 20 labelled tiles each.
- `references/FORMAT_GUIDE.md` — the 28-format taxonomy. Read it.
- Calibration frames: `references/frames/1290.jpg` = **05 Product-focused hero** (Dohn Ash),
  `references/frames/1800.jpg` = **13 Social proof** (Moon Magic, "TRUSTED BY 350K+ HAPPY CUSTOMERS"
  chip), `1890.jpg` = 14 Combination, `1620.jpg` = 10 Review, `1950.jpg` = 15 Bestseller,
  `2100.jpg` = 17 Press, `1500.jpg` = 08 Lifestyle. Open 1290 and 1800 yourself.

## Priorities, in order

1. **Format 13 Social proof is the binding gap.** Across 849 wave-1 units, three independent
   reviewers found exactly **two** brands with a strict match. An aggregate adoption or trust signal
   must be prominent **in the image**: a review count, a rating with a count, a customer/follower
   count, "trusted by N", a Trustpilot or equivalent badge, or visible collective endorsement.
   A tiny footer star row is weak. One named person's quote is 10. A publication quote or masthead
   is 09/17. A bestseller claim is 15. Co-equal mixed devices are 14 with secondary tags.
   Flag every genuine candidate — this is what the whole task is short of.
2. **Format 05 Product-focused hero**, one per brand. Leggings dominate, clean or styled backdrop,
   minimal competing text, at most a short positioning line. A model is allowed.
3. **Everything else.** Classify every eligible unit into its real format. Do not force a format;
   use `null` with a note when nothing fits.

## Save everything you look at

The user explicitly wants the whole reviewed set retained, not just the top picks. Every unit in your
slice must appear exactly once across `entries` and `rejections`. Rejections need a one-line reason.
Good-but-not-top-15 creatives are valuable and must be kept as entries with their real format, not
discarded.

## Hard rules

- **No API calls, no new network requests, no downloads.** Everything is already on disk. Credits are
  finite and the coordinator owns all spending.
- **No image generation or editing.**
- Write ONLY `work/wave2/<YOUR LETTER>/classifications.json` and `.../report.md`.
- Copy `headline` / `primary` byte-for-byte from `assignment.json`. Never paraphrase, translate or
  invent missing copy. Missing = `null`.
- Open anything that could be a 05 or a 13 at **full size** before committing. Thumbnails hide the
  badges and star rows that separate 13 from 05.
- `days` / `live` are the provider's recorded run duration and status. They are **not** spend, ROAS,
  purchases or profit. Use the label **longevity-based candidate**. Any review count or rating inside
  a competitor's creative is that advertiser's **source claim**, never a verified fact.
- Record on-image text you transcribe in `visible_text_ocr`, labelled as manual OCR.

## Output schema

Same as wave 1:

```json
{"agent":"W-A","reviewed_at":"2026-10-11","units_assigned":0,"units_reviewed":0,
 "entries":[{"code":"W0007","id":"...","brand_listed":"...","brand_verified":"...",
   "brand_evidence":"destination host / on-image logo","leggings":true,
   "leggings_evidence":"what you actually saw","primary_format":"05","format_name":"...",
   "secondary_tags":[],"confidence":"high","why":"tied to what is visible",
   "visible_text_ocr":null,"days":0,"live":true,"started":"","
   evidence_label":"longevity-based candidate","reviewed_full_size":true}],
 "rejections":[{"code":"W0101","reason":"sports bra and shorts only, no leggings","reviewed_full_size":false}]}
```

`report.md` must give: counts (assigned / reviewed / eligible / rejected / full-size); ranked 05
candidates one line each; ranked 13 candidates with a plain statement if there are none; demoted
near-miss 13s and where they went; a per-brand line (brand → reviewed → formats found, using
`not found in reviewed sample`); and any brand-verification catches.

Be conservative. A short honest list beats a padded one.
