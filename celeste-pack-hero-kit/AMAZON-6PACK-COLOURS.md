# Amazon 6-Pack colourways - draft matrix for review

Source: the two variant-grid screenshots of the Amazon 6-pack listing (B0DHG8KP5L), supplied
2026-11-11. **Sixteen combinations**, ten on page 1 and six on page 2.

These replace the Celeste palette for the pack renders: the packs are built from Amazon's
colourways, not from what the store currently stocks.

## How these numbers were produced, and how far to trust them

Two different methods, with different confidence:

| what | how | confidence |
|---|---|---|
| **the hexes** | sampled off the thumbnails: a horizontal band across the thigh, segmented into colour runs, each run through the heroqc trimmed-mean sampler (drops shadow and specular) | **good for distinct colours** - the pinks, teals, mints and blues land where the eye puts them |
| **the count and order** | read by eye off a 3x upscale of each tile | **good**, but see below |
| **the colour names** | **not available** - only the selected variant's names are legible: *"Black, black, navy, brown, army Green, cassis"* | **missing for 15 of 16** |

**The honest limitation.** Each thumbnail is about 125 px wide carrying six overlapping garments, so
each garment is roughly 13 px of real pixels. That is enough to tell navy from teal, nowhere near
enough for a colour-match gate. Two specific failure modes you can see in the table:

- **adjacent blacks merge** into one run, so a tile reading "black, black, black" may be sampled as
  one entry. Where the count below is under six, the missing entries are repeats of the neighbouring
  dark.
- **the shaded right edge** of each garment reads as a separate near-black colour. Those are
  filtered out, which occasionally takes a genuine dark with them.

**What this means for QC.** The existing pipeline gates colour at 6 dE00 against a reference
*photograph*. There is no photograph for these - only a hex off a thumbnail. So for Amazon-coloured
packs the colour gate has to drop to "reads as the right colour family, in the right order", and the
per-legging dE check does not apply. That is a real loosening and it is the cost of sourcing colour
from a listing instead of from garment photos.

**Two ways to make them exact**, if you want the gate back:
1. Click each of the 16 variants on Amazon - the names appear on the `Color:` line - and paste them
   here. Names let me match to real supplier colours.
2. Point me at the supplier's own product photos (AutoDS / DSers), which are full resolution.

---

## The sixteen combinations

Order is back-left to front-right, exactly as the render must show them.
`(merged)` marks an entry the sampler could not separate - almost always a repeated black.

| # | reading | sampled hexes |
|---|---|---|
| **T01** | **black, black, navy, brown, cassis, army green** - the one named variant | `#191919` `#191919` `#414967` `#463A3E` `#433135` `#585B4D` |
| T02 | black, grey, periwinkle, crimson, brown, olive | `#171717` `#535465` `#8691B9` `#73273D` `#503D40` `#575B4D` |
| T03 | black, black, black, grey, dark, camo olive | `#1C1C1C` (merged) (merged) `#504F54` `#444736` `#1A1B12` |
| T04 | black, black, black, grey, dark maroon, burgundy | `#181818` (merged) (merged) `#4D4245` `#4C4244` `#0B0203` |
| T06 | black, black, black, black, grey, light grey | `#232323` (merged) (merged) `#2F2D38` `#747179` `#A2A0AB` |
| T07 | black, grey, wine, red, olive, dark olive | `#171717` `#535566` `#823950` `#BF545A` `#58594A` `#383A2E` |
| T08 | black, black, grey, grey, blue, navy | `#191919` (merged) `#6A686E` `#6A686E` `#444E6D` `#1F2B4F` |
| T09 | black, grey, light blue, pink, mint, teal | `#1D1C1E` `#6D6C71` `#AFCAE9` `#FDA6D3` `#A1D8C8` `#2E6051` |
| T11 | black, grey, navy, periwinkle, red, sage | `#171717` `#535464` `#8893BC` `#9FB595` `#BF525A` `#909E81` |
| T12 | black, black, black, pink, teal, teal grey | `#181818` (merged) (merged) `#F57187` `#347187` `#516A74` |
| T13 | all black | `#181818` x6 |
| T14 | black, grey, mauve, periwinkle, blue grey, blue | `#151515` `#605D68` `#92808D` `#8794B7` `#6A7998` `#687695` |
| T15 | black, black, black, grey, navy, dark brown | `#181818` (merged) (merged) `#5C5D69` `#4A3F40` `#4C4041` |
| T16 | black, grey, blue, bright blue, magenta, deep pink | `#1E1E20` `#585968` `#347DEA` `#327BE7` `#DB558C` `#B83871` |

