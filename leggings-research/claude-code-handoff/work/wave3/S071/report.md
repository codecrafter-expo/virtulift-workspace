# Wave 3 reviewer S071 — slice report

Reviewed 2026-10-12. Package: `leggings-research/claude-code-handoff`, slice `work/wave3/S071/`.

## Counts

| Metric | Count |
|---|---|
| Units assigned | 294 |
| Units reviewed (every tile on all 15 contact sheets) | 294 |
| Eligible — leggings entries | 7 |
| Rejected — not leggings / not an apparel ad | 287 |
| Units opened at full size | 11 |

Every unit appears exactly once across `entries` and `rejections` (asserted in the build).

Full-size opens covered all 11 units that had any chance of being leggings: V7228, V7229, V7230,
V7671, V8310, V8311, V8312, V8313, V8314, V8315, V15118 — plus 24 individual carousel card files
and 4 filmstrips behind them.

## What this slice actually contains

The slice is dominated by four advertisers that sell no apparel at all:

| Brand as listed | Units | What the pixels show |
|---|---|---|
| Calmi Wear | 100 | A C-shaped magnetotherapy finger ring |
| Lift App: AI Photo / Video Editor | 77 | AI filter output stills (Muppet, Naruto, Vogue cover, Tarot) |
| SweatBlock | 53 | Antiperspirant wipes, roll-on and stick |
| Inspirational Designs | 21 | A men's braided leather bracelet (shop.svanadesign.com) |

That is 251 of 294 units, 85% of the slice, before any judgement call. “Calmi **Wear**” is a
name trap: it is jewellery, not apparel.

