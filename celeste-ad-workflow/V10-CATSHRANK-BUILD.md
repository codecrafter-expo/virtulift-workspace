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

---

## 2026-11-20 — $5/day duplicates of the three $25 v10LP ad sets

Owner's test: run each v10LP audience at $5/day alongside the same audience at
$25/day and compare CTR / ROAS / cost per result, then scale the winner after
6–7 days.

### Built (campaign `Interest Testing` 120250331347530073, ABO)

| ad set | id | budget | ads |
|---|---|---|---|
| `Fabletics - v10LP @catshrank \| $5 test` | `120250906561310073` | $5/day | 6 |
| `Athleisure + Streetwear - v10LP @catshrank \| $5 test` | `120250906562410073` | $5/day | 6 |
| `Broad- v10LP @catshrank \| $5 test` | `120250906562880073` | $5/day | 6 |

All ACTIVE, 6/6 ads on. Sources untouched at $25/day. Account now **$105/day
across 9 live ad sets**.

### How, and why that way

`POST /{adset_id}/copies` with `deep_copy=true` **fails**: `"Copy request is
too large"`, code 100 / subcode 1885194, on only 1 ad set + 6 ads. The
synchronous copy endpoint caps total objects well below that.

Working route: **shallow** copy (`deep_copy=false`, `status_option=PAUSED`), so
Meta reproduces the targeting and delivery spec exactly, then create the six
ads explicitly against the **same creative ids** as the source. Creative age
and accumulated social proof therefore match, and budget is the only variable.

Two traps on the way:

- **Ads are created on the ACCOUNT edge.** `POST /{adset_id}/ads` returns
  `"does not support this operation"` (code 100 / subcode 33). Use
  `POST /act_<id>/ads` with `adset_id` as a parameter.
- **`tracking_specs` must NOT be copied.** The source ads carry ten hard-coded
  `onsite_conversion` ids; Meta regenerates the specs from the ad set's
  `promoted_object`, so copying them forward would pin stale ids.

### Verification gate earned its keep

The post-create check read **5 ads** on the Athleisure copy moments after
creating 6, and refused to activate anything. Direct per-id fetches showed all
6 present and correct — the list endpoint is eventually consistent. Re-running
after it settled verified clean and activated. **Never activate on a count that
disagrees with the checkpoint; re-read instead.**

### Known bias in the resulting data

Meta does not let two of your own ad sets bid for the same person — it picks one
by predicted value. All three $5 duplicates share an audience with their $25
source (verified byte-identical: geo, genders, age, interest ids, placements,
`targeting_automation`, `targeting_relaxation_types`). So the $5 set receives
the auctions the $25 set declined, not a random sample, and will understate its
own CPM/delivery. The unbiased instrument is a `SPLIT_TEST` on
`/1496072544838072/ad_studies`, which splits by user id; token has
`business_management`, so it remains available. Not built — owner chose the
simple duplication.

Power, for the record: $5 × 7d = $35 ≈ **0.6 expected purchases** at the
account's $56.20 30-day CPA. CPM/CTR/CPC will be readable; CPA and ROAS will
not reach significance.

### Unrelated change spotted

`Athleisure + Streetwear - v3LP` went from **14 ACTIVE ads to 6** since the
2026-11-19 verification. All 7 `?trybe=` creator ads plus `HF · Selfie
unboxing` are now `PAUSED` — plain `PAUSED`, no `issues_info`, no review
feedback, and the account has **0 automated rules**. So it was a manual pause in
Ads Manager, not a rejection and not this tooling (both `update_v3.py` and
`verify_v3.py` never write ad status).

### Scripts

`scratchpad/dupe_v10_5dollar.py` — idempotent via `dupe_v10_5dollar.json`
checkpoint (records every ad set and ad id, so a re-run after a partial failure
resumes instead of doubling live spend). Pre-flight aborts if a source is not
at $25/day, is in the wrong campaign, or a same-named duplicate already exists
outside the checkpoint.

---

## 2026-11-27 - activation of 17 paused ad sets, then two account-wide rules

### 1. Seventeen paused ad sets repointed to v10 and switched on

`activate_paused_v10.py`. 137 new creatives, 254 ad repoints, 17 renames, 17
activations, in that order - creatives and renames first, activation LAST, so no
ad set is ever live while still pointing at the old page.

Traps this run hit and now guards against:

- **Creatives are immutable.** A link change is a NEW creative plus a
  `POST /{ad_id}` with `creative={"creative_id": X}`. The ad returns to
  `PENDING_REVIEW`.
- **`ObjectStorySpecRedundant` (100/1443051).** Meta RETURNS `image_url`,
  `picture` and `image_crops` on read but REJECTS them on write when
  `image_hash` is also present. `strip_derived()` drops them. Carrying a spec
  straight back from a read fails.
- **Ads are created on `POST /act_X/ads`** with `adset_id` as a parameter. The
  ad set's own `/ads` edge is read-only (100/33).
- **Link location depends on creative shape.** `video_data`, `link_data` (the 60
  image ads) and carousel `child_attachments` each hold the destination
  somewhere different. `swap_links()` walks all of them; missing one leaves ads
  silently on the old page.
