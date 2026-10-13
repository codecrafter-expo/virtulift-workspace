# Wave 3 reviewer S104 — report

Reviewed 2026-10-13. Package root: `leggings-research/claude-code-handoff`.
Slice: `work/wave3/S104/assignment.json`, 15 contact sheets, 20 tiles each (sheet 15 holds 18).

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (entries) | 3 |
| Rejected | 291 |
| Opened at full size | 16 (3 entries + 13 rejections that turned on a hemline, a toe seam or a garment I would not call from a thumbnail) |
| Distinct advertisers in slice | 14 |
| Distinct advertisers surviving | 1 (Born Primitive, reached through the Knight Time Training athlete page) |

This is a low-yield slice. Eleven of the fourteen advertisers sell something that is not a lower-body
garment at all — reformers, cold-plunge tubs, lifting shoes, socks, headwraps, a workout app,
protein powder. Of the three apparel advertisers, two sell excluded garments.

## Entries, by format

### 06 Simple product carousel — 3 of 3 entries

All three are the same creative under three ad records.

| code | brand (verified) | days | live | started | why it is the best example |
|---|---|---|---|---|---|
| **V14139** | Born Primitive | 104 | no | 2024-10-09 | Longest recorded run of the three; eight cards, eight straight legging photographs across colourways and angles with no text burned into any frame — the cleanest 06 in this slice. |
| V14140 | Born Primitive | 100 | no | 2025-04-04 | Same eight cards, re-run six months later; useful as repeated-use evidence, not as a second reference. |
| V14141 | Born Primitive | 76 | no | 2025-01-22 | Same eight cards again. |

Card order as I read it: 1 brown textured legging in profile mid-stride · 2 black honeycomb-textured
legging rear view · 3 dusty-pink legging on a seated lunge · 4 pale-blue legging with matching bra on
rocks · 5 burgundy floral-print legging mid-stride · 6 burgundy floral beside a brown scrunch-seat
legging, rear view · 7 sage-green legging standing beside a kettlebell · 8 brown legging running by
water. No benefit callout, no price, no star row, no before/after — the sequence only lets a shopper
scan colour and angle, which is the 06 definition. Secondary tags: `carousel`, `07` (the card
headline reads `NEW FALL 2024 COLLECTION`, a release hook, but that wording is card copy and does not
appear on the pixels, so it does not displace 06).

`evidence_label` on all three: **longevity-based candidate**. 104 / 100 / 76 recorded days, all
currently not live. Nothing here is spend, ROAS or purchase evidence.

Duplicate group `S104-BP-FALL24-LEGGINGS`: the eight card images are byte-identical across V14139,
V14140 and V14141 (same SHA-256 per card). Count this as **one** creative and **one** brand in any
15-ad set; do not let it occupy three slots.

## Formats found zero of

Not found in reviewed sample: **01, 02, 03, 04, 05, 07 (as primary), 08, 09, 10, 11, 12, 13, 14, 15,
16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28.**

The slice does contain textbook constructions for several of these — they just sit over garments that
fail eligibility, which Rule two says is a rejection, not a weak entry:

- **13 / 02 over no garment at all.** `V26727` (SUAVE activewear) is a genuine iPhone Notes screen
  with a white lockup reading `★★★★★ 4.94 out of 5 / Based on 518 reviews`. It is the cleanest
  social-proof-inside-a-Notes-interface I saw anywhere in this slice — and there is no product in the
  frame whatsoever. Rejected.
- **16 over bike shorts.** `V26726` (SUAVE activewear) is a perfectly aligned `US VS THEM` four-row
  feature table, front and back views. The garment is mid-rise bike shorts. Rejected.
- **13 over footwear.** `V18448`, `V18449`, `V18453`, `V18459` (Notorious Lift) carry
  `TRUSTED BY LIFTERS WORLDWIDE · 5 Stars · 300+ Reviews · 400,000+ Pairs Sold` and
  `100,000+ HAPPY CUSTOMERS`. The product is a lifting shoe. Rejected.
- **17 over a reformer.** `V10843`, `V10846`, `V10847`, `V10893` (Flo Pilates) are full `VOGUE`
  mastheads with an editorial column. The product is a Pilates reformer. Rejected.
- **12 over footwear.** `V18514` (Notorious Lift) is a Google search-bar mock, `Best shoes for sumo
  deadlifts`. Rejected.
- **25 over a reformer.** `V10912` (Flo Pilates) is a two-up mirror before/after. The product is a
  reformer; the leggings on the subject are wardrobe, not the item sold. Rejected.

I am flagging these so the coordinator can see the gap is a *garment* gap in this slice, not a
scarcity of format constructions.

## Brand-verification catches