Two tiles on each page sat behind the pagination edge, greyed out because they are unavailable in
X-Large. They are counted in the sixteen but their thumbnails were cut off, so T05 and T10 are not
in the table - send a screenshot with those in view and they go straight in.

---

## Built, 2026-11-11

These hexes are now live in the kit. `tools/build_ladder.py` holds them as `AMZ_6PACK` and the
6-Pack chats (`LD-6PACK-A`, `LD-6PACK-B`) render from them: **14 jobs, no per-colour attachments.**
Confidence across the 84 colour entries: **68 sampled, 13 repeat, 3 estimated.**

### The five near-duplicate pairs - FIXED 2026-11-11

The builder flags any two adjacent colours sampling within 3 dE00: they would render as one garment,
which means the sampler failed to separate two overlapping garments. Five were flagged, and all five
are resolved - not by estimating, but by re-reading each tile's **per-column** colour sequence
across the thigh band at 7x and picking the plateau for each garment by hand.

| job | was | now | what the first pass got wrong |
|---|---|---|---|
| A-04 | Grey / Dark Maroon 0.8 | `#757277` / `#4C3D40` - **20 dE00** apart | the grey had been pulled into the maroon |
| A-05 | Charcoal / Dark Grey **0.0** | FOUR blacks, then `#7C7980` / `#AFACB6` | there is no charcoal/dark-grey pair at all |
| B-04 | Blue Grey / Blue 1.2 | `#C699A8` rose pink + `#5D7880` teal green | **two colours were missed entirely** |
| B-05 | Navy / Dark Brown 0.6 | `#424E70` navy / `#4A3D3D` brown | the "navy" was reading the brown beside it |
| B-06 | Blue / Bright Blue 0.8 | `#484F70` navy + `#3A81F0` blue + ONE pink | it had split one pink into two and lost the navy |

Two `estimated` entries were re-sampled the same way while the method was out:

- **Amazon 01**, the one tile with real names, is now sampled end to end:
  black `#1B1B1B`, black `#1F1E21`, navy `#3C4562`, brown `#4B3B3B`, cassis `#3E1324`,
  army green `#555A4B`.
- **Amazon 11** turned out to have a navy between the grey and the periwinkle.

**Result: 78 sampled, 6 repeat, 0 estimated.** The closest adjacent pair in the whole set is now
**7.0 dE00**, up from 0.0, and nothing is under 3. The six remaining `repeat` entries are genuine -
tiles 03 and 12 really do show three identical blacks.

The check reruns on every build, so a bad pair cannot slip through silently.

## What changes in the prompts

The pack prompts currently say *"the hex code is a guide; the photo is the truth"* and attach a
Celeste photo per colour. For Amazon-coloured packs that inverts: there is no photo, so **the hex
becomes the truth** and the attachments shrink to the style anchors alone.

Everything else is unchanged - the garment is still the Celeste legging from the anchors (shape,
waistband, side pockets, taper), the cascade geometry still comes from the measured True Classic
curve, the background is still flat `#DEDDDB`, and no text is ever rendered.

The line in each prompt becomes:

```
3. Navy (#414967) - a solid, even colour exactly this hex. No photo reference for this colour:
   render the hex itself, and do not let it drift toward the colours of earlier images in this chat.
```

That is a weaker instruction than a photograph and it is why the colour gate loosens. Worth knowing
before 60 images are generated against it.
