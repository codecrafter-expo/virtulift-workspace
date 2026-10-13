# Hyper-motion durability film — brief

## What the source film actually does

Watching the published bag ad frame by frame, the spectacle is not the point. The film is a
**claim ladder**: each ordeal delivers exactly one benefit word, and the words escalate.

| Beat | Element | Card |
|---|---|---|
| 0-2.3s | hero on podium | "THE ULTIMATE / ALL-WEATHER BAG" + "20% OFF TODAY ONLY" |
| 2.3-6s | fire | "FROM SUMMER **HEAT.**" |
| 6s | snow | "TO WINTER **COLD.**" |
| 6-11.6s | water | "**WATER PROOF**" |
| 11.6s | wipe | "EASY TO **CLEAN**" |
| 13.3-15s | hero | "ORDER NOW →" + "20% OFF TODAY ONLY" |

A small label — "PREMIUM LEATHER" — sits at the top for the entire film. Cuts land at 1.25 /
2.33 / 6.00 / 11.58 / 13.33s. Output is 2160x3840, 24 fps, 15.08s.

**The graphics are the argument.** Generate clean, then letter — but design the cards first,
because the ordeals exist to earn them.

## Why the leggings film cannot copy the ordeals

Fire and snow make sense for leather. For a knit garment they are both a lie and a waste of the
format: a legging set on fire is destroyed, so "survived" would be a fabricated demonstration, and
nobody buying leggings is worried about a blizzard.

The real question is what this buyer is actually afraid of. From the leggings ad library (768
lifestyle ads, 126 brands) and Celeste's own 2,602 reviews, the same four fears appear over and
over, almost in these words:

> "didn't have to worry about squats and people seeing way too much" · "squat proof - not see
> through at all" · "no peeks, just chic" · "pockets deep enough for my whole phone and keys" ·
> "they don't roll down at all" · "the fabric hasn't faded after dozens of washes"

So the ordeals become the tests those fears imply — each one a trial the garment genuinely passes,
which keeps the demonstration honest:

| Beat | Ordeal | Card | Fear it kills |
|---|---|---|---|
| 1.8-4.6s | Stretched to the limit against a hard white backlight | **"STILL NOT SEE-THROUGH."** | the loudest fear in the category, 26 library mentions |
| 4.6-7s | Phone and keys dropped in, then shaken hard | **"POCKETS THAT HOLD."** | #1 review keyword, 1,263 hits |
| 7-9.6s | Water deluge, colour unchanged | **"WASH AFTER WASH."** | fading and pilling |
| 3.8s + 9.6s | Released from maximum tension; waistband run flat | **"SNAPS BACK."** | bagging at the knee, rolling waistband, 452 mentions |
| 12.6-15s | Six colourways rotating | **"IN SIX COLOURS."** → ORDER NOW | the Buy 1 Get 1 Free payoff |

## The hook

The source opens calm and escalates. This one opens on the fear and kills it inside two seconds,
because that is the scroll-stopper here: a legging stretched to its limit with a blinding light
directly behind it, staying a dead-black shape. You cannot fake that read, and every woman who has
bent over in cheap leggings understands it instantly.

Persistent top label: **ULTRASCULPT™ KNIT** (the "PREMIUM LEATHER" slot).

## Graphics plate — screen copy

| Beat | Copy |
|---|---|
| top label, whole film | ULTRASCULPT™ KNIT |
| 0-1.8s | THE LEGGING THAT / PASSES THE SQUAT TEST |
| 1.8-4.6s | STILL NOT **SEE-THROUGH.** |
| 4.6-7s | POCKETS THAT **HOLD.** |
| 7-9.6s | **WASH AFTER WASH** |
| 9.6-12.6s | AND IT **SNAPS BACK.** |
| 12.6-15s | ORDER NOW → · BUY 1 GET 1 FREE |

Large light serif, bottom-left, the benefit word heavier — matching the source's treatment. Plate
built locally with `make-graphics-plate.py`, so it costs nothing and stays editable.

## Run it

```bash
bash celeste-leggings-ad-formats/batches/leggings-hypermotion-generate.sh
```

`seedance_2_5` · `omni_reference` · 9:16 · 1080p · duration 15 · two references.
**~180 credits full, ~45 as a draft.**

Two references: `<<<image_1>>>` the black hero (the pair that takes the beating) and
`<<<image_2>>>` the six-colour lineup, used only in the final stage.

**Draft first.** And verify `--draft=true` actually landed in the command before firing — on the
unboxing render the flag silently failed to apply and the full price was charged, with no way to
cancel. Check the flag in one call, fire in the next.

If duration 15 is rejected, fall back to 14 and pull the final hero to 11.6-14s; the source film
itself runs 15.08s, so 15 is reachable on this account.
