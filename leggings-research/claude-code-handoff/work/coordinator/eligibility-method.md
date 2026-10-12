# How "is this a leggings ad?" is decided

**Rule: the pixels decide. Nothing else.**

A brand can advertise leggings in a creative that never writes the word, and a creative whose copy
is full of the word can show shorts, a jumpsuit or a sealed poly bag. So eligibility is never taken
from the advertiser name, the provider's `categories` / `product_category`, the headline, the primary
text, or a keyword match. Those are recorded as metadata and used for provenance, never as evidence.

## Evidence this rule is load-bearing, found in this run

| Case | What the copy said | What the image showed | Outcome |
|---|---|---|---|
| AYBL `MncuDpE88GWldbFCl95d` | headline `5,000+ 5 star reviews` | a plain gym mirror selfie with **no on-image text at all** | not a format 13; the aggregate exists only in the link headline |
| FIERCEPULSE (several) | `2200+ 5-star reviews`, `Over 100,000 Leggings Sold!!`, `trusted by over 10000 happy customers` | Agent C opened three at native resolution: **none of those numbers appear on the pixels** | demoted; copy-only claims |
| Cellumove `xu5HAwEzIS2xonk3lGis` | `Sculpt, smooth, and lift: effortlessly.` | model holds a **sealed poly bag**; the leggings are never visible | failed the leggings test despite perfect copy |
| Dog and Country | provider `product_category` = **"pet supplies"** | branded leggings with the logo printed on the thigh | provider category was simply wrong |
| BARA `U0012`, Halara jumpsuits, Fabletics shorts | copy says leggings / the brand sells leggings | denim jeans, wide-leg jumpsuits, running shorts | rejected on sight |
| Sand Cloud `HxbdObsBTsK3BSvgQvr2` | headline is a *competitor comparison*, primary is a star-rated quote | a quiet crop of a lavender pocket legging, **no text on the image** | clean format 05 hero, which neither field predicted |

## The gap this corrected

The first media back-fill gated downloads with a brand allowlist plus a keyword regex. That was a
download filter, but it had the same effect as a classification filter: **313 records were never
given a picture, so nobody ever looked at them.** Keyword gating was deciding what got seen.

Fixed on 2026-10-11: every cached record with a media URL has been fetched. 582 of 582 image-less
records now have local media, 0 failures. The wave-2 indexer (`tools/wave2.py`) explicitly takes
*every* unreviewed record regardless of brand, category or copy, and routes it to a contact sheet.

## What "reviewed" means

1. Every unit appears on a contact sheet and is judged tile by tile — leggings / not leggings /
   needs a closer look.
2. Anything that could carry a format-05 or format-13 decision is reopened at native resolution,
   because thumbnails hide the small star rows, badges and review counts that separate 13 from 05.
3. The verdict records what was *visible*, and manual OCR of on-image text is kept in its own field,
   never merged into `headline` or `primary`.
4. Rejections are saved with a reason so the same creative is not re-reviewed later.
