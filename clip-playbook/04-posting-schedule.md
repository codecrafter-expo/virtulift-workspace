# Posting Schedule — 4 accounts

## Account map

| Account | Platform | Carries | Role |
|---|---|---|---|
| **Neon clips** | TikTok | N3on only | N3on flagship |
| **Shortlife** | TikTok | Lacy + N3on | Lacy flagship + N3on overflow |
| **mtrendyclips** | Instagram | Both, best-of | Low volume, high transformation |
| **OffdaKlock** | YouTube | Both, best-of | Lowest volume, highest transformation |

---

## First: the cadence correction

@atomlightningyt posts at roughly **72/day** (16 posts in 5.3 hours, median gap 11 min). **Do
not copy that number.** I had an agent try to justify it and it came back refuted with high
confidence:

- TikTok's **Content Sharing Guidelines** document a per-creator cap of *"typically around 15
  posts per day/creator account"* via the Direct Post API, **shared across all API clients**
- Overage returns the error literally named **`spam_risk_too_many_posts`**
- There's a hard throttle of **6 requests per minute** per access token
- TikTok says it **rejects API apps that copy content from other platforms**

So 16+/day is at or past a documented ceiling for any scheduled or automated pipeline. And the
one-day observation on @atomlightningyt can't prove "no suppression" — four of those sixteen
clips drew 10.2K–17.6K, roughly 2–4% of a 464K follower base, which is equally consistent with
throttling as with weak appeal.

That account also has 464K followers and 7,966 uploads of accumulated standing. **You don't.**

---

## The ramp

### Phase 1 — weeks 1–2 · prove the pipeline
| Account | Per day |
|---|---|
| Neon clips | 3 |
| Shortlife | 3 |
| mtrendyclips | 1 |
| OffdaKlock | 1 |

Goal isn't reach — it's proving you can produce, transform, and post without a violation. If
you can't hold 8/day of genuinely transformed clips, the ceiling is irrelevant.

### Phase 2 — weeks 3–6 · scale the TikToks
| Account | Per day |
|---|---|
| Neon clips | 5–8 |
| Shortlife | 5–8 |
| mtrendyclips | 1–2 |
| OffdaKlock | 1–2 |

### Phase 3 — ceiling, only if clean
| Account | Per day | Why this cap |
|---|---|---|
| Neon clips | **10–12** | Stays under the documented ~15 |
| Shortlife | **10–12** | Same |
| mtrendyclips | **2** | See the Instagram constraint below |
| OffdaKlock | **2–3** | 3 strikes = channel termination |

**Never exceed 12/day on a TikTok account.** The gap between 12 and the documented ~15 is your
safety margin, not headroom to use.

---

## 🚨 The Instagram constraint — the one people miss

Instagram removes an account from recommendations if it **10 or more times in 30 days** posts
content it *"didn't create or enhance in a material way."*

That is **10 per month, not per day**, and it's account-level. The exemption is the phrase
*"enhance in a material way"* — so mtrendyclips survives only on genuine transformation, never
on volume.

Two rules:
1. **Cap mtrendyclips at 2/day**, and only clips that are heavily re-cut with your own captions
   and hook overlay.
2. **Never exceed 5 hashtags.** Meta treats *"long, distracting captions, often with an
   inordinate amount of hashtags"* as spam — penalty is follower-only reach and no monetization.

Instagram is the account most likely to be quietly throttled without you noticing.

---

## The de-dup rule — Shortlife × Neon clips

Both carry N3on on the same platform. TikTok's originality system specifically looks for
duplicate uploads across accounts, so this needs an explicit rule.

> ### Never post the same source moment on both accounts.

Not "different export." Not "different caption." **Different moment.**

**How to split a stream's harvest:**

```
Score every N3on moment with the rubric (03)
        ↓
Rank them
        ↓
  Odd ranks (1,3,5,7...)  →  NEON CLIPS    (the flagship gets #1)
  Even ranks (2,4,6,8...) →  SHORTLIFE
```

This gives Neon clips the top clip every time while keeping both accounts fed from one session,
with zero overlap.

**Shortlife's real priority is Lacy.** N3on is overflow. If a session yields fewer than 6 N3on
moments worth posting, Neon clips takes all of them and Shortlife runs Lacy only.

**Also never share across accounts:** the same caption, the same text-overlay image, the same
custom sound upload, the same thumbnail.

---

## Timing — the actual insight

