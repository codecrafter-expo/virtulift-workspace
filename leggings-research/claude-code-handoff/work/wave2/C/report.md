# Wave 2 — worker C report

Reviewer: agent **W-C**. Reviewed 2026-10-12. Slice: `work/wave2/C/assignment.json`,
15 contact sheets (`sheets/sheet-01.jpg` … `sheet-15.jpg`, 20 labelled tiles each except sheet-15 with 10).

Calibrated against `references/frames/1290.jpg` (05 Product-focused hero, Dohn Ash) and
`references/frames/1800.jpg` (13 Social proof, Moon Magic "TRUSTED BY 350K+ HAPPY CUSTOMERS" chip),
both opened at full size before triage.

Every classification below was made from the pixels. No network calls, no downloads, no image
generation; everything came off local disk.

## Counts

| | |
|---|---|
| Units assigned | 290 |
| Units reviewed | 290 (every tile on every sheet) |
| Eligible — kept as entries | 114 |
| Rejected | 176 |
| Opened at full size | 51 |

All 290 codes appear exactly once across `entries` and `rejections` in
`work/wave2/C/classifications.json` (verified programmatically).

Format spread of the 114 entries: 19 Special offer ×62 · 01 Features/benefits ×12 · 08 Lifestyle ×9 ·
17 Press/magazine ×7 · **05 Product-focused hero ×6** · 10 Review/testimonial ×5 · 23 Problem/solution ×4 ·
07 Product drop ×4 · 28 Urgency ×2 · 14 Combination ×1 · 24 Value-based education ×1 · 22 Viral-style UGC ×1.
**13 Social proof ×0.**

Rejection reasons in bulk: 35 units from 22 wrong-entity advertisers; the rest are bike shorts, skorts,
jumpsuits, bras, swim, denim, chinos, wide-leg and barrel trousers, joggers, hoodies, sneakers, baby
and kids clothing, and text-only sale cards with no garment on the pixels.

`days` / `live` below are the provider's recorded run duration and status only — not spend, ROAS,
purchases or profit. Every candidate is labelled **longevity-based candidate**. Any review count,
rating or customer count inside a competitor's creative is that advertiser's **source claim**.

## Ranked 05 Product-focused hero candidates

Six strict matches, from four distinct verified brands. Three are STRONGER, so only one of those can
enter a one-brand-per-set 15.

1. **W1192 — STRONGER**, 629 recorded days, inactive, started 2022-03-21. The cleanest 05 in the slice:
   a tight hero crop of the black seamless legging against dark foliage, STRONGER waistband mark and the
   perforated mesh thigh panel both legible, **zero overlay text of any kind**. Closest analogue to the
   1290.jpg calibration frame. *Recommended STRONGER pick.*
2. **W0799 — ICANIWILL (ICIW)**, 497 days, inactive, started 2024-03-06. Full-length pink Define Seamless
   legging on a bare concrete wall; the only copy is the Finnish ad disclosure, the product line name, a
   new-colours line and the colour name — a textbook short positioning line. Advertiser page is the creator
   Mirva Korhonen (see brand catches).
3. **W0092 — Athleta**, 46 days, **LIVE**, started 2026-08-26. Salutation Pintuck legging fills the lower
   two thirds, pintuck seams readable, and the only text is the product name plus a one-line dancer
   attribution. No offer, no benefit stack. The only currently-live strict 05 in the slice.
4. **W1206 — STRONGER**, 495 days, inactive, started 2023-12-01. Leg-level hero of the black Guardian
   legging with its sheer mesh inner-leg panel, styled with a long puffer and chunky boots against
   concrete. No overlay text.
5. **W1200 — STRONGER**, 587 days, inactive, started 2023-09-29. Close hero of the leopard legging with
   neon waistband and thigh bands; the only text is the STRONGER wordmark.
6. **W0773 — Luveon**, 340 days, **LIVE**, started 2025-11-05 (confidence medium). Blue seamless legging
   fills the frame on a bright plain wall; one handwritten body line plus a small corner price badge
   (39,90 EUR against a struck 69,90 EUR). Kept as 05 because the price badge is a corner element rather
   than the dominant message — demote to 19 if the coordinator wants a stricter line.

