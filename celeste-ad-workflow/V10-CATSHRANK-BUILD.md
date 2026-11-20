# Nov 19 - v10 landing page, @catshrank BATCH#66

Three ad sets in **Interest Testing**, $25/day each ($75/day added), six ads
apiece from the BATCH#66 CatShrank export. Everything else in the campaign is
off.

| Ad set | Targeting | Budget |
|---|---|---|
| `Fabletics - v10LP @catshrank` | Fabletics (cloned from the v3LP twin) | $25/day |
| `Athleisure + Streetwear - v10LP @catshrank` | Athleisure + Streetwear | $25/day |
| `Broad- v10LP @catshrank` | no interests, **both genders**, 18-65 | $25/day |

Women only on the first two, Advantage+ audience off, brand safety filter and
attribution inherited from the v3LP donor. Ads: `@catshrank · duet-126s
V0_pg_V10` through `V5_pg_V10`, V0 being the uncaptioned original.

Landing page: `/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0`

## What the offer actually is

Checked against the live PDP and a real cart before writing a word of copy,
because the v3 copy bank is full of claims that no longer price out:

- $64.95 a pair.
- Three tiers: Buy 1 Get 1 Free, Buy 2 Get 2 Free, Buy 3 Get 3 Free.
- Six pairs: $389.70 -> $151.96. That is **61% off**, $25.33 a pair.
- Free shipping, applied at checkout. 30-day money-back.

So "up to 60% off" is supportable and "Buy 1, Get 1 Free" is the entry tier.
The earlier "2 pairs for $49.95" line is dead - it belonged to v3 at a
different price - and no price appears anywhere in this copy.

Note the Admin API cannot see the product scope of the app/Function discounts
delivering this, so the API will tell you no discount covers V10. It is wrong;
the cart is the source of truth. See `celeste-offer-collection-to-discount-map`.

## Copy

Five primaries, five headlines, five descriptions per ad, in the
DEGREES_OF_FREEDOM shape so all five variations actually serve. Price lives
nowhere; every headline carries the offer.

Headlines:

```
💰 Buy 1, Get 1 Free · Free Shipping
Buy 3, Get 3 Free · Up to 60% Off
Your Second Pair Free · Free Shipping
Buy More, Save More · Up to 60% Off
Buy One Pair, Get One Free
```

Primary 1 is a proven line, carried over verbatim. The lifetime `body_asset`
breakdown on `Fabletics - v3LP @catshrank` showed it taking **4 of that ad set's
8 purchases on 31% of spend** - $7.53 per purchase against an $11.97 blended -
while seven of the other ten texts produced nothing at all:

```
Legit in shock with these L'Amour new leggings!

Designed to make you feel lifted and lighter, the high-rise waistband offers
maximum support with minimal pressure on your waist. Shop these amazing
UltraSculpt leggings now!
```

It is deliberately not reworded to match the new audience angle. The result
attaches to this exact wording; a rewrite would be untested copy that merely
resembles the winner. Caveat worth keeping in view: four conversions is a thin
sample, and part of the edge is Meta having chosen to spend there. The
non-circular part is that it beat its own allocation - more purchase share than
spend share. It replaced the BOGO-plus-review-quotes line, whose ancestor Meta
starved at $0.06 and 2 impressions.

Primary 2 is the thighs-looked-slimmer hook plus the comfy/stylish block. Primary 3 is the long-form problem-solution piece rewritten
for **women with loose skin, belly overhang, post-partum or post-weight-loss** -
every bullet maps to something the PDP actually says (tummy-control waistband,
Flat Tummy Effect, No Roll No Slip, 1.5x Stretchier, Perfect Fit For All).
Primary 4 is the short version of the same. Primary 5 is the offer stack.

The 💊 emoji from the source template was replaced with 👖 (the objection-killer
line is about not needing shapewear underneath, so a garment reads better than a
pill), and "Simply Revival" became "Celeste L'Amour" throughout.

## Guards that ran

