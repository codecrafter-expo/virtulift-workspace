# Celeste -> lululemon source mapping (FINAL)

All 18 Celeste colours are mapped. Verified by 36 independent agent reviews
(18 inspections + 18 adversarial second opinions, 0 rejections).

Constraints enforced: silhouette-approved product families only; solid colours only
(no camo/leopard/multi); one unique lululemon colourway per Celeste colour; sources
mutually distinguishable by >=5 dE2000; 25in inseam preferred.

## Tier 1 - use as-is (hue and lightness both land)

| Celeste | lululemon colourway | product | in | imgs | hue dE |
|---|---|---|---|---|---|
| Carbon | smoky-velvet | Align NoLine 25 | 25" | 5 | 1.1 |
| Deep Woodland Green | sassy-sage | Align NoLine 25 | 25" | 5 | 1.6 |
| Mood Indigo | dusty-diamond | Align 25 | 25" | 5 | 2.1 |
| Black | black | Align NoLine 25 | 25" | 5 | 2.1 |
| Red Plum | raspberry-rave | Align NoLine 25 | 25" | 5 | 3.4 |
| Aura Orange | Oxford Red | Align No Line 25 MD | 25" | 5 | 3.6 |
| Silent Blue | graphite-grey | Align 25 | 25" | 5 | 3.7 |

## Tier 2 - correct hue, needs a lightness nudge during regeneration

Hue is right; the lululemon fabric is simply lighter or darker than the Celeste swatch.
Fixable in the same ChatGPT pass that swaps the logo - tell it to lighten/darken.

| Celeste | lululemon colourway | product | in | imgs | dL* | hue dE | do |
|---|---|---|---|---|---|---|---|
| Volcanic Ash | graphite-grey | Align NoLine 25 | 25" | 5 | -7.0 | 1.6 | lighten |
| Evening Red | Burgundy Bay | Align No Line 25 MD | 25" | 5 | -7.7 | 1.9 | lighten |
| Hot Fudge | mahogany-muse | Align 25 | 25" | 5 | -8.3 | 2.9 | lighten |
| Grass Grey Green | Willow Leaf | Align No Line 25 MD | 25" | 5 | -7.6 | 3.2 | lighten |
| Night's Purple | Grape Mist | Align No Line 25 MD | 25" | 5 | +9.5 | 4.8 | darken |
| Vallarta Blue | Prep Blue | Align No Line 25 MD | 25" | 6 | +7.7 | 5.0 | darken |
| Blue Flower Gray | Steel Blue | Align No Line 25 MD | 25" | 5 | -8.0 | 5.2 | lighten |

## Tier 3 - hue genuinely off, needs a colour shift (or leave Celeste images alone)

| Celeste | lululemon colourway | product | in | imgs | hue dE | note |
|---|---|---|---|---|---|---|
| Woodsmoke | Ashen Rose | WT No Line 28 MD | 28" | 6 | 6.2 | closest available in an approved product |
| Pink Power | flamingo-fun-tone | Align NoLine 25 | 25" | 5 | 6.7 | closest available in an approved product |
| Blackberry Cordial | Nightmoth | Align Pockets 28 | 28" | 6 | 6.9 | closest available in an approved product |
| Dawn Brown | Allspice | Align No Line 25 MD | 25" | 5 | 8.1 | closest available in an approved product |

## Rejected sources (never use)

- `LW5GR0S` Get Low - textured seamless knit, mesh/jacquard panels, ribbed waistband
- `LW5IUXS` Groove *Stripe Trim - contrast side stripe + drawcord
- `LW5GP4S` Unrestricted Power - different construction
- any colourway named camo / leopard / multi / zebra / stamp / wash / floral

## Known measurement caveat

The automated thigh-band sampler is shadow-weighted on dark garments, which flatters
dark matches. Agent reviewers re-measured with proper garment masks; where they
disagreed their numbers were taken. Always separate hue error from lightness error -
lightness is correctable at generation, hue is not.