The measured account does **not** post at "optimal times." It posts **during and immediately
after the stream**, in bursts, 11 minutes apart. That's the model: clip live, post hot.

This matters because TikTok names *"content posted recently in your region"* as a
recommendation factor — but never names posting time as one. Recency of the *event* beats
time-of-day optimisation.

**Both streamers are unpredictable:**
- **N3on** — ~30 VODs in 4 weeks, effectively daily, sometimes twice. **No fixed slot** — observed
  starts range 09:40 to 20:38. Often 4+ hours.
- **Lacy** — 24 streams / 253 hours in 30 days, Just Chatting-dominant.

So don't build a clock-based calendar. Build a **stream-triggered** one:

| Window | Action |
|---|---|
| Stream goes live | Start watching, log timestamps of gate-passing moments |
| During stream | Clip + post the 2–3 strongest as they happen |
| 0–2h after | Post the rest of the day's allocation, ~15+ min apart |
| Next morning | Best 1–2 of yesterday → mtrendyclips + OffdaKlock, most transformed |

**Minimum 15 minutes between posts on the same account.** The measured account's median was 11
minutes, but it has standing you don't; 15 is the cheap margin.

**Dry day?** Post nothing, or one from the backlog. Never lower the rubric gate to hit a number
— a 3-scoring clip is worse than no clip.

---

## Where the material comes from

| Streamer | Source | Notes |
|---|---|---|
| **Lacy** | **Twitch native Clip tool** | Licensed path. 60s max, auto 9:16 portrait. Never rip VODs. |
| **N3on** | **Kick VODs** | ~30 in 4 weeks, **200K–610K views each**, 2–9h. Join the clipper Discord first. |

⚠️ **Not `kick.com/n3on/clips`** — top clip of the last week is 1.1K views, titles are junk
(`w`, `yo`, `fsdsdf`), and the popular shelf is stuck in 2023. It's raw material, not a
shortlist.

---

## Weekly volume at Phase 3

```
Neon clips    12/day  ×7  =  84
Shortlife     12/day  ×7  =  84
mtrendyclips   2/day  ×7  =  14
OffdaKlock     2/day  ×7  =  14
                          ————
                            196 posts/week
```

But cross-posting means **unique clips needed ≈ 168/week ≈ 24/day.**

**That is a full-time job.** Realistic yield is 6–8 postable clips per stream session. Two
streamers, roughly daily, gets you 12–16/day — which lands you comfortably in Phase 2, not
Phase 3. **Phase 3 is a two-person operation.** Plan for Phase 2 and treat Phase 3 as
aspirational.

---

## What to expect

From the measured data — the top 3 of 16 clips carried **89.3%** of all views:

- **~85–90% of your posts will do nothing.** That is the model working, not failing.
- **1 in 15–20 clips** carries a week.
- Judge yourself on **clips that cleared 100K per month**, not on average views. Average views
  is a meaningless statistic in a lottery.

TikTok states outright: *"Neither follower count nor whether the account has had previous
high-performing videos are direct factors in the recommendation system."* **A 4M video buys the
next one nothing.** Every clip is judged cold. This is why volume is required and why
consistency of *selection* beats consistency of *posting*.

---

## Health checks

**Weekly:**
- [ ] TikTok **Account Check** on both accounts — per-video originality status
- [ ] Any post capped near 2–4% of follower count? Possible throttle
- [ ] mtrendyclips: still under 10 low-transformation posts in the trailing 30 days?
- [ ] Zero strikes on OffdaKlock

**Kill-switch — stop and fix before posting again:**
- Any copyright strike on YouTube *(3 in 90 days = channel gone)*
- 2+ videos flagged unoriginal in TikTok Account Check *(5 in 30 days = disqualified)*
- Instagram reach collapses to roughly follower count *(you're out of recommendations)*

---

## Asymmetric risk — post accordingly

| Platform | Worst case | So |
|---|---|---|
| TikTok | Reach penalty, monetization loss | Highest volume, most experimentation |
| Instagram | Out of recommendations | Low volume, high transformation |
| **YouTube** | **Channel terminated** (3 strikes/90d) | **Lowest volume, highest transformation** |

Your most-transformed work goes on OffdaKlock — ideally with **spoken commentary**, which is
what moves a clip from YouTube's "not allowed" column to its explicitly allowed
*"edited footage from other creators where you add a storyline and commentary."*

That single change is the difference between a Shorts channel that survives and one that doesn't.