- **Only the product PATH is swapped**, via `urlsplit`/`urlunsplit`, so the 35
  ads carrying `?trybe=<hash>` creator-attribution codes keep them.
- **Eventual consistency.** The list endpoint reported 5 ads moments after 6
  were created. Per-id fetches confirmed all 6 correct. The verification gate
  correctly refused to activate; re-running after it settled passed clean. The
  gate was left strict on purpose.

### 2. Budget floor rule - `budget_15.py`

"Every ad set at $15/day if it has spent >= $8 and < $15." 14 ad sets written,
net -$315/day, all verified by reading the budget back.

The qualifying set shifted between the dry run and the write because spend
accrues continuously - one ad set crossed $15 in the interval and fell out of
the band. The rule is a point-in-time snapshot by design; the script re-reads
fresh and prints the timestamp of the read it acted on.

Ad sets inside a CBO campaign hold no budget of their own and are reported, not
written - the budget lives on the campaign there.

### 3. Pause rule - `pause_losers.py`

"Turn off any ad set with no add-to-carts, CPC above $3.00, or CTR below 5%.
Don't turn off any ad set with purchases."

9 of 28 live ad sets paused, -$205/day. All 9 verified `PAUSED`. Prior status
recorded to `pause_losers_undo.json`; reversal is one `status=ACTIVE` post per
id.

Two definition choices this rule turns on, both of which change the answer:

- **Window is LIFETIME, not today.** Seventeen of these ad sets had been live
  for hours. Judging them on today alone would pause an ad set for failing a
  test it had not yet sat.
- **`ctr` and `cpc`, not the link-click variants.** The API fields literally
  named `ctr` and `cpc` are clicks (all) / impressions and spend / clicks (all).
  A 5% floor on `inline_link_click_ctr` would be a near-total shutdown of any
  normal account; on clicks-all it is a real discriminator - this account's
  lifetime clicks-all CTR is 4.14%. Read against link metrics instead, 5 more
  ad sets would also have gone off. The script prints both columns so the gap
  is visible.

On this account the CPC gate is inert: the highest clicks-all CPC among live ad
sets is $2.83. All 9 pauses came from the ATC gate (4) and the CTR gate (5).

`action_type` aliasing matters here. `purchase`, `omni_purchase` and
`offsite_conversion.fb_pixel_purchase` are the SAME conversion, as are the three
`add_to_cart` variants. `first()` takes the FIRST match only; summing them
multiplies the count and would have wrongly exempted ad sets from the pause.

### 4. Verified, not assumed: the $200+ CPMs are real

`cpm_check.py` was written because $317.71 on 1,433 impressions is a $222 CPM,
far enough from this account's known ~$63 to need checking rather than
believing. Account lifetime reads $15,232.52 / 233,394 impressions = **$65.27
CPM**, and an independent per-object read confirms the two `batch#66` ad sets
genuinely run at $208-$222 CPM against reach of ~1,400 at frequency 1.05. The
narrow audiences cost what the numbers say.

### 5. External changes detected

Not made by this tooling, found on read:

- `Fabletics - v3LP @catshrank batch#66 (6)` and
  `Fabletics - v10LP @catshrank batch#66 (6)` were at **$2,000/day each** on the
  27th; both now read $15/day. The $4,000/day exposure is closed.
- `Fabletics - v10LP` went from the $15 this tooling set to **$150/day**.
- `Athleisure + Streetwear - v3LP @catshrank batch#66` went to **$100/day**.

Live daily budget is now $455/day across 19 ad sets, down from $4,235/day.

### Audit tooling

`kill_audit.py` is the read-only diagnostic behind all of this: every live ad
set's spend, impressions, clicks, both CTR definitions, both CPC definitions,
add-to-carts and purchases, across today / last 7d / lifetime. Run it before any
rule, not after.

`today_orders.py` reads Shopify's `customerJourneySummary` - first and last
visit, source, referrer, landing page, UTMs - which is the only record of how a
buyer actually arrived. Meta cannot answer this; it counts only what it can
claim inside its attribution window. Field shapes that are easy to get wrong:
`momentsCount { count }` is a Count type, and `moments` is a Connection needing
`edges { node { ... } }`.

### 6. Pause rule extended to the link metrics, and why the window is the decision

`pause_losers.py --link` applies the same 5% / $3.00 gates to
`inline_link_click_ctr` and `cost_per_inline_link_click` instead of the
clicks-all fields. 5 further ad sets paused, -$65/day, all verified. Running
total for the rule: **14 ad sets off, -$270/day**. Survivors are the 13 with
purchases plus `Rank 02-25 (12) - Leggings + Yoga pants - v10LP`, which clears
every gate on both readings.

`window_compare.py` answers the window question with numbers rather than
assertion. Same rule, same thresholds, three windows, 28 ad sets:

| window | spend in window | pause | keep | exempt | no data | budget cut |
|---|---|---|---|---|---|---|
| today | $971.86 | 18 | 6 | 4 | 0 | -$290/day |
| today, link metrics | $971.86 | 23 | 1 | 4 | 0 | -$365/day |
| last 7 days | $504.64 | 2 | 3 | 4 | 19 | -$20/day |
| last 7 days, link | $504.64 | 5 | 0 | 4 | 19 | -$45/day |
| **lifetime** | $2,468.63 | 10 | 5 | 13 | 0 | -$220/day |
| **lifetime, link** | $2,468.63 | 14 | 1 | 13 | 0 | -$270/day |

