# Interest test — five ad sets, 2026-10-20

Campaign **Creative Testing** `120250241724630073` (ABO). All five ad sets created
**PAUSED**, $5/day each ($25/day total), awaiting approval to launch.

## Why these five interests

Ranked from account history, 2026-08-22 → 2026-10-20, consolidated by interest
stack because the same stack was split across several ad sets (Lululemon ran in 3,
Gymshark in 3, Fabletics in 2).

| # | Interest stack | Spend | Purch | Revenue | ROAS | $/ATC |
|---|---|---:|---:|---:|---:|---:|
| 1 | Lululemon Athletica | $461.08 | 11 | $579.80 | 1.26 | $6.78 |
| 2 | Gymshark + Adidas + Nike Women + Fitness equipment | $320.58 | 6 | $433.50 | 1.35 | $8.91 |
| 3 | Athleisure + Streetwear | $164.15 | 2 | $161.12 | 0.98 | $10.94 |
| 4 | Physical fitness | $135.59 | 1 | $124.85 | 0.92 | $7.53 |
| 5 | Fabletics | $240.32 | 4 | $177.78 | 0.74 | $7.75 |

Only the top two have a sample worth the name. The 95% bands on 3–5 overlap each
other completely, so they are one undifferentiated tier, not a ranking.

Interest targeting took 23% of spend at ROAS 0.77 against broad's 0.64, which is
the finding that motivated the test.

## Structure

| | |
|---|---|
| Ad sets | 5, one interest stack each, `is_dynamic_creative=false` |
| Ads | 18 per ad set, **90 total**, all ACTIVE within paused ad sets |
| Creatives | **18**, shared across all five ad sets, each used exactly 5× |
| Copy | 5 bodies / 5 titles / 5 descriptions per ad, `DEGREES_OF_FREEDOM` |
| Landing page | `/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0` |
| Targeting | US, 18–65, women, automatic placements, Advantage+ audience OFF |
| Budget | $5.00/day per ad set |

Creatives are shared because `url_tags` is fully dynamic — `{{adset.name}}`,
`{{adset.id}}`, `{{ad.name}}`, `{{placement}}` — so one creative reports correctly
from all five ad sets. 35 of the 90 ads (7 Trybe videos × 5) carry their
`?trybe=<id>` attribution param through to the new landing page.

Automatic placements is deliberate: all five source ad sets ran automatic, and at
$5/day restricting placements only narrows the auction.

`bid_strategy` reads `None` at the ad set level. That is inherited from the
campaign's `LOWEST_COST_WITHOUT_CAP`, not missing — the delivering Higgsfield
Videos ad set reads `None` the same way.

## Excluded: 6 creator partnership ads

Ashly Eikeness ×3, Mishka Linton Vernon, Tawna Smith, Taylor Mackenzie.

Their creatives run under the **creator's** page and Instagram identity, so a new
creative cannot be built for them:

```
You don't have required permission to access this profile
To create posts for Page 1318048214715617, contact an admin to get permission for Advertiser role
```

Because the landing page lives inside the creative and `url_tags` cannot be edited
on a live creative, including them would have meant 6 ads pointing at the *old*
landing page. They stay in the Videos ad set. A partnership ad also cannot carry
multiple texts at all — the copy belongs to the creator's post.

## Known trade-off, accepted

90 ads on $25/day is ~$0.28 per ad per day, about 5 impressions each at this
account's ~$57 CPM. Meta will concentrate on a few ads per ad set and most will
stay at zero. This was raised before building and the full library was chosen
deliberately. The read to trust here is **ad set vs ad set** (the interest test),
not ad vs ad.

## Verified

- 90/90 ads pass every check: `DEGREES_OF_FREEDOM`, 5 bodies, 5 titles, video in
  `object_story_spec`, no media in `asset_feed_spec`, new landing page, dynamic
  UTMs, multi-advertiser opt-out, ACTIVE, no issues
- 5/5 ad sets non-dynamic, $5/day, correct interest ids, Advantage+ audience off
- `meta_ad_guard.py --adset <id> --all` → PASS (0 fail, 0 warn) on all five
- 90 ads resolve to 18 distinct creatives, each used exactly 5 times
- Landing page returns HTTP 200 at $49.95

Impressions remain the only proof of delivery. Run the guard again a few hours
after launch.
