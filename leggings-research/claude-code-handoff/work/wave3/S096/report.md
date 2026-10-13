# Wave 3 - reviewer S096 report

Reviewed 2026-10-13. Slice: `work/wave3/S096/assignment.json`, 15 contact sheets, 14 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 (every tile on all 15 sheets) |
| Eligible (leggings entries) | 105 |
| Rejected (non-leggings) | 189 |
| Opened at full size | 89 distinct creatives (about 110 image opens including individual carousel cards and zoom crops) - 68 of them entries, 21 rejections |

Eligible units by format: **08** x44, **19** x35, **05** x7, **06** x7, **01** x3, **14** x3, **23** x3,
**04** x1, **13** x1, **28** x1.

Eligible units by brand: **Gymshark** x63, **Luveon** x40, **Fabletics Scrubs** x2.

### A note on `reviewed_full_size` and duplicate groups

Four Gymshark carousels are mass-duplicated across ad IDs with **byte-identical card images**
(the `media/...` card paths match exactly):

- `gymshark-powerinpink-6card` - V12049-V12064, **16 ad IDs, one 6-card set**
- `gymshark-leggings20-4card` - V12109-V12127, **19 ad IDs, one 4-card set**
- `gymshark-chope-son-look-3card` - V12128, V12129
- `gymshark-elevate-3card-studio` - V12132, V12133

I opened one representative strip per group at full size and carried `reviewed_full_size: true` to the
whole group, because the pixels are identical files. Every `duplicate_group` field states this. Of the 63
Gymshark entries only **28 are visually distinct creatives**; a verifier should count them that way.

## Best candidate per format found

- **01 Features / benefits - V15666, Luveon** (`media/7159bd79...png`, 323 recorded days, not live).
  Four hand-drawn arrows from four benefit labels into a folded blue 3D compression legging, Trustpilot
  4.8 / +5000 avis lockup small at the foot. The cleanest arrow-callout construction in the slice.
- **01 runner-up - V12130, Gymshark** (4-card carousel, 167 days). One benefit per card with a leader line
  into the garment; card 1 is a full-length black legging on a white sweep. Shows 01 executed across cards.
- **04 VIP list - V15690, Luveon** (308 days, live). "OFFRE PRIVEE / Reserve aux femmes qui ont de la
  cellulite" plus a padlock chip "CODE SECRET : NOEL20". Community-only access, not discount size, is the
  sell. **Caveat: no garment appears on the pixels** - see judgement calls.
- **05 Product-focused hero - V12092, Gymshark** (276 days, **live**). Cream studio sweep, two models in
  full-length leggings, premium green script "For every move" as the only real line. Textbook styled hero.
- **05 runner-up - V12070, Gymshark** (374 days, **live**). Pink spray-dye set, gym darkened to nothing,
  waistband-to-ankle read, zero text.
- **06 Simple product carousel - V12135, Gymshark** (156 days). Three cards, one identical waist-to-ankle
  product shot of the same seamless legging in black, lilac and navy on white. Nothing else on the cards.
- **06 runner-up - V12139, Gymshark** (7 cards). One grey sweep, one pose per piece, across a camo range;
  valuable because the copy announces a drop and the pixels never do - a 06, not a 07.
- **08 Lifestyle - V12086 / V12093, Gymshark** (292 days, **live**). Woman in full-length black flare
  leggings standing in a working cafe with an iced coffee; counter, stools and customers legible. No overlay.
- **08 runner-up - V12084, Gymshark** (294 days). Runner mid-stride across a city crossing, black
  full-length tights, no text.
- **13 Social proof - V15667, Luveon** (323 days). Green "RIEN QUE DES RETOURS POSITIFS" band, five green
  stars, "4.8/5 AVIS CLIENTS" in the largest type, over a wall of four screenshotted customer comments with
  names redacted, plus the pink legging. The only strict 13 in 294 units.
- **14 Combination - V15677, Luveon** (316 days). Top half is three icon callouts with leader lines into a
  pink legging; bottom half is a pull-quote plus a full screenshotted message bubble from one customer.
  Genuinely co-equal features + testimonial.
- **14 - V9106 / V9107, Fabletics Scrubs** (3 days, **live**). "NEW! Kick Flare Scrub Legging" against
  "$15 SCRUB SET / New VIP Offer" at equal weight: product drop + introductory offer.
- **19 Special offer - V12101, Gymshark** (222 days). "GYMSHARK BLACK VITAL / BIS ZU 70 % RABATT AUF ALLES
  IST LIVE" over a clean grey studio hero of charcoal Vital leggings. Cleanest offer-over-hero in the slice.
- **19 runner-up - V15689, Luveon** (309 days, live). "FIN DE STOCK!" / "1+1 OFFERT" / "39 EUR" / "OFFRE
  PRESQUE FINIE !" over four colourways, legs read hip-to-ankle.