Three things that table settles:

- **A today-only read would have paused 18 of 28** - including **8 ad sets
  carrying 23 lifetime purchases between them**, because an ad set with no
  conversion in the last few hours reads as a total failure. The worst case is
  `Fabletics - v3LP @catshrank (3)`: 35 add-to-carts and 9 purchases on $156.85
  lifetime, the single best ad set in the account, which today spent $1.27 for
  nothing and would have been switched off for "0 ATC + CTR 0.00%".
- **`last_7d` excludes today**, which is why 19 of 28 read as no-data on that
  window - the 17 ad sets activated on the 27th were paused for the whole of the
  preceding 7 days. A 7-day window would have judged almost nothing.
- **The purchase exemption only works on a long window.** On lifetime it
  protects 13 ad sets; on today it protects 4. The exemption is what makes the
  rule safe, and it needs enough history to see a conversion.

Note the lifetime row says 10 pauses / -$220 while the run itself paused 9 /
-$205: `window_compare.py` reads the 16:40 audit snapshot and the write ran at
16:45, and in those five minutes `BOGO Statics (30) - Sportswear` moved from
4.75% to 5.01% CTR and fell out of the rule. Same point-in-time property as the
budget rule - the script that writes always re-reads fresh and prints the
timestamp it acted on.

## 2026-11-28 - $15/day -> $5/day across Interest Testing

`budget_15_to_5.py`. Every ad set at exactly $15.00/day in the campaign named
"Interest Testing" set to $5.00/day. 19 ad sets written, all verified by reading
the budget back.

- **8 live** - today's budget falls **-$80/day**
- **11 paused** - no spend effect until reactivated, but they would otherwise
  have come back on at $15

Selector is the budget, not the status, so paused ad sets are in scope
deliberately. Nothing between $14 and $16 other than the exact $15.00 group, so
the selection is complete rather than merely plausible.

Untouched because they are not at $15: `Fabletics - v10LP` ($150/day),
`Athleisure + Streetwear - v3LP @catshrank batch#66` ($100/day), two paused ad
sets at $50, and five already at $5.

### Two campaigns share the name "Interest Testing"

A name lookup returns both, and acting on a hardcoded id would have written to
whichever one the id happened to point at:

| id | status | lifetime spend | budget shape | ad sets at $15 |
|---|---|---|---|---|
| `120250331347530073` | ACTIVE | $2,646.26 | ABO | 19 |
| `120242986484350073` | PAUSED | $0.00 | CBO, $5/day | 0 |

The second is a dormant campaign created 2026-03-30 that has never spent. The
script resolves the collision **on evidence, not on an id**: of the campaigns
carrying the name, keep only those that actually hold an ad set at the budget
being changed. One survives, and if more than one ever did the script aborts
rather than guessing. Worth remembering when any future tooling looks this
campaign up by name.

### `lifetime_budget` comes back as the string "0"

Meta returns `"0"`, not `None` or `0`, for an ad set with no lifetime budget.
`if s.get("lifetime_budget"):` is therefore true for **every** ad set, which
tagged them all as lifetime-budgeted and silently bypassed the near-miss check
that exists to catch an ad set sitting just outside the selector. Test
`int(s.get("lifetime_budget") or 0) > 0`. Same class of defect as the silent
empty list: a falsy-looking value that is not falsy turns a safety check into a
no-op without erroring.

### Note on what this cut

Two of the three best ad sets in the account are in the 8 that went live-to-$5:
`Fabletics - v3LP @catshrank batch#66 (6)` (5 purchases, $316 spend) and
`Fabletics - v10LP @catshrank batch#66 (6)` (2 purchases, $319). The rule asked
for was budget-based, so they were in scope and were changed; flagging it here
because the two highest-spending earners in the campaign are now on the account
minimum.

### Projecting a day's spend - `spend_today.py`

Answers "what will I spend today if I let everything run" and gets three things
right that the obvious version gets wrong.

**Summing daily budgets is wrong, in a knowable direction.** A daily budget caps
the ad set's whole day, not the time left in it. After the $15 -> $5 cut, an ad
set that had already spent more than $5 could spend nothing further today, so
the budget sum counts money that cannot be spent. Per ad set:

    today_total   = max(spend_so_far, daily_budget)
    still_to_come = max(0, daily_budget - spend_so_far)

**"Turned on" is two different things.** 59 ad sets had `status == ACTIVE`; only
**14** could spend. The other 45 read `effective_status == CAMPAIGN_PAUSED` -
own switch on, campaign above them off, $0 contribution. They would add roughly
$700/day if those campaigns were reactivated. An ad set with no ACTIVE ad also
spends nothing whatever its own toggle says, so ads are counted per ad set.

**Budget capacity is not the same as delivery capacity**, so it is checked
rather than assumed: compare each ad set's budget with the most it has actually
spent in a day (yesterday, and the 7-day average). On 2026-11-28 all 14 cleared
their budgets on both measures, so there was no delivery discount to apply and
the budget-based figure was a real expectation. When an ad set has never spent
near its budget, the script reports its proven ceiling instead.