Near-05s deliberately **not** promoted, because a price or discount is the operative message:
W0098 / W0100 / W0105 (Athleta Transcend and Salutation studio heroes under LIMITED TIME price lines),
W0479 / W0489 / W0492 / W0496 (Fabletics named-legging price cards with pocket zooms and colour chips),
W0757 (Luveon — the most beautifully styled product shot in the whole slice, a nude 3D-knit legging
draped on a vanity, but its one sticky note reads "Rupture bientôt ! 1+1 offert" so it is 28 Urgency),
W1262 and W1272 (Thrivin — strong ghost-mannequin heroes, but both lead on a drop / new-line hook, so 07),
W1258 (Thrivin Sculpted Flare — three ghost-mannequin views each captioned with a benefit, so 01).

## Ranked 13 Social proof candidates

**None.** Not one unit in this 290-unit slice is a strict format 13: no review count, star rating with a
count, customer or follower count, "trusted by N", Trustpilot or equivalent badge appears as the central
message on a leggings creative anywhere in the slice.

### Demoted near-miss 13s and where they went

| Unit | Brand | What is actually on the pixels | Where it went |
|---|---|---|---|
| **W0765** | Luveon | Four equally weighted yellow sticky notes on two worn leggings: "ADIEU JAMBES GONFLÉES", "CRAMPES ? TERMINÉES", **"PROUVÉ PAR +5000 FEMMES"**, "1+1 OFFERT". The adoption claim is genuinely on the image but is one of four co-equal devices. | **14 Combination**, with `13 aggregate claim (PROUVE PAR +5000 FEMMES)` as a secondary tag. The single closest thing to a 13 in the slice. |
| **W0018** | Aerie | "Since 2006 / 200+ MILLION HAPPY BOOBS" set huge over the model — a textbook 13 composition, opened at full size to be sure. | **Rejected**: the product is a bra and there is no legwear. Worth keeping as a *template* reference for the 13 brief even though it fails the leggings test. |
| W0753 | Luveon | Instagram-story screenshot, one named account's handwritten thank-you. | 10 Review/testimonial (+ 22 UGC). One person, not an aggregate. |
| W0785 | Luveon | "SARAH A PERDU 8CM DE TOUR DE CUISSE EN 21J". | 10 Review/testimonial. One named person's result claim. |
| W1265 / W1266 / W1268 | Thrivin | Forum-thread screenshots where one peer recommends the brand (three variants). | 10 Review/testimonial (+ 23, + 22). A single peer recommendation, not collective adoption. |
| W0987–W0993 (7 units) | Peachista | "health" masthead, standfirst, author avatar, publisher name and a published date over the product shot. | 17 Press/magazine. Publication treatment, not an aggregate count — and the masthead is the advertiser's own styling, **not** verified editorial coverage. |
| W1282 / W1285 | Thrivin | "The Shorts Everyone's Wearing. There's a reason they're everywhere." / "Everyone Has These." | **Rejected**: vague collective-adoption phrasing with no number, and both products are bike shorts. |
| W0092 / W0093 | Athleta | "Worn by, Nikisha Fogo, Principal Dancer, SF Ballet". | 05 / 08 with a named-dancer endorsement tag. One named endorser, not an aggregate. |

### Aggregate claims that are in the copy but NOT on the pixels

Same pattern as wave 1's AYBL and FIERCEPULSE. Verified by opening each at full size:

- **Luveon W0783** — primary text claims "le legging anti-cellulite préféré de +40 000 femmes"; the image
  is a bare price-drop card (79 EUR struck to 39 EUR) over a stack of three leggings. No number on the pixels.
- **Luveon W0786** — primary text claims "+25 000 femmes soulagées"; the image is a symptom checklist
  ("Fini: varices / jambes lourdes / brûlures / picotements") beside a model. No number on the pixels.
- **Luveon W0781** — copy claims "+20 000"; the image is an illustrated vein diagram with a 1+1 GRATUIT panel.
- **Athleta W0094** — copy claims "the pant with 18k+ five-star reviews"; the image is a 30% off Brooklyn
  Ankle Pant card (and the garment is a woven trouser, so it was rejected anyway).

## Per-brand coverage

35 advertiser pages in the slice. "Reviewed" = units looked at; "kept" = units retained as entries.

