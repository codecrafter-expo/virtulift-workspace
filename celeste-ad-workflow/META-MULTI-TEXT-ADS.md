# Running 5 copy variations on one Meta ad (and why ours silently stopped delivering)

**Date:** 2026-10-17 · **Account:** act_1197919442286046 · **Campaign:** Creative Testing (`120250241724630073`)

## The symptom

32 ads across three ad sets took **zero impressions and $0.00** for ~19 hours while
sitting `ACTIVE` with no disapprovals, no issues, healthy video assets and working
previews. Every one of them carried 5 primary-text variations.

The cross-tab that located it — every ad in the account, lifetime:

| creative | ad set | ads | delivered | impressions | spend |
|---|---|---:|---:|---:|---:|
| 1 text | normal | 70 | 63 | 41,758 | $1,848.23 |
| 1 text | Dynamic Creative | 18 | 18 | 1,917 | $168.90 |
| **5 texts** | **normal** | **779** | **492** | **147,017** | **$9,114.99** |
| **5 texts** | **Dynamic Creative** | **32** | **0** | **0** | **$0.00** |

Body count does not predict delivery. The ad set's Dynamic Creative flag does.

## Two distinct ways to put 5 texts on an ad

Meta has two features that both land in `asset_feed_spec`, and they are not
interchangeable.

### Multiple text options — what works here (492 delivering ads)

The real creative stays in `object_story_spec`. **Only** the text lives in
`asset_feed_spec`, tagged `DEGREES_OF_FREEDOM`. This is the "+ Add text option"
button in Ads Manager. The ad set stays `is_dynamic_creative=false` and holds as
many of these ads as you like — ours run 5, 15, even 16 per ad set.

```jsonc
// object_story_spec — video, link and CTA
{ "page_id": "...", "instagram_user_id": "...",
  "video_data": { "video_id": "...", "image_hash": "...",
                  "call_to_action": { "type": "SHOP_NOW",
                                      "value": { "link": "https://..." } } } }

// asset_feed_spec — TEXT ONLY. no videos, no link_urls, no ad_formats
{ "optimization_type": "DEGREES_OF_FREEDOM",
  "bodies":       [ {"text": "..."}, ... 5 ],
  "titles":       [ {"text": "..."}, ... 5 ],
  "descriptions": [ {"text": "..."}, ... ] }
```

### Dynamic Creative — what we built by mistake

Moving the video, `link_urls`, `call_to_action_types` and `ad_formats` *into*
`asset_feed_spec` makes it Dynamic Creative (`optimization_type: "REGULAR"`).
Meta then flips the ad set to `is_dynamic_creative=true`, **and a Dynamic Creative
ad set serves at most one ad.** The other ads stay `ACTIVE` and simply never serve.

## Three traps

1. **The API validates none of this.** Creating the creative, creating the ad and
   swapping a creative onto a live ad all return `200`. Delivery is where it fails,
   so a successful write is not evidence the ad can serve. Only impressions are.

2. **`is_dynamic_creative` is immutable, and lies about it.** `POST` with
   `is_dynamic_creative=false` returns `{"success":true}` and the field still
   reads `true`. The ad set must be recreated.

3. **A malformed probe looks like a missing capability.** Our first
   `DEGREES_OF_FREEDOM` attempt failed with *"The link field is required"* — because
   the payload kept `link_urls` in `asset_feed_spec` and left `video_data` out of
   `object_story_spec`. That is a bad payload, not an unsupported mode. It was read
   as a dead end and cost about a day.

`optimization_type` accepts: `REGULAR`, `LANGUAGE`, `PLACEMENT`, `BRAND`,
`LOCALIZED_PLACEMENTS`, `FORMAT_AUTOMATION`, `DOF_MESSAGING_DESTINATION`,
`ACO_AUTOFLOW`, `MULTI_CREATOR`, `UNIFIED_PROFILE_VISIT_DESTINATION`. Of these only
`DEGREES_OF_FREEDOM` (and `PLACEMENT`, for 54 older image ads here) is proven to
deliver multi-text in a normal ad set in this account.

## The rebuild

`Higgsfield Videos` was recreated non-Dynamic and now holds **11 ads × 5 variations**
— 8 Higgsfield videos plus 3 proven winners whose originals were also dark. Targeting,
budget, promoted object and attribution were copied verbatim from the old ad set, so
the only changed variables are the DC flag and the creative shape.

| | old | new |
|---|---|---|
| ad set | `120250283713840073` (paused, renamed) | `120250295694490073` |
| `is_dynamic_creative` | `true` | `false` |
| `optimization_type` | `REGULAR` | `DEGREES_OF_FREEDOM` |
| ads × variations | 8 × 5, all dark | 11 × 5 |
| start | — | 2026-10-18 00:00 CT (01:00 ET) |

`Videos` and `Statics` still hold 24 dark 5-text ads between them and need the same
treatment, deliberately held back until impressions confirm this fix on live spend.

## Checklist before trusting a multi-text ad again

- [ ] `asset_feed_spec` has **no** `videos` / `images` / `link_urls` / `ad_formats`
- [ ] `optimization_type` reads back as `DEGREES_OF_FREEDOM`
- [ ] the ad set reads `is_dynamic_creative=false` **after** the ads are inserted
- [ ] `url_tags` and `contextual_multi_ads` are set **at creative creation** — neither
      can be changed on a live creative
- [ ] each ad's existing link is carried over verbatim, so params like `?trybe=<id>`
      survive the rebuild
- [ ] **impressions > 0** within a few hours of the start time — the only real proof