`meta_ad_guard.py` rules apply: media stays in `object_story_spec`,
`asset_feed_spec` carries only bodies/titles/descriptions, and each new ad set
was read back to confirm `is_dynamic_creative` is false before any ad went in.
The build also refuses to run if a price regex matches any primary or headline,
if a headline has no offer in it, or if a created ad set lands in the wrong
campaign.

Activation order is deliberate: the campaign was PAUSED with 25 ad sets still
reading ACTIVE/CAMPAIGN_PAUSED underneath, so the other ad sets are paused
**first**, verified at zero, and only then is the campaign switched on. Turning
the campaign on first would have restarted all 25.

## Nov 20 - re-cut swap, 2:05 and a frame-23 thumbnail

The first upload caught the wrong cut. V1-V5 went up at **153.77s**; the export
folder was then re-saved with the real 2:05 versions at 06:13-06:17, after the
upload had finished. V0 was never re-cut, so it was already right.

| | first upload | re-upload |
|---|---|---|
| V0 | 125.63s (correct) | 125.63s |
| V1-V5 | **153.77s** | 125.65s |

Caught by reading `length` off each Meta video object and comparing it with
`ffprobe` on the file currently on disk - not by trusting the filenames, which
never changed.

**Thumbnail is frame 23, not 23 seconds.** `00:00:00:23` is SMPTE timecode:
at 30fps that is frame index 23, t=0.767s. The first reading - 23 seconds -
produced a byte-identical frame across V1-V5 (same md5), because nothing is
on screen at that point in the cut. Frame 23 gives six distinct frames, each
with its own opening hook burned in, which is the tell that the timecode
reading is the right one. Extracted with `select=eq(n\,23)` so it is the exact
frame index rather than a seek to a nearby keyframe.

Creatives are immutable, so the video and poster cannot be edited in place.
Six new creatives were built and all 18 ads repointed. The copy is imported out
of `build_v10.py` by `exec`, never retyped, so the approved text - the proven
Primary 1 above especially - cannot drift during a rewrite like this.

Swapping an ad's creative puts it back into review. Budgets and targeting were
untouched.

Verification resolves each ad's video and thumbnail through **that ad's own
creative**, not through the checkpoint files, so a stale checkpoint cannot make
a failed swap read as clean. The old 153.77s videos remain in the account's
library, unreferenced; they were not deleted.

## Nov 20 - three v3LP ad sets moved onto the v10 page

`Athleisure + Streetwear - v3LP`, `Fabletics - v3LP @catshrank` and
`Athleisure + Streetwear - v3LP @catshrank`: price out of the headlines,
destination moved to the v10 PDP, $5/day each, switched on. 27 ads, no ad's
on/off state touched (14 ON / 7 off in the first set, 3 ON in each of the
others - all preserved).

| was | now |
|---|---|
| `2 Pairs for $49.95 + Free Shipping` | `2 Pairs + Free Shipping` |
| `Buy 1, Get 1 Free · 2 pairs $49.95 · Free shipping` | `Buy 1, Get 1 Free · 2 Pairs · Free shipping` |

Removing the price was not cosmetic: v10 is $64.95 a pair, so `$49.95` was
simply wrong for the page the ads now land on.

**Seven ads carried `?trybe=<hash>` creator-attribution codes in their
destination URL.** A blanket URL replacement would have destroyed attribution
for seven creator ads in one call. Only the product path is swapped; the query
string is carried across, verified 7/7 individually afterwards. The Trybe code
is the only join back to creator credit - see `trybe-brand-backend-api`.

Price headlines are mapped explicitly rather than regex-stripped, and any
price-bearing headline not in the map aborts the run before the first write.
`2 Pairs for $49.95 + Free Shipping` cannot just have the price deleted - that
leaves "2 Pairs for + Free Shipping" - and a careless rewrite to
`Buy 1, Get 1 Free · Free Shipping` would have collided with a headline already
in the same creative, so the build also rejects duplicate titles.

Creatives are swapped first, budgets and activation last, so no ad set is ever
live while still pointing at the v3 page. Verification diffs each ad's status
against the pre-change snapshot, so "no ad status changed" is proven rather
than assumed.

Account daily spend after this: $90 - $75 on the three v10LP ad sets, $15 here.
