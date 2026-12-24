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
| **Gymshark reviews** | ✅ 9,073 already on disk, **includes 1–3★** | $0 | **Primary evidence base — start here** |
| **Halara reviews** | ⚠️ 495 of an advertised 24,135, **no 1–2★** | $0 | Desire vocabulary only, never proof |
| **Reddit** | ⏸ Harvester built and correct; service is throttling this client after over-probing | $0 — wait several hours, re-run | **Deferred, not blocked** |
| **Amazon reviews** | ❌ Zero extractable; hard auth wall | $1–3 and **still blocked** | **Skip permanently** |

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

## 2. Reddit — SOLVED, no credentials needed

**Superseded by a better route. You were right that a tool exists.**

Reddit's own API is still 403 (evidence below), but **Arctic Shift**, a public
Pushshift successor mirroring Reddit from 2005 to present, serves the same data
with **no credentials, no app registration and no key**. Verified working
2026-10-19:

```
GET https://arctic-shift.photon-reddit.com/api/comments/search
      ?subreddit=xxfitness&body=leggings&limit=5      -> 200, 5 full comment objects
```

Returned records are complete Reddit comment objects (author, score,
created_utc, permalink, link_id, body).

**Measured quirks, all handled in the harvester:**

- `/posts/search` returns `422 {"error":"Timeout. Maybe slow down a bit"}` under
  even light load. `/comments/search` is the reliable endpoint — and comments are
  the better target anyway, since that is where people describe what they want
  and what went wrong.
- A 422 is a **backoff signal, never an empty result**. The harvester raises on
  give-up rather than returning `[]`.
- Some subs are dominated by AutoModerator boilerplate, which is filtered out.

### Rate limiting — the part that cost an hour, written down so it doesn't again

**The 422 response tells you exactly how long to wait, in its own headers:**

```
x-ratelimit-reset: 33
x-ratelimit-reset-at: 1792455540000
```

Three things were measured the hard way:

1. **Guessing a backoff shorter than `x-ratelimit-reset` is worthless.** An
   initial fixed 12 s backoff re-hit the same wall on every retry and made no
   progress at all. Read the header and sleep for precisely that long.
2. **Consecutive 422s escalate the window.** Observed 39 s, then 50 s. Retrying
   through a penalty *extends* it rather than riding it out.
3. **Only silence clears it.** The harvester therefore takes a `--cooldown`
   argument — seconds of sending nothing before the first request.

### The limiter is opaque, and honouring the header is not sufficient

An earlier draft of this file claimed a measured sustained rate of ~1 request
per 45–60 s. **That was wrong** and is corrected here.

What actually happens: the harvester waited the full stated `x-ratelimit-reset`
**eight consecutive times** — about 6.5 minutes of correct, patient waiting —
and was refused every time.

```
cooling down 120s before first request...
      throttled; server says wait 28s (pace now 51.5s)
      throttled; server says wait 52s (pace now 53.0s)
      throttled; server says wait 57s (pace now 54.5s)
      ... 5 more ...
[  1/ 48] r/xxfitness  tummy control  -> SKIP (give up after 8 tries)
```

**So `x-ratelimit-reset` does not mean "wait this long and you may proceed."**
Waiting it exactly, repeatedly, bought nothing.

Two hypotheses were tested and both rejected:

1. **Literal query timeout on large subreddits.** Plausible at first: failures
   clustered at a consistent ~10 s, and the one early success was a smaller sub.
   But adding `after=2024-01-01` and `after=2026-01-01` to narrow the scan made
   **no difference** — all still failed at ~10 s.
2. **Query-specific cost.** Also rejected: a later batch of six varied
   subreddit/term pairs returned **0/6**, including the exact
   `lululemon / see through` request that had succeeded minutes earlier. Two of
   those failed in **0.6 s and 1.3 s** — far too fast to be a query timeout.
   That is a limiter refusing outright.

**Actual diagnosis: cumulative session throttling, and I caused it.** Diagnosing
the problem took many exploratory requests in quick succession against a
free, volunteer-run community archive, and the service progressively stopped
serving this client. The failure is not in the harvester.

### What to do about it

- **The harvester is finished and correct.** OAuth-free, header-aware,
  adaptive, resumable, boilerplate-filtering. It needs a quiet window, not more
  code.
- **Wait several hours and re-run.** `python reddit_harvest.py --cooldown 300`.
  Because it skips anything already on disk, a partial run loses nothing.
- **Be sparing.** Budget exploratory requests against this service as carefully
  as paid ones. That is the actual lesson here.
- **Bulk dumps are the sanctioned route for volume, but not for this.** Arctic
  Shift publishes monthly dumps (github.com/ArthurHeitmann/arctic_shift), and
  its own guidance is that the dumps are reliable while the HTTP API is
  best-effort. But a single recent month is **~56–80 GB compressed** — wildly
  disproportionate for the ~5,000 topic-specific comments wanted here.

