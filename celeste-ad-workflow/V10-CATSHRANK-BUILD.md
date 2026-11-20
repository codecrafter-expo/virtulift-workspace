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
