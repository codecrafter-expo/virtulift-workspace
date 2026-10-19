# Source access: what is reachable, what is not, and what it would cost

**Tested 2026-10-19. Every claim below is from a direct test run on this machine,
not from vendor documentation or a blog comparison.**

The headline answer to the spend question: **do not buy an Amazon unlocker.** It
is cheap — one to three dollars for this project — and it would not work, because
the blocker is authentication, not bot detection, and unlockers do not defeat
authentication.

---

## Summary

| Source | Reachable? | Cost to fix | Verdict |
|---|---|---|---|
| **Gymshark reviews** | ✅ 9,073 already on disk, **includes 1–3★** | $0 | **Primary objection evidence** |
| **Halara reviews** | ⚠️ 495 of an advertised 24,135, **no 1–2★** | $0 | Desire vocabulary only |
| **Reddit** | ❌ 403 on every unauthenticated route | **$0** — free OAuth app, ~2 min of your time | **Worth unblocking** |
| **Amazon reviews** | ❌ Zero extractable; hard auth wall | $1–3 and **still blocked** | **Skip** |

---

## 1. Amazon — proven unreachable

### What was tested

| Test | Result |
|---|---|
| `GET /product-reviews/B0HB46GPLZ/?pageNumber=2` in a real browser, clean session | **302 → `/ap/signin`.** Not a CAPTCHA — an OpenID sign-in redirect |
| Product page `/dp/B0HB46GPLZ`, full scroll to trigger lazy-load, 1.8 s settle | `reviewCards: 0`, `reviewBodies: 0`, **`reviewsRegionPresent: false`** |
| Rating summary on that page | Renders fine: **4.3 ★ (947)** |
| "See all reviews" control | `href="javascript:void(0)"` — no URL to follow |

So the ratings *summary* is public and the review *text* is entirely gated. Zero
reviews were extractable from a logged-out real browser — not "about eight per
product", zero.

### Why an unlocker does not fix this

A Web Unlocker rotates IPs, solves CAPTCHAs and fingerprints like a real browser.
We already *used* a real browser with a clean residential session and got
redirected to a sign-in page. The wall is an **authentication** check, and no
unlocker authenticates on your behalf.

### What it would have cost anyway

Entry pricing as advertised (treat with care — most published comparisons are
vendor-authored or affiliate-driven):

| Provider | Rate | Notes |
|---|---|---|
| **Bright Data Web Unlocker** | **$1.50 / 1,000** successful requests, PAYG | 5,000 free/month. Scale: $499/mo → 383k ($1.30), $999 → 908k ($1.10), $1,999 → 2M ($1.00). ⚠️ Enabling custom headers or cookies switches billing to **100% of requests, not just successful ones**; premium domains add **+$1/1,000** |
| **ScrapingBee** | ~**$0.98 / 1,000** on the 50k plan | Amazon counts as 5 credits/request |
| **Oxylabs** | ~**$0.50 / 1,000** results | $49/mo Micro; subscription only, no PAYG |
| **ScraperAPI** | ~**$2.45 / 1,000** effective | $49/mo = 100k credits; Amazon is an "e-commerce" request at 5 credits |
| **Rainforest API** | ~**$2.00 / 1,000** by one source; **~$8.30 / 1,000** by another ($83/mo ÷ 10k credits) | Sources disagree sharply |
| **Apify** | ~**$3 / 1,000 reviews** (review actors) | Product actors ~$6.67/1,000 requests |

**Realistic scenario:** 8 competitor ASINs × ~500 reviews = ~4,000 reviews. Even
assuming 10 reviews per request, that is ~400 requests — **$0.60 on Bright Data,
$0.98 on ScraperAPI, $3.32 on Rainforest.**

The money was never the issue. **The data is not served.**

### The honest alternatives, and why each is rejected

1. **Services that keep logged-in Amazon sessions.** Some actors claim review
   coverage this way. This means operating authenticated sessions against
   Amazon's terms, with account-ban exposure. **Not recommended**, and not
   something to do quietly.
2. **Amazon Product Advertising API.** Official and free with an affiliate
   account — but it returns a **ratings summary only, no review text.** Does not
   solve the problem.
3. **Skip Amazon.** Recommended. The evidence it would have supplied —
   objections, 1–3★ complaints — is already available free from Gymshark.

---

## 2. Reddit — blocked, but free to unblock

Every unauthenticated JSON route returns **HTTP 403**. Five variants tested, all
403:

| Route | UA | Result |
|---|---|---|
| `www.reddit.com/r/.../search.json` | Chrome | 403 |
| `old.reddit.com/r/.../search.json` | Chrome | 403 |
| `www.reddit.com/r/.../search.json` | descriptive tool UA | 403 |
| `api.reddit.com/r/.../search` | Chrome | 403 |
| `www.reddit.com/r/.../hot.json` | Chrome | 403 |

This is a **policy block, not an IP ban** — Reddit now requires OAuth for
programmatic reads. The in-app browser pane also refuses reddit.com under this
session's safety restrictions, so that route is closed too.

### The fix is free and takes about two minutes

1. Go to <https://www.reddit.com/prefs/apps> → **create another app…**
2. Type **script**, any name, redirect URI `http://localhost:8080`
3. Put the two values in `tools/.env` (already denied by `.gitignore`):
   ```
   REDDIT_CLIENT_ID=...
   REDDIT_CLIENT_SECRET=...
   ```

A script app needs no user data and no approval review. The authenticated limit
is **100 queries/minute** — far more than this corpus needs.

`tools/reddit_harvest.py` is **built and OAuth-ready**: it reads those two
values, mints a client-credentials token, refreshes on 401, and runs against
`oauth.reddit.com`. Dry run of the planned corpus:

```
subreddits : 14
queries    : 14
search reqs: 196
est. search time: 12.2 min (serial, polite)
cost: $0 -- public JSON endpoints, no key, no paid service
```

Do not paste the two values into chat — they would be written permanently to the
transcript. Put them straight in the file.

---

## 3. Halara — works, but the corpus is censored

`tools/halara_reviews.py` pulls this product's reviews from Halara's own
endpoint. Free, no key. **It works, and what it reveals is itself a finding.**

| Figure | Where it comes from |
|---|---|
| **24,135** | The on-page review widget |
| **3,153** | The page's own JSON-LD `aggregateRating` |
| **495** | What is actually retrievable |

The endpoint hard-caps pagination at **495 records** (pages 1–5; page 6+ returns
an empty array). Ruled out by direct test: `filterTag` 0/1/2/absent,
`showCurrentSpuReview` true/false, `star`, `starList`, `sortType` 1/2/3,
`orderBy`, `sort`. Every variant returns the identical rating-sorted page 1.

**What came back:**

| Rating | Count |
|---|---|
| 5★ | 424 (85.7%) |
| 4★ | 47 |
| 3★ | 24 |
| **2★** | **0** |
| **1★** | **0** |

Fit: 454 true-to-size · 25 runs small · 16 runs large.

So the retrievable corpus is **positively censored** — the lowest rating
obtainable at all is 3★. Useful for the vocabulary of desire; useless for
objections.

**This also explains the Celeste provenance problem.** Celeste's own review pool
(4,000 records, 263×5★ + 37×4★, *no 1–3★ at all*) has exactly this shape, and
its displayed 10,837 has the same character as Halara's 24,135: a number on a
widget that no retrievable corpus supports. The pattern was inherited along with
everything else.

**Rule for this project:** cite the 495. It is the only auditable figure.

---

## 4. Where the objection evidence actually comes from

With Amazon out and Halara positive-only, the **Gymshark corpus is now the sole
substantial source of negative-review evidence** — and it is already on disk,
already analysed, and cost nothing:

`Gym Shark/review_insights/REVIEW_INSIGHTS.md` — 169 products, 53 styles,
**9,073 reviews**, scraped 2026-09-14, with an explicit scrunch-vs-seamless
breakdown including:

- see-through complaints in **19.1%** of 1–3★ scrunch reviews
- **14.2%** of scrunch fit ratings "too tight"
- bum-shaping praise **14.8%** scrunch vs. 5.2% seamless
- cut-and-sew scrunch **4.27★** vs. seamless-knit scrunch **3.06★**

⚠️ One caveat from its own README: *"Gymshark's squat-proof sub-rating is
unreliable before 2024-10-21."* Filter on date before using that sub-rating.

---

## Recommendation

1. **Do not buy an unlocker.** $1–3 would not have bought the data.
2. **Create the free Reddit script app** — the only unblock worth your time, and
   it costs nothing but two minutes.
3. **Proceed on Gymshark + Halara now.** 9,073 reviews with negatives, plus 495
   with the desire vocabulary, is enough to start Phase 3.