- **23 Problem / solution - V15662, Luveon** (328 days, **live**). Split frame: left states the problem
  ("Varice douloureuse" plus a clinical close-up of a varicose vein, leader line into the model's calf),
  right is the legging on the model. The strongest problem-to-solution layout I saw. **Heavy medical claim.**
- **28 Urgency - V15678, Luveon** (314 days, live). "FIN DE STOCK !" set in the largest type on the frame,
  an availability constraint rather than a date, with the offer block beneath. Flagged below.

## Formats with zero examples in this slice

**not found in reviewed sample**: **02** (Benefits/Notes), **03** (Ingredients), **07** (Product drop),
**09** (PR / review), **10** (Review / testimonial), **11** (Samples / trial), **12** (Google screenshot),
**15** (#1 best seller), **16** (Product comparison), **17** (Press / magazine), **18** (Bundles),
**20** (Gift) as primaries, and closing-funnel **21, 22, 24, 25, 26, 27** as primaries.

Near-misses worth recording:

- **02**: V15681 (Luveon) is four folded leggings on a wooden table with three **hand-written yellow sticky
  notes** - an unmistakable informal note treatment. But the notes carry the offer ("1 ACHETE = 1 OFFERT",
  "OFFRE SPECIALE 24H", "39,90 EUR / 79,80 EUR"), not benefits, so it is 19. Closest thing to a 02 here.
- **07**: three creatives announce newness in **copy only** (V12088 "drops July 31st", V12139 "officially
  dropped", V12131/V12103 "New Elevate"). Nothing on their pixels says new, restocked or dated, so none is a
  07. 07 appears only as a secondary tag (V12092, V9106, V9107).
- **10**: V15676 and V15706 carry customer quotes, but in both the offer block is larger and louder, so they
  are 19 and 23 with a 10 tag. V15677's testimonial is co-equal, hence 14.
- **12**: V12078 is a mocked-up **@gymshark social post** screenshot. A social-feed interface is not a search
  interface, and it shows no leggings - rejected, and specifically not a 12.
- **15**: V9070 (Fabletics Scrubs) is a prominent "#1 BESTSELLER" lockup - a clean 15 - over the **High-Rise
  Wide Leg Scrub Pant**. Format strong, garment ineligible.
- **16**: V15687 shows two aligned, priced options lifted from the product page's offer selector, and V15679
  compares "80 EUR elsewhere" with "pack of 2 at 39,90 EUR"; both are offers first, so 16 is a tag only.
- **20**: V15708 ties three leggings with a red satin gift bow on a Christmas ground - but the headline is
  "OFFRE NOEL" and the chip is "-20% CODE NOEL20", both addressed to the buyer, not a recipient. 19 + 20 tag.
- **21**: V15694 (Luveon) is a textbook founder story signed "Claire / Fondatrice / Luveon" - and it sells
  the **Tee-shirt 3D Sculptant**, not the legging. Rejected.

## Brand-verification catches and rule-one overturns

1. **"Fabletics Scrubs" is 81/83 ineligible, but not 83/83.** The window is scrub tops with wide-leg,
   straight, barrel and drawstring-jogger scrub trousers and scrub jumpsuits. **V9106 and V9107 are the
   exception**: zoomed at full size, the bottoms are tight through hip, thigh and knee with a seamed
   high-rise waistband and a contoured seat (rear inset), flaring only from below the knee, and the pixels
   themselves read "Kick Flare Scrub Legging". Flare leggings are explicitly eligible.
2. **Gymshark's copy repeatedly contradicts its pixels - in both directions.**
   - V12099/V12100: copy is a 70%-off Black Friday pitch; the images carry **no discount text at all**
     (V12099 recorded as 05, V12100 rejected because the crop ends at the hip).
   - V12088: copy announces a dated drop; the pixels are a plain UGC collage, so 08, not 07.
   - V12139: copy says "officially dropped"; no card says so, so 06, not 07.
   - V12073 and V12072/V12096: copy sells "best-sellers"; the pixels are men in shorts and a woman in
     above-knee bike shorts. Rejected, and no 15 claimed.
3. **Gymshark's provider `product_category` is unusable here.** The same 6-card leggings carousel is tagged
   `fire entertainment`, `spicy food item`, `high intensity experience` and `excitement experience` across
   its sixteen ad IDs; V12069 is tagged `security system` and V12072 `fitness books`.
4. **"Gympack" is not apparel.** Mexican gym-bag brand - 50L tactical backpacks, totes, insulated bottles
   and lunch bags. Models wear leggings in some frames; the bag is the product in all 14.
5. **"House Of Workouts" sells a course, not clothes** - Master Trainer / HOW Academy sign-ups. Women train
   in leggings in the background of V12904/V12905; the product is a two-day instructor training.
6. **"The Lift Shop" is a used-truck dealership** (liftedtrucks.com, Lubbock TX) - a wrong-entity match on
   "Lift". **"Escape Motions"** is Rebelle painting software. **"FIT."** is a gym day pass. **"I-RUN"** is
   footwear. **"MioMio Run"** is a running retailer. **"Gabi De"** is lingerie and satin sleepwear.
7. **"spiicymamas" is not the brand**: both carousels land on `feelingirl.com` and every one of the 20 cards
   is the V-Neck Tummy Control Sculpt Bodysuit. Promoted brand is **FeelinGirl**; bodysuits are excluded.
8. **Luveon runs two product lines and only one is eligible.** 40 of 59 units sell the Legging 3D; 19 sell
   the 3D shaping **tee-shirt**. The tee-shirt creatives include the slice's only founder story (V15694) and
   several "+5000 / +50 000 clientes" social-proof lines - all rejected on the garment.
9. **Luveon's proof numbers are unstable across its own creatives**: "+5000 avis" (V15666), "4.8/5 avis
   clients" (V15667), "+10 000 femmes soulagees" (V15662), "+5000 clientes" and "+50 000 clientes" in the
   tee-shirt copy. Recorded as that advertiser's own source claims, nothing more.

## Claim warnings

Every one of the 40 Luveon entries carries a `claim_warning`. The creatives assert, on the pixels:
weight loss without sport or diet, calorie burning at rest, "2x faster" weight loss, metabolism boosting,
fat-burn activation, cellulite elimination, firmer skin, and - in V15653, V15654 and V15662 - **relief of
painful varicose veins and reduced blood stagnation in the legs**, plus "+10 000 femmes soulagees de leurs
varices". These are health and body-composition claims made by that advertiser. None is verified, and none
may be reused for Celeste. The five Luveon entries whose images carry no claim still have the warning
attached to their copy.

Gymshark and Fabletics entries carry no health claims; their only numeric claims are discount percentages.

## Judgement calls I would like overruled or confirmed

1. **The four text-only Luveon cards recorded as entries (V15654, V15679, V15685, V15690).** These
   creatives contain **no garment at all** - only typography. I kept them because the brief sends only
   non-leggings to rejections and each card's own on-image line names "notre legging anti-cellulite" /
   "Le Legging 3D Luveon", and because V15690 is the slice's only format-04 construction. Every one is
   marked `confidence: low` with the absence stated in `leggings_evidence`. If the verifier's rule is
   "a garment must be visible", move all four to rejections - I would not argue.
2. **V15678 recorded as 28 Urgency rather than 19.** "FIN DE STOCK !" is the largest type on the frame and
   is an availability constraint, which is 28's definition; but the "1+1 GRATUIT / 2 POUR 39 EUR" block
   beneath it is nearly as heavy. Its sibling V15689 has the same two devices with the offer larger, and I
   recorded that one as 19. If the verifier wants one rule, make both 19 and the slice has no 28 primary.
3. **The 19-unit Gymshark 4-card group (V12109-V12127) recorded as 08, not 06.** Four cards that differ only
   by colourway would fit "product photographs across colours/variants" (06), but each card is a model in a
   readable gym with equipment and bystanders, which is 08's definition. I chose the setting. Flipping it
   moves 19 units from 08 to 06 and would make 06 the slice's second-largest format.
4. **V12070 recorded as 05 while V12076/V12097 are 08.** All three are a single model in a gym. I split on
   whether the setting is readable: V12070's gym is crushed to near-black so only the product reads;
   V12076/V12097 are bright floors with machines, mirrors and other members. Defensible either way.
5. **V9106/V9107 (Fabletics kick-flare) recorded as eligible.** In the hero shot the thigh drapes slightly
   and a reviewer could call it a bootcut woven scrub trouser. My call rests on the rear inset (skin-tight,
   contoured seat, seamed high-rise waistband) and on the garment name burned into the pixels. Both are
   `confidence: medium`. They are also the only eligible units in the slice outside Gymshark and Luveon.
6. **V12065 recorded as an entry at `confidence: low`.** It has the longest recorded duration of any live
   single here (461 days), but the leggings are on a background model - zoomed at full size, her red
   bottoms are skin-tight to the knee and flare over the shoe. The foreground model wears drawstring joggers.
   If the rule is "the leggings must be the subject", reject it.
7. **V12098 and V12100 rejected for being cropped**, not for showing a wrong garment. Both end above the
   knee / at the hip, so leggings cannot be established. I preferred a stated rejection to a guess; if the
   corpus wants them, they would need the original uncropped asset.

## Evidence language

`days` and `live` in every entry are the provider's recorded run duration and live status only. They are
not spend, ROAS, purchases, CPA or profit. Every entry is labelled **longevity-based candidate**. The
longest-running eligible creatives here are the Gymshark 6-card group (2,373 recorded days, not live) and,
among live units, V12065 (461 d), V12067/V12068 (405 d), V12070/V12071 (374 d) and V12086/V12093 (292 d).
Luveon's leggings window is dense and recent: 304-329 recorded days, most still live.