- **Knight Time Training → Born Primitive.** The provider lists the advertiser as an athlete page
  categorised `Athlete`. The destination is
  `bornprimitive.com/collections/womens-fall-2024?filter...=Leggings` and the Born Primitive shield
  mark sits on the training shoes in cards 1, 5 and 8. The three entries are recorded under **Born
  Primitive**, which is also how they should be deduplicated against any other slice that caught
  Born Primitive directly.
- **Lifeofreillyyy → Athleta.** Provider category `Personal blog`; destination
  `athleta.gap.com` / `athleta.gapcanada.ca`. Rejected on garment, not on brand — the cards show
  loose wide-leg flowy black trousers with a draped hem, not leggings. Worth noting because an
  Athleta leggings ad would be eligible; these four are not.
- **Tianna M.K Shefsky → Paragon Fitwear.** Provider lists a personal name; destination is
  `paragonfitwear.com/pages/lifttech-shorts`. Garment is shorts. Rejected.
- **Flomoneyyy → White Fox Boutique.** Provider category `Model`; destination
  `whitefoxboutique.co.uk/collections/formal-dresses`, and all nine cards are one pale-blue cut-out
  maxi dress. Rejected.
- **Gymverse, Gymwrap, Ice Barrel, FALKE SA, FITNESSNORD, Moveaddict, Notorious Lift, Flo Pilates**
  all match their listed identity; none of them sells a lower-body garment.

## Judgement calls I want overruled if the verify pass disagrees

**1. CurveBaby — all 26 units rejected as hosiery. This is the single call that moves the most volume
in my slice.**

CurveBaby's whole window is one product line, sold under names that mix both words: the destination
handles read `women-fleece-lined-leggings-sheer-fake-translucent-pantyhose-thermal-high-waisted-footed-opaque-tights`
and `viral-one-seam-shaping-fleece-leggings`, and `product_category` flips between
`Thermal Leggings`, `fleece lined leggings`, `shapewear hosiery` and `insulated hosiery` across
neighbouring records. So the metadata will not settle it. I opened six at full size and judged the
pixels:

- `V6921` — sheer black leg, pointed toe inside a stiletto, callouts reading
  `Looks like sexy stockings` and `Invisible One-Line Crotch Design`.
- `V6918` — a hand stretching a sheer panel, a bare-foot pointed toe in a second panel, and a
  close-up of a nude crotch gusset being pulled open.
- `V6911` / `V6908` — high-waist compression band over a leg sheer enough to read skin tone through
  the thigh; the plus-size model's bare toes come out of the end of the garment.
- `V6904` — four shade swatches (`VANILLA (LIGHT)` through `ESPRESSO (DEEP)`) worn as bare-leg
  illusion, footed, with the model's toes visible.
- `V6920` — product inset showing the crotch gusset panel of a footed pantyhose.

Footed, gusseted, sheer, styled under skirts and dresses and with heels: that is pantyhose, which the
brief names as excluded, and the brief's eligible `shaping tights` entry does not stretch to cover a
bare-leg-illusion hosiery product. I am confident, but I am recording it loudly because a different
reader could read `shaping tights` the other way, and it would flip 18 units (the 8 CurveBaby bra /
lingerie / brief units stay rejected either way).

**2. Flo Pilates — 89 units rejected although leggings are in a large share of the frames.** The
advertised product in every one is the reformer board or the app; models wear leggings as wardrobe.
I treated "is this a leggings creative?" as "is the legging the thing being sold?" If the sweep
instead wants leggings-visible-in-frame, this slice would swing by roughly 25 units — but those would
be references to a reformer brand's styling, not to a leggings advertiser, and I do not think that
serves the brief.

**3. Entries V14140 and V14141 are kept as full entries, not folded into V14139.** The brief says keep
everything and record every unit once with its real format, so all three are entries. They must not
be counted as three distinct references.

## Method notes

- Every tile on all 15 sheets was read. Triage was by sheet, then full-size opens for anything whose
  call turned on a hemline, a toe, a garment type or a scarce format.
- Full-size opens: V14139 (strip + cards 1 and 5), V14141 (strip), V6904, V6908, V6911, V6918, V6920,
  V6921, V10921 (strip), V14673 (strip), V14675 (strip), V18439, V18512, V26726, V26727.
- No network, no API calls, no downloads, no image generation. Everything read from local disk.
- Copy for the three entries: parent `headline` is an empty string and `primary` is `null` in the
  source. I recorded them as `null` rather than inventing them, and kept the per-card copy in
  `visible_text_ocr` with the card numbers it came from, un-merged from the parent fields.
- No health, medical or drug-comparison claim appears in any unit I kept, so `claim_warning` is
  `null` on all three entries. (Flo Pilates copy does carry body-composition claims —
  `Say bye-bye to belly fat`, `Results In 14 Days OR Your Money Back!`, `99% of women who try Flo for
  14 days say they see a visible difference` — but those units are rejected, so they never reach the
  library.)