| Advertiser page (as listed) | Reviewed | Kept | Formats found |
|---|---|---|---|
| Luveon | 38 | 32 | 01 ×4, 05 ×1, 10 ×2, 14 ×1, 19 ×17, 23 ×4, 24 ×1, 28 ×2 |
| Fabletics | 32 | 24 | 19 ×24 |
| Thrivin Gymwear. | 32 | 20 | 01 ×1, 07 ×4, 10 ×3, 19 ×11, 22 ×1 |
| POPFLEX Active | 30 | 1 | 19 ×1 |
| Athleta | 26 | 5 | 05 ×1, 08 ×1, 19 ×3 |
| Old Navy | 26 | 1 | 08 ×1 |
| STRONGER | 19 | 13 | 05 ×3, 08 ×5, 19 ×5 |
| Aerie | 18 | 1 | 08 ×1 |
| Peachista | 17 | 14 | 01 ×7, 17 ×7 |
| BB Company | 9 | 0 | not found in reviewed sample (wrong entity — Provitalize supplements) |
| Nike | 9 | 0 | not found in reviewed sample (all footwear) |
| Hylo Athletics | 4 | 0 | not found in reviewed sample (running-shoe brand) |
| Bueno Qualitas shop | 3 | 0 | not found in reviewed sample (wrong entity — sneakers) |
| Mirva Korhonen | 3 | 2 | 05 ×1, 19 ×1 — re-attributed to **ICANIWILL (ICIW)** |
| Environmental Progress | 2 | 0 | not found in reviewed sample (wrong entity) |
| MAXL | 2 | 0 | not found in reviewed sample (wrong entity — surface cleaner) |
| The Digital Media Lab | 2 | 0 | not found in reviewed sample (wrong entity) |
| Recosivity | 1 | 1 | 08 ×1 |
| Axios | 1 | 0 | not found in reviewed sample (wrong entity) |
| CFACT | 1 | 0 | not found in reviewed sample (wrong entity) |
| Doctors Without Borders/Médecins Sans Frontières (MSF) | 1 | 0 | not found in reviewed sample (wrong entity) |
| EDITION F | 1 | 0 | not found in reviewed sample (wrong entity) |
| Guardian Property Solutions | 1 | 0 | not found in reviewed sample (wrong entity) |
| It Works For Us | 1 | 0 | not found in reviewed sample (wrong entity — prenatal vitamins) |
| Key Biscayne Independent | 1 | 0 | not found in reviewed sample (wrong entity) |
| Magicwipe | 1 | 0 | not found in reviewed sample (wrong entity) |
| Mountain Rose Herbs | 1 | 0 | not found in reviewed sample (wrong entity) |
| NutShed | 1 | 0 | not found in reviewed sample (wrong entity) |
| Pawras | 1 | 0 | not found in reviewed sample (wrong entity — pet carriers) |
| Safe kitchen guide | 1 | 0 | not found in reviewed sample (wrong entity — cookware) |
| Shelly Bell | 1 | 0 | not found in reviewed sample (wrong entity) |
| The Eye Relief Co. | 1 | 0 | not found in reviewed sample (wrong entity) |
| Tirtyl | 1 | 0 | not found in reviewed sample (wrong entity — hand soap) |
| VCTMS | 1 | 0 | not found in reviewed sample (wrong entity — streetwear merch) |
| WomenStrong International | 1 | 0 | not found in reviewed sample (wrong entity) |

Eleven verified product brands produced entries: **Luveon, Fabletics, Thrivin Gymwear, Peachista,
STRONGER, Athleta, ICANIWILL (ICIW), Aerie, Old Navy, POPFLEX Active, Recosivity.** Recosivity and
ICANIWILL are the two brands this slice adds that are not on the wave-2 roster line-up.

## Brand-verification catches

1. **Mirva Korhonen is a creator page, not a brand.** All three of its units (W0799, W0800, W0801) are
   paid ICANIWILL (ICIW) placements: Finnish "Mainos*" ad disclosures, the ICIW logo on the bra band,
   legging thigh, waistband and socks, and destinations `icaniwill.fi/fi/define` and
   `icaniwill.fi/fi/soft-seamless-release`. The two entries are recorded under
   `brand_verified: "ICANIWILL (ICIW)"`. W0799 is the number 2 ranked 05 candidate.