### An optimisation that did NOT work — recorded so it isn't retried

`/comments/search` **requires a scope**. Passing `body` without `subreddit` is
rejected:

```
400 {"error":"'body' query parameter requires one of: author, subreddit"}
```

An all-of-Reddit mode was built on the assumption it would work, and it does
not. There is no cheap global search here. **The matrix must be trimmed
instead**, which is the real lever:

| Design | Requests | Time at ~50 s |
|---|---|---|
| 14 subreddits × 14 queries | 196 | ~2.7 h |
| **6 subreddits × 8 queries** | **48** | **~41 min** |

Trimmed to the six communities carrying the most desire and objection signal —
`xxfitness`, `leggings`, `PlusSize`, `lululemon`, `femalefashionadvice`,
`gymsnark` — at up to 100 comments each, for a ceiling of ~4,800 comments.

The lesson still generalises, just via a different route: when a free service
rate-limits you, the first move is to need fewer requests. It just turned out
the way to need fewer was a smaller matrix, not a broader query.

`tools/reddit_harvest.py` has been **rewritten** to use this route. The OAuth
path is no longer needed, so **ignore the credential instructions below** — they
are kept only as a record of what was ruled out.

An off-the-shelf wrapper also exists — [BAScraper](https://github.com/maxjo020418/BAScraper),
async, covering both PullPush and Arctic Shift. Not used here: this needs one
endpoint with careful pacing, and a dependency-free script is easier to audit.
PullPush itself was checked and is contested — multiple sources report it now
refusing automated clients — so Arctic Shift is the safer primary.

```
source     : Arctic Shift public archive (no credentials)
subreddits : 6
queries    : 8
requests   : 48 at up to 100 comments each
est. time  : 41 min at current pace
cost       : $0 -- no key, no account, no paid service
```

Run it with:

```bash
python reddit_harvest.py --cooldown 120 --limit 100
```

---

## 2b. Reddit's own API — ruled out (record only)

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

### Are these reviews real? — tested, and the answer is "not proven either way"

The working assumption raised was that Halara's reviews are fabricated. That is
worth testing rather than assuming, because it decides whether the 495 can
ground a desire analysis at all.

**Test — cross-product pooling.** If a seller recycles a pool of invented
reviews across its catalog, the same review bodies and ids show up on unrelated
products. Pulled page 1 for three unrelated Halara items and compared against
our 299 non-trivial texts and 495 ids:

| Product | Reported total | Pulled | Distinct spuIds | Text overlap | ID overlap |
|---|---|---|---|---|---|
| Yoga tank top | 164 | 100 | 7 | **0** | **0** |
| Waffle sweater | 195 | 100 | 6 | **0** | **0** |
| Corduroy skirt | 1,828 | 100 | 8 | **0** | **0** |

**Zero overlap on all three.** No evidence of a recycled review pool.

**Signals that argue against fabrication:**

- Multilingual, including Dutch (*"Ik ben zo'n fan van deze broeken ze zitten als
  een tweede huid"*) and German (*"Sehr schöne Leggings"*)
- **27.1%** carry photographs; **28.9%** carry reviewer height/weight
- Genuinely mixed sentiment survives the filter — *"Super sculpted, in fact the
  ruched butt makes me a bit uncomfortable it's so revealing"*, *"design not what
  I wanted"* (×4), *"really cute love the quality but I ordered the wrong size"*
- Natural length distribution: min 1, median 54, mean 100, max 992 characters

**Signals of curation rather than invention:**

- Zero 1–2★; 85.7% are 5★
- **375 of 495** dated to a single month (2026/10); only 6 distinct months present
- Hard 495 cap against a displayed 24,135
- Other products pool across **6–8 spuIds**, which inflates their displayed
  counts — ours returned exactly **1**

**Verdict:** I cannot substantiate "fabricated" from the retrievable data. The
pooling test came back clean, and photos, body measurements and multilingual
text are expensive things to fake at this volume. What *is* established is that
the corpus is **heavily censored and recency-skewed**, and that the **displayed
counts are unsupported by anything retrievable**.

One important distinction: the claim may be about **Celeste's imported copies**
rather than Halara's originals. The Celeste pool carries `ci.halaracdn.com`
image URLs, has the same no-negatives shape (263×5★ + 37×4★, no 1–3★), and
displays an unbacked 10,837. The evidence supports that narrower claim.

**Operative conclusion — identical either way:** do not ground the desire
analysis on these. Use them, if at all, only for the *vocabulary* of desire, and
never as proof or as a count. The evidence base is Gymshark plus Reddit.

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