Result for 2026-11-28: **$205.00 expected** ($8.44 spent by 14:03 Chicago,
$196.56 to come, $256.25 upper bound at Meta's 25% daily overshoot), against
$1,149.49 the previous day.

Two bugs found in the first cut of this script, both worth remembering:

- **Order of the classification branches matters.** Testing for CBO before
  testing `effective_status` put ad sets from a PAUSED CBO campaign into the
  spending bucket and counted a $5/day campaign budget that could not be spent.
  Check deliverability first, budget shape second.
- **A total and its upper bound must be built from the same set.** CBO campaign
  budgets were added to the expected total but not to the overshoot bound, so
  the "upper bound" came out *below* the expected figure - $256.25 against
  $310.00. A bound that is lower than the thing it bounds is the only reason
  this was caught; it would otherwise have read as plausible.

### `updated_time` is account-local, not UTC

Meta returns `'2026-11-28T13:59:50-0600'` - the account's timezone with offset.
Truncating to `[:19]` to print it silently drops the offset and invites reading
it as UTC, which on this account is a 6-hour error. Keep the offset, or convert
explicitly.

This mattered: three live ad set budgets were modified at 13:55, 13:59 and 14:00
account time, against this tooling's own writes at 13:43 - including
`Fabletics - v3LP @catshrank batch#66 (6)`, set to $5 by `budget_15_to_5.py` and
reading $50 seventeen minutes later. The other two moved down ($150 -> $50 and
$100 -> $50). Those three are $150 of the $205. External edits to this account
are frequent enough that any projection should state the time it was read.

## Unit economics of a $64.95 order - `unit_econ_6495.py`, `offer_6495.py`

Every input read from Shopify or Meta; nothing estimated.

| input | value | source |
|---|---|---|
| price | $64.95 | V10 tier 1 |
| **units shipped** | **2 leggings** | orders #1266/#1267/#1268 |
| COGS | $8.99-$9.99/unit, **$18.98/order** | `inventoryItem.unitCost` |
| processing | **2.57% + $0.30** = $1.97 | `transactions.fees[]`, 42 legs |
| shipping charged | $0.00 | the orders themselves |
| **gross contribution** | **$44.00/order** | |

**Answer: 3 orders before ad cost. With ad cost, never** - the true blended CPA
is $86.15 (30d) and $100.92 (7d) against a $44.00 break-even, so each sale loses
$42-57 and volume makes it worse. Clearing $100 on 20 orders needs CPA at or
below $39.00, a 55% fall from today.

### Three findings that changed the answer

**1. A $64.95 order ships TWO garments, not one.** It is the B1G1F offer: one
line at $64.95, one at $0.00. Reasoning from the price alone would have used
one unit of COGS and overstated contribution by ~$9.50/order.

**2. The $6.99 supplier price is stale.** Variants at $6.99 belong to a DRAFT
product (`/products/seamless-scrunch-...`). What actually sells is UltraSculpt
at **$8.99-$9.99**, with $14.99 and $24.99 on some lines. Averaging unitCost
across every variant priced at $64.95 gave $4.67 - a blend of a $2.99 draft bra
and a $6.99 draft legging, which is no real order's COGS. Read COGS from the
order lines that shipped, never from a price-matched variant list.

**3. `unitCost` is NOT SET on many selling variants**, so per-order COGS is
often incomplete. This is a data gap that silently biases any margin
calculation downward in coverage and upward in apparent margin.

### Two leaks found while reading the orders

**The $64.95 price does not reliably ship 2 units.**

| order | total | units | discounts | gross |
|---|---|---|---|---|
| #1268 | $64.95 | 2 | $64.95 | $44.00 |
| #1263 | $64.95 | **3** | $64.95 | $34.51 |
| #1265 | $67.94 | **7** | **$259.80** | **-$0.54** |

#1263 carries two lines at $64.95 and one at $0.00 - the duplicate-line
behaviour of the native BXGY, where a duplicate gets the promise but not the
price. #1265 shipped **seven garments for $67.94**; it loses money before a cent
of ad spend. Both are the stacking class of defect, not pricing.

**Free shipping is granted on orders below the threshold.** The $64.95 orders
all show `totalShippingPrice $0.00`. The $75 threshold is being evaluated
against the pre-discount subtotal ($129.90), so a $64.95 order ships free and
the shipping cost is absorbed.

### True CPA vs Meta's CPA

Meta reports 153 lifetime purchases; dividing spend by Shopify's own order count
is the honest figure, since this pixel over-reports (two senders plus internal
traffic). Test and Trybe gift orders are excluded by tag.

| window | Meta spend | Shopify orders | revenue | true CPA | true AOV | true ROAS |
|---|---|---|---|---|---|---|
| last 7d | $1,513.86 | 15 | $1,180.23 | $100.92 | $78.68 | 0.78 |
| last 30d | $2,067.61 | 24 | $1,605.71 | $86.15 | $66.90 | 0.78 |

ROAS 0.78 is before COGS, so the account loses money on every cohort at present.

## 2026-11-30 - "Creative/Interest Testing" build - BUILT AND VERIFIED

> The billing block below was cleared by the owner; the build then ran to
> completion. Three further Meta traps surfaced on the way through and are
> recorded at the end of this section.

Everything is built and validated. It cannot be written, because the ad account
is **`account_status = 3 (UNSETTLED)`** with **$873.87 outstanding**. Meta
refuses every write with code `200 / 4841021`, "Ad account can't be edited".
Reads are unaffected. Resume the build the moment the balance clears; it is
fully checkpointed and idempotent.

### What is ready

`build_campaign.py` (dry run passes, validation PASSes):

| step | detail |
|---|---|
| campaign | `Creative/Interest Testing`, shell copy of Interest Testing, PAUSED |
| ad sets | the 10 selected, each **$5.00/day**, PAUSED |
| schedule | `2026-12-01T00:00:00-0600` = 00:00 CT / 01:00 ET |
| ads | 100, rebuilt on the v10 landing page |
| creatives | 90 new (creatives are immutable) |

`deep_copy` is deliberately not used: it returns "Copy request is too large" on
ad sets with more than a handful of ads, and would carry the source ads across
on the wrong landing page. Shell copy plus explicit ad creation instead.

### The 10, resolved by (ad set name + campaign name)

They span **four** campaigns, so a name-only match would have pulled the wrong
objects. One label was ambiguous: three ad sets matched the truncated
`PDP Template | Creatives: Halara Inspiration...`. It was resolved against the
screenshot row's own numbers - $40.00/day, $496.72 spent, 8,030 impressions, 291
link clicks, CTR 4.67%, 9 purchases - which matched `120249810851490073`
uniquely. The rejected two were `PDP: Gym ...` ($50/day, $124.75) and
`PDP: GymShark ...` ($10/day, $0.00, different campaign).

### Stale offers found and removed - 254 edits across all 90 creatives

| removed | uses |
|---|---|
| `N for $X each` (4 for $40, 5 for $16, 5 for $40) | 106 |
| `up to 50/60/70% off` | 93 |
| destination link -> v10 | 69 |
| `$49.95` -> `$64.95` | 41 |
| in-body product URL -> v10 | 20 |
| `Buy More, Save More` | 12 |
| `EARLY BLACK FRIDAY` | 6 |
| headline emptied -> verified fallback | 6 |

Twenty ads carried a **hardcoded URL inside the body copy** pointing at
`/products/ultrasculpt-everyday-legging-b2g1f-49-95` - a different product on
the retired $49.95 offer. A link-only fix would have left those pointing at the
wrong page from inside the ad text.

### Only VERIFIED offer language is written in

B1G1F at $64.95 is confirmed twice: discount `1470042931251` is ACTIVE, and
orders #1266/#1267/#1268 each shipped 2 units for $64.95. **The $99 and $129.95
rungs are not injected into any copy**, because they appear nowhere - not as a
discount, not on the live page. Removing a stale claim is safe; inventing one is
not.

### The v10 page contradicts the brief

Live page, read as CelesteQAbot via the myshopify origin:

| phrase | occurrences |
|---|---|
| **Buy 2 Get 1 Free** | **42** |
| Buy 1, Get 1 Free | 2 |
| Buy 2 Get 2 Free | 1 |
| Buy 3 Get 3 Free | 1 |

`$99` and `$129.95` appear **zero** times. The driver is the product metafield
`custom.offer_family = b2g1f` with `offer_primary_label = ["Buy 2 Get 1 free"]`
and `offer_secondary_label = Buy 4 Get 2 Free` - the stale-metafield trap. Fix
it in the data before this campaign is switched on, or the ads and the page
disagree.

### Two bugs caught by the validation gate, before anything was created

**1. The copy cleaner corrupted the landing-page URL.** A normalisation rule
that repaired welds like `included30-day` by splitting letter-from-digit also
turned `leggings-v10-0` into `leggings-v 10-0`, breaking the in-body v10 URL in
20 ads. URLs are now masked before any text tidying runs, and every removal
substitutes a space so the weld repair is unnecessary. **No text-tidying rule
has any business inside a URL.**

**2. The cleaner produced broken copy on the first pass** - dangling `and`,
words welded together, and one headline reduced to a single emoji
(`Buy More, Save More ... Up to 60% Off` -> one character). Removal alone is not
cleaning: there is now a normalisation pass for dangling conjunctions and
separator runs, and any headline or description left with fewer than 4
alphanumeric characters falls back to verified copy.

The gate re-derives all 90 creatives and asserts no stale fragment survives and
every destination link is the v10 page. It refuses to build on failure.

### Checkpoint ordering defect - fixed, with one artefact left behind

The first run saved the new campaign id **after** renaming it. The copy
succeeded, the rename was refused, and the id was never recorded - leaving an
orphan campaign **`120251059785370073 "Interest Testing - Copy"`** (PAUSED,
empty) that a re-run would have duplicated. The id is now written to the
checkpoint immediately on creation, with the rename a separate resumable step,
and the checkpoint has been seeded with the orphan so the resume adopts it.

**That orphan cannot be renamed or deleted until the billing block clears.**

### Built, and verified by independent read-back

`verify_build.py` reads the API rather than the checkpoint - a checkpoint only
records what the script believed it did. **All checks passed.**

| check | result |
|---|---|
| campaign named exactly `Creative/Interest Testing`, PAUSED, ABO | OK |
| exactly 10 ad sets, no more | OK |
| every ad set $5.00/day | OK |
| every ad set PAUSED | OK |
| every ad set starts `2026-12-01T00:00:00-0600` (00:00 CT / 01:00 ET) | OK |
| the 10 names match the 10 selected | OK |
| 100 ads, every one PAUSED | OK |
| every destination link is the v10 page | OK (0 off-page) |
| no stale offer language survives | OK (0 hits) |
| the 10 SOURCE ad sets unmoved and unrenamed | OK |

Campaign `120251059785370073`. All 7 `?trybe=` creator-attribution codes
survived the link rewrite.

### Three more Meta traps, found during the build

**1. `start_time` cannot be set after a copy exists.** Meta stamps a copied ad
set's `start_time` with the moment of copying, then refuses to edit it -
"Start Time Can't Be Edited" (`100/1487057`) - because that moment has already
passed. The schedule has to be passed to the `/copies` call itself, which does
accept it and does hold. A follow-up `POST /{adset_id}` never works.

**2. `standard_enhancements` is returned on read and rejected on write.**
"Creative should not include standard enhancements ... has been deprecated"
(`100/3858504`), present on **40 of the 90** source creatives. Exactly the same
shape as the `image_url` / `image_hash` trap already recorded above: Meta hands
back a field it will not accept. Strip `standard_enhancements` and
`standard_enhancements_catalog` from `creative_features_spec` before writing.

**3. A guessed `degrees_of_freedom_spec` is worse than none.** The first audit
did not request that field, so `c.get("degrees_of_freedom_spec")` was always
None and a hardcoded fallback fired on every creative - and the fallback
invented `{"standard_enhancements": OPT_OUT}`, the one key Meta rejects. Every
creative was refused. **If a field has to be carried across, fetch it; do not
supply a default for a field whose correct value lives on the source object.**
The sources carry up to 84 feature keys each, all OPT_OUT - nothing a guess
would have reproduced. `contextual_multi_ads` and `instagram_user_id`
(`17841410048617145`) are carried across for the same reason.

### Checkpoint ordering - the same defect, twice

It bit once on the campaign and again on the ad sets: copy succeeds, the
follow-up edit fails, and the new id is never recorded, so the object exists
outside the checkpoint and a re-run duplicates it. Both now record the id
immediately on creation with the edit as a separate resumable step.

The ad set artefact (`Fabletics - v3LP @catshrank (3) - Copy`, empty, PAUSED,
`start_time` stamped 20:15 and uneditable) was deleted after confirming it held
zero ads - it could never carry the requested schedule, and leaving it would
have broken the "only these 10" requirement.

### Still outstanding - the PDP contradicts the ads

Unchanged from the analysis above: the live v10 page renders **"Buy 2 Get 1
Free" 42 times**, `$99` and `$129.95` zero times, driven by
`custom.offer_family = b2g1f`. The ads now say "Buy 1, Get 1 Free", which is
what checkout actually does. **Fix the metafield before this campaign is
switched on.**

## 2026-12-01 - wrong prices and offers corrected (`fix_copy.py`)

The owner spotted wrong offers in the live ad copy. They were right, and the
first cleaner had reported a clean pass. 53 of the 90 creatives were wrong.

### What was actually in the copy

| wrong | uses | fixed to |
|---|---|---|
| `Get 15% OFF your first order of $150 or more when you sign up for Email + SMS.` | 40 | removed |
| `BUY 2 GET 3 FREE \| $16 each \|` | 28 | `BUY 1 GET 1 FREE \|` |
| `2 pairs $49.95` (in MATHEMATICAL BOLD digits) | 10 | `$64.95` |
| `Buy 3, Get 3 Free` | 12 | removed from body, `Buy 1, Get 1 Free` in headlines |
| `$40 each` / `$40 Lululemon` / `($40 each ...)` | 6 | removed |

Live campaign after the fix - every construction, read from the raw creative
JSON of all 90 creatives:

| offer claim | uses |  | money token | uses |
|---|---|---|---|---|
| Buy 1, Get 1 Free | 194 |  | **$64.95** | 56 |
| Buy 1 Get 1 Free | 58 |  | **$75** | 35 |
| Buy one pair, Get one Free | 25 |  | | |
| Buy one get one free | 1 |  | | |

Nothing else. All structural checks still pass: 10 ad sets, $5.00/day, PAUSED,
starting 2026-12-01T00:00:00-0600, 100 ads PAUSED, every link on v10.

### Three reasons the first cleaner missed all of this

**1. Rules written around the examples in front of it.** It removed
`N for $X each` because that is the shape it had seen, so a bare `$16 each` and
`$40 each` walked past, and `BUY 2 GET 3 FREE` - a rung nobody thought to look
for - was never considered.

**2. ASCII digits cannot match bold Unicode digits.** Ten creatives write the
price as `$<MATHEMATICAL BOLD>49.95`. The rule `\$\s?49\.95` cannot match it.
It is pixel-identical to a human and invisible to the regex. Any price scan on
this account must fold Unicode decimal digits to ASCII first -
`unicodedata.digit()` over `category(ch) == "Nd"`. Python's `\d` does match
Unicode digits, so `\$\s?\d\d[.,]\d\d` works where a literal `49` does not.

**3. The validation shared the cleaner's assumptions, so it confirmed its own
blind spots.** The gate looked for `N for \$X` and `buy 2 get 1` - the same
patterns the removal rules used - and reported a clean pass over copy that
still said `BUY 2 GET 3 FREE | $16 each`. **A check derived from the thing it is
checking is not a check.**

The gate is now independent and inverted: find EVERY money token and EVERY
buy/get/free construction in the raw creative JSON, fold Unicode digits, then
subtract a short allow-list of what is verified true (`$64.95`, `$75`,
Buy 1 Get 1 Free). Anything left over fails the build. It cannot be blind to a
pattern nobody predicted, because it does not enumerate wrong patterns at all -
it enumerates all of them and permits a few.

This is the same lesson already recorded under "A detector gate can hide a whole
population": re-scan with a detector keyed on a different property.

## 2026-11-30 22:31 CT - Creative/Interest Testing is LIVE

Switched on at the owner's explicit instruction. `activate.py`.

| | |
|---|---|
| campaign | ACTIVE / ACTIVE |
| ad sets | 10, all ACTIVE |
| ads | 100, all effective_status ACTIVE |
| budget | **$50.00/day** (10 x $5.00) |
| delivery begins | **2026-12-01T00:00:00-0600** = 12:00 AM CT / 1:00 AM ET |
| spend at switch-on | $0.00, as expected - the start time is in the future |

Order is ads -> ad sets -> campaign, so the campaign is the last switch thrown
and nothing can deliver while the layers beneath it are half-configured. The
reverse order briefly exposes a live campaign over ad sets that are not ready.

Pre-flight refuses to run unless `account_status == 1`, the campaign still
carries its expected name, there are exactly 10 ad sets, every one is at
$5.00/day, and there are exactly 100 ads.

**All 100 ads came back `effective_status: ACTIVE` immediately, not
`PENDING_REVIEW`** - worth knowing for future builds on this account. New
creatives built from already-approved source creatives did not re-enter review
here, so a scheduled start does not need a review buffer in front of it.

### Still unresolved at launch

The v10 PDP renders **"Buy 2 Get 1 Free" 42 times** from
`custom.offer_family = b2g1f`, while every ad now reads "Buy 1, Get 1 Free".
Checkout honours B1G1F, so the ads match what a buyer actually receives, but the
landing page contradicts the ad that brought them. Flagged to the owner three
times; the campaign was switched on before it was fixed.

## 2026-12-01 - why Meta reported 2 purchases when Shopify had 3

> **CORRECTED 2026-12-02. The shop.app explanation below is WRONG.** It was
> inferred from aggregate counts (6 celestelamour vs 3 shop.app) without
> breaking them down per hour. Per hour, EVERY order splits 2 x
> celestelamour.com + 1 x shop.app - the shop.app event is the browser pixel
> on the Shop Pay confirmation page and it happens on all three. The device
> claim is wrong too: #1273 is the Android order, #1271 and #1272 are
> iPhone. See the corrected section at the end of this file.

Shopify recorded 3 orders, all carrying `utm_campaign = Creative/Interest
Testing`. Meta attributed 2. The owner was right, and the gap is structural,
not a reporting lag.

| order | UTC | wallet | utm_term | Meta |
|---|---|---|---|---|
| #1271 | 08:07 | **SHOPIFY_PAY** | Athleisure + Streetwear - v3LP @catshrank (3) | **missing** |
| #1272 | 13:42 | APPLE_PAY | Fabletics - v10LP | attributed |
| #1273 | 19:28 | SHOPIFY_PAY | Athleisure + Streetwear - v3LP @catshrank batch#66 (6) | attributed |

Meta's revenue figure settles it: **$172.84** = $64.95 (#1272) + $107.89
(#1273) exactly. #1271 is absent, not mis-attributed. It appears in **no**
attribution window (1d/7d/28d click, 1d/7d view), under **no** purchase
action_type, and in **no** other campaign - account-wide is 2.

### The cause: the Purchase event fired from a different domain

Pixel `1422010409258940` received **9 Purchase events** on Dec 1 - three per
order, from three senders. Broken down by URL:

| source URL | events | = orders |
|---|---|---|
| `https://celestelamour.com/` | 6 | 2 |
| **`https://shop.app/`** | **3** | **1** |

and by device: `mobile_iphone` 6, `mobile_android_phone` 3.

One order completed checkout **on shop.app**, Shop Pay's own domain. Meta's
`_fbp` / `_fbc` cookies are first-party to `celestelamour.com` and do not exist
on `shop.app`, so that Purchase reached Meta with no click identity attached and
could not be tied to the ad.

It is #1271 by elimination: #1272 was Apple Pay on an iPhone, and #1273 is
attributed - which it could only be if its event carried the celestelamour
cookie. That leaves #1271 as the shop.app / Android one. (Shop Pay sometimes
completes inline on the merchant domain and sometimes redirects to shop.app;
that is the difference between #1273 and #1271, not Shop Pay itself.)

Corroborating signature: the ad set shows **2 add-to-carts and 0 purchases**
today. Meta held the click identity through ATC on celestelamour.com and lost it
at the purchase step - exactly what a cross-domain checkout looks like.

### Scale of the blind spot

Since 2026-11-01, test and Trybe orders excluded:

| wallet | orders | share | revenue |
|---|---|---|---|
| **SHOPIFY_PAY** | **15** | **68.2%** | $954.48 |
| card / other | 5 | 22.7% | $520.53 |
| APPLE_PAY | 2 | 9.1% | $117.89 |

**Two thirds of orders go through Shop Pay.** Every one that completes on
shop.app rather than inline is invisible to Meta's click attribution. Today that
was 1 of 3 orders and $64.95 of $237.79 - Meta under-reported revenue by 27%.

### What follows

- **Judge this campaign on Shopify's UTMs, not Meta's purchase column.** Meta's
  number is a floor, not a count. `attrib_gap.py` lines the two up.
- The fix is server-side: Shopify's Meta sales channel must share Purchase via
  the Conversions API with customer data for advanced matching (email, phone),
  and a stable `event_id` for dedup. Automatic matching is already on at the
  pixel (`em, fn, ln, ge, ph, ct, st, zp, db, country, external_id`), so the gap
  is the missing server-side send for the shop.app path, not the pixel config.
- **Three Purchase events per order** is its own risk. Dedup is holding today -
  9 events became 2 conversions plus 1 unattributed - but if an `event_id` ever
  drifts between senders this flips from under-counting to 3x over-counting.
  This is the same multi-sender problem already recorded under
  "Meta ATC/IC inflation".

## 2026-12-02 - CORRECTION, and what the Events Manager screen actually says

### My shop.app explanation was wrong

Per-hour, split by source URL:

| hour (UTC) | order | celestelamour.com | shop.app | device |
|---|---|---|---|---|
| 08:00 | #1271 | 2 | 1 | iPhone |
| 13:00 | #1272 | 2 | 1 | iPhone |
| 19:00 | #1273 | 2 | 1 | Android |

**Every order has the identical split.** The single `shop.app` event per order is
the browser pixel firing on the Shop Pay confirmation page; the two
`celestelamour.com` events are the server sends. It is not unique to #1271, so
it cannot explain why #1271 alone is unattributed. The aggregate 6-vs-3 looked
like "one order came from shop.app" and I read it that way without checking the
per-hour breakdown. **An aggregate that is consistent with a hypothesis is not
evidence for it; break it down along the axis that would falsify it.**

### "3 purchases" in Events Manager is 3 EVENTS for 1 ORDER

Events Manager counts events RECEIVED, before deduplication and before
attribution. Meta's own tooltip on that screen says so: *events are unattributed
and may be discarded due to deduplication, data policies and more; total events
here may differ from the attributed conversions in your ad campaigns.*

The hovered bucket (Dec 1, 7:00AM-1:00PM) shows Browser 1 + Server 2 = 3. That
is **one order sent three times** by three senders - the browser pixel,
Conversions API via Shopify, and Conversions API with Meta. The same screen's
"Additional conversions reported from the Conversions API: **+100% vs pixel
alone**" is the same fact stated another way.

Across Dec 1 the pixel received **9** Purchase events for **3** orders - exactly
3 each. Dedup collapses each trio into one conversion. So 3 events = 1 purchase,
and the screenshot is not evidence of a third attributed purchase.

### What the #1271 gap is NOT

Ruled out by evidence:

- **not lag** - Dec 1 re-read a day later still reads 2 purchases / $172.84
- **not Shop Pay or cross-domain** - identical event split on all three orders
- **not a broken CAPI** - all three orders sent all three events
- **not poor matching** - Purchase EMQ is 9.0/10 and 100% of Purchase events
  carry hashed email, first/last name, city, state, ZIP and country
- **not a missing attribution window** - absent from 1d/7d/28d click and
  1d/7d view alike
- **not mis-attribution elsewhere** - account-wide Dec 1 is 2 purchases

The event plumbing is identical across all three orders, so the cause is not
configuration. What differs is only whether Meta could tie that one buyer to a
paid click.

### What it most likely IS - and where to confirm it

Two candidates remain, neither visible through the Marketing API:

1. **Discarded at deduplication.** The tooltip names this explicitly. If
   #1271's three events shared an `event_id` with another order's, Meta would
   count them as received and then drop them as duplicates - producing exactly
   this pattern. Check Events Manager -> Purchase -> View details ->
   Deduplication.
2. **Data-policy exclusion for that user** (iOS ATT opt-out). Meta receives the
   event, counts it, and is not permitted to use it for ad attribution. Per
   user, not per platform - #1272 was also an iPhone and did attribute.

Also worth opening: the **Diagnostics tab carries 1 open issue** on this
dataset.

### The practical position

Meta's purchase column under-reports and should be treated as a floor. Dec 1
truth: **3 orders, $237.79, on $85.83 spend - true ROAS 2.77**, against the 2.02
Ads Manager shows. `attrib_gap.py` reconciles the two sides on demand.