2. **22 advertiser pages in this slice are wrong-entity matches from a name lookup — 35 units.** Axios,
   BB Company (Provitalize gut-health supplements, 9 units), Bueno Qualitas shop (Kobe sneakers), CFACT,
   Doctors Without Borders/MSF, EDITION F, Environmental Progress, Guardian Property Solutions, It Works
   For Us (prenatal vitamins), Key Biscayne Independent, Magicwipe, MAXL (stainless-steel cleaner),
   Mountain Rose Herbs, NutShed, Pawras (pet carriers), Safe kitchen guide (Kaizen cookware), Shelly Bell
   (Black Girl Ventures), The Digital Media Lab, The Eye Relief Co., Tirtyl, VCTMS, WomenStrong
   International. Each was opened before rejecting and each carries a one-line reason.
3. **Hylo Athletics is a running-shoe brand, not a leggings brand** (4 units). W0623 is flagged as a
   borderline call: a monochrome studio frame of a woman in black tights where the only highlighted item
   is the white running shoe. Rejected as a footwear creative; the coordinator may want to re-rule.
4. **Nike's 9 units in this slice are entirely footwear** (React Presto, React Infinity Run 2, Air Max TW,
   Dunk, Pegasus 41) plus one WNBA social-justice poster. No Nike leggings creative reached this slice.
5. **Peachista's "health" advertorials (7 units) use a publication masthead, a named publisher and a
   publication date as styling.** Classified 17 Press/magazine, with the OCR field explicitly noting that
   this is the advertiser's own layout and not verified editorial coverage.
6. **Thrivin Gymwear runs under five destination hosts** (`thrivin.com`, `uk.thrivin.com`, `us.thrivin.com`,
   `thrivin-gymwear.com`, `uk.thrivin-gymwear.com`). Same brand; counted once as `Thrivin Gymwear`.
7. **Peachista's W0985/W0986 comparison tables are headed "Other leggings brands" but both compared
   garments are mid-thigh bike shorts.** Rejected on the pixels. They are otherwise a clean 16 Product
   comparison template if the coordinator wants the structure.
8. **Thrivin W1283's overlay text is entirely about leggings** ("I'm so tired of leggings that flatten my
   bum out") while the garment worn is a pink bike short. Rejected — the sharpest copy-versus-pixels
   mismatch in the slice.
9. **Luveon's W0750 is named "Legging Short 3D Luveon" and W0754's CTA reads "Découvre le Legging Luveon
   3D"**, but W0750 shows a mid-thigh shaping short and W0754 shows only bare before/after thighs in denim
   shorts with no legging anywhere in frame. Both rejected.

## Other things worth flagging to the coordinator

- **This slice is overwhelmingly offer-led.** 62 of 114 entries are 19 Special offer, and Fabletics is
  24 of 24 offer creatives (2 for $24, 70% off, VIP price cards). If the library needs offer references,
  Fabletics and Luveon are deep; if it needs clean heroes, they are thin.
- **Best non-05, non-13 material for reuse:** W1272 (Thrivin "Meet Outline" — six ghost-mannequin views in
  two Pantone-chipped colourways, a very clean 07), W1262 (Thrivin "HELLO, SPRING" ghost-mannequin on a
  plinth), W1258 (Thrivin Sculpted Flare three-view benefit card), W0763 (Luveon icon-benefit 01 with a
  problem hook), W0987 (Peachista advertorial layout), W1032 (Recosivity — three colourways, street
  setting, no text at all), W0007 (Aerie — four women all in leggings, a genuine group-lifestyle 08).
- **Luveon runs a permanent closing-down / scarcity frame** ("ON DIT ADIEU", "DERNIÈRE CHANCE", "Rupture
  bientôt", "FIN DE STOCK") across ads that have been live 328–402 recorded days. Treat the
  going-out-of-business framing as a creative device, not as fact.
- Near-duplicate families recorded in `secondary_tags`: W0470/W0474/W0481/W0482/W0483 (Fabletics colour
  swaps of one crop), W0489/W0492/W0496 (Fabletics French price-card template), W0098/W0100 (Athleta),
  W1193/W1194 and W1196/W1197/W1198 (STRONGER Archive), W1261/W1264 (Thrivin clearance flat-lay).