Only 4 advertisers in the slice touch leggings at all — Elmy/**Fanka**, Doja/**Oner Active**,
Davis Active and lils.lerch/**Muscle Nation** — and two of those four were rejected on the garment.

## Entries by format

### 06 Simple product carousel — 4 units, 1 brand, 1 creative

- **V8310 / V8311 / V8312 / V8313 — Fanka** (`media/strips/strip_DcF9jz9FQrSx4DL3OA5O.jpg` et al.)
  7 cards, all opened at full size: one pink Body Sculpt 7/8 side-pocket set on a foggy beach —
  rear arms-overhead, front three-quarter, rear wide stance, front crop, standing yoga pose, a
  top-down close-up of a phone going into the side pocket, and a wide bend-over shot. No text of
  any kind on any card. 381/381/381/371 recorded days, all inactive.
  **These four are one creative.** All four share byte-identical card media (same seven SHA-256s);
  V8313 differs only in its destination URL. Counted as four units because the records are four
  ads, but they must not be presented as four references.

### 08 Lifestyle — 3 units, 2 brands

- **V8314 — Fanka**, 4 cards, 366 days. Phone mirror selfies in a commercial gym: dumbbell racks,
  cardio machines, another member in frame. Neon-yellow high-rise leggings, side pocket visible with
  a hand in it on card 4. The strongest 08 in the slice.
- **V8315 — Fanka**, 3 cards, 366 days. Same creator format against a tiled bathroom wall, slate-grey
  leggings. Weaker — the setting carries less.
- **V7671 — Oner Active**, 10 cards (8 images seen, 2 video cards with no local media), 61 days.
  Styled outfit looks in a cafe, a gym studio, at breakfast, in a street doorway and a marble
  bathroom. Mixed collection: flared yoga pants on cards 1–2, leggings on cards 8–9, a short
  unitard on card 3, hoodie-and-tank on card 5.

## Formats found zero of

**Not found in reviewed sample:** 01, 02, 03, 04, 05, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18,
19, 20 — and every closing-funnel approach (21, 23, 24, 25, 26, 27, 28) as a *leggings* creative.

This is a real gap, not an oversight. The slice's only leggings advertisers run untreated creator
photography: **not one eligible unit in this slice carries any on-image text at all** — no badge,
no star row, no review count, no price, no offer, no headline burned into the pixels. There was
nothing for 13 Social proof, 19 Special offer or 15 Best seller to attach to.

Formats 01, 13, 19, 25 and 26 are abundant in the slice — on a *ring* (Calmi Wear), on
*antiperspirant wipes* (SweatBlock) and on a *bracelet* (Inspirational Designs). Textbook
constructions over the wrong product, exactly the failure mode the brief warns about. Examples
deliberately **not** promoted: Calmi V4423 (`5 stars, 20,000+ Happy Customers`), SweatBlock V26853
(`20,000+ 5-STAR REVIEWS`), Calmi V4482 (`Over 18,000 women posting waist results`), SweatBlock
V26833 (`15,000+ FIVE-STAR REVIEWS`), Calmi V4408/V4422 (fabricated CNN “Headline News” layouts),
Inspirational Designs V13301 (`5 STARS!` with four named reviewers). All rejected on the garment.

## Brand-verification catches

| Listed as | Actually | Evidence |
|---|---|---|
| Elmy | **Fanka** | destination `www.fanka.com`, copy names “Fanka body sculpt leggings”, codes VIOLA12 / Meka12 / Dry12 — “Elmy” is a creator/affiliate page |
| Doja | **Oner Active** | destination `uk.oneractive.com`, every card's `headline_raw` and `title_raw` read “Oner Active”, chevron logo on the garments |
| lils.lerch | **Muscle Nation** | destination `musclenation.org/collections/tay-goody-collection` (rejected on garment anyway) |
| Inspirational Designs | **Svana Design** | destination `shop.svanadesign.com` (rejected — jewellery) |
| Skye Wheatley | **The Booty Co** | destination `thebootyco.com` (rejected — skin-lightening gel) |
| Calmi Wear | Calmi (magnetotherapy ring) | the word “Wear” is not apparel |

## Rejections that needed a full-size look

- **V7229 / V7230 — Davis Active.** The filmstrip thumbnail reads as cream leggings. At full size,
  card 2 shows a **cut-out back and no waistband seam**: it is a one-piece open-back
  unitard/jumpsuit, explicitly not eligible. Both units share identical card media.
- **V7228 — Davis Active.** An SMS sign-up offer over cropped torsos. Sports bras and high-waist
  bottoms, **no leg length in frame** — the garment cannot be identified. Rejected as unidentifiable
  rather than guessed through.
- **V15118 — Muscle Nation.** Fitted waistband and seat, but the leg **drapes loose and straight
  from the upper thigh to the floor**. Wide/straight-leg lounge trousers, not a leggings cut and not
  a flare (a flare stays tight to the knee, as Oner Active's cards 1–2 do). This is the same trap as
  the overturned Halara wide-leg calls.
- **Pilates Princess (15 units).** Several tiles show a model's leggings clearly, but the advertised
  product is grip socks in every one. The garment on the model is not the garment for sale.
- **Barre Fitness Academy Brașov (2 units).** Instructors are in leggings; the product is an
  instructor certification course and studio membership. Nothing is for sale as a garment.

## Claim warnings

- **Fanka (all 6 entries), `claim_warning` set on V8310–V8313.** Copy only, nothing on the pixels:
  “butt lifting”, “PowerLift technology that gives our booties an instant 15° lift”. V8313's
  destination URL markets the garment for *“cellulite spider veins postpartum recovery and knee
  support”* — an unverified health/medical claim. The advertiser's own source claim, never a fact
  and never repeatable by Celeste.
- **Calmi Wear (rejected, 100 units) — flagged for the coordinator even though it is out of scope.**
  The pixels carry weight-loss, menopause and pain claims (“LOSE 16LBS BEFORE VALENTINE'S”, “Flattens
  meno belly in just 21 days”, “No Injections”, “Skip Injections”), a **direct drug comparison**
  (“3-IN-1 FAT BURNER WITH OZEMP*C STRENGTH”, “OZEMP*C BENEFITS”), fabricated **CNN Headline News**
  mastheads, and apparent likenesses of named celebrities (V4394, V4403, V4409, V4426, V4431) with
  a red circle drawn on their hand. Nothing here should be reused as a structural reference.
- **SweatBlock (rejected, 53 units)** carries medical framing (“STOP HYPERHIDROSIS”, “Doctor
  Created”, “Dermatologist Recommended”). Out of scope, noted for completeness.

## Judgement calls I want overruled if the verifier disagrees

1. **06 on V8310–V8313 is the only scarce-format call in this slice and it is the one I am least
   sure of.** The cards are seven angles of one product with no text, which is the 06 definition —
   but they are creator photographs on a beach with a model in every frame, so 08 Lifestyle is
   defensible. I set confidence `medium`. If the verifier prefers 08, the slice has **zero** scarce
   formats and that is a clean result.
2. **V8315 is 08 but could be 06.** Three angles of one product; I called 08 because a tiled
   bathroom is a real setting. It is the weakest 08 of the three.
3. **V7671 kept as eligible despite a mixed garment set.** Cards 1–2 are flared yoga pants (tight
   to the knee, flare below — eligible per the brief) and cards 8–9 are plain leggings, but cards 3
   and 5 are a short unitard and a hoodie. If the panel requires a leggings-only sequence, reject it.
   Two video cards could not be viewed, so my read of the sequence is based on 8 of 10 cards.
4. **V7228 rejected rather than entered.** Davis Active does sell leggings, but this particular
   creative does not show a leg. I rejected on what is visible, not on what the brand sells.

## Evidence language

`days` and `live` are the provider's recorded run duration and status only — never spend, ROAS,
purchases or profit. Every entry is labelled **longevity-based candidate**. The recorded durations
here are: Fanka 381/381/381/371/366/366 days (all inactive), Oner Active 61 days (inactive). Any
review count, rating or customer total quoted above is that advertiser's own source claim.
