# Payments & Access Gating — how it works and how to make it real

Status: demo flow live · 2026-08-01

## What's built right now (demo)

The funnel is complete and clickable:

```
index (Start for $1)  →  signin.html  →  checkout.html  →  [entitlement set]  →  dashboard / analyzer
```

- **signin.html** — email-only. Entering a valid email creates the session
  (auto-login) and derives the first name from the address
  (`mory.keita@… → "Mory"`), then sends you to checkout.
- **checkout.html** — pick a plan, see the $1-today / renewal terms (written to
  California AB 2863 / ROSCA spec: price + renewal date next to the button),
  then start the trial.
- **The gate** — every tool page (`analyzer, trade, finds, watch, tracker,
  dashboard`) runs a guard in `<head>` that redirects anyone without an active
  subscription to signin/checkout. **You cannot reach the analyzer without
  "paying."**
- **dashboard.html** — greets the user by first name and has a Sign out button.

All state lives in `localStorage` under `flipiz_user`:
```json
{ "email": "...", "firstName": "...", "plan": "pro", "active": true, "trialEnds": 1699999999999 }
```

## ⚠ The one thing to understand

**This demo gate is UX, not security.** Anyone can open dev-tools and set
`flipiz_user.active = true`. That is fine for a prototype and for user-testing
the flow — but it is **not** real access control.

Real enforcement has to live on a server, in two places:
1. **Checkout** happens on the processor's hosted page (never a card form on
   your site — you must never touch raw card numbers).
2. **The analyzer itself** — when `analyze()` becomes a real `POST /api/scan`,
   the server checks the caller's subscription **before** doing the work and
   returns 402 if it's not active. That server check is the actual gate; the
   client redirect is just a nicer experience.

## Making payments real — recommended path (Merchant of Record)

Per the game plan, use a **Merchant of Record** (Lemon Squeezy or Paddle), not
raw Stripe. They handle sales tax, EU VAT, chargebacks, and — crucially — the
"reduced-price trial" and dunning that Stripe flags as high-risk for this
category.

### Option A — Lemon Squeezy / Paddle (fastest, recommended)

1. Create a product with a **$1 / 7-day trial → $19 / $39 / $79-per-month**
   variant for each plan.
2. Copy the **hosted checkout URL** for each plan.
3. In the browser, set the config before `app.js` loads (e.g. in each page head,
   or a small `config.js`):
   ```html
   <script>window.FLIPIZ_CONFIG = { checkoutUrl: "https://YOURSTORE.lemonsqueezy.com/checkout/..." };</script>
   ```
   With `checkoutUrl` set, `startCheckout()` stops simulating and redirects to
   the real hosted checkout, passing `?plan=`.
4. Add a **webhook** (their `subscription_created` / `order_created`) to a tiny
   serverless function. On success it marks the user active in your database.
5. Add a **success return page** that reads the session and sets the local
   entitlement (so the SPA unlocks immediately), while the DB is the source of
   truth.

### Option B — Stripe Checkout (if you insist on Stripe)

1. Use the **Trial Offer / paid-trial** API ("$1 for the first week") — not the
   legacy `trial_period_days`. Statement descriptor ≤ 10 chars.
2. Backend endpoint creates a **Checkout Session**; the button redirects to it.
3. `checkout.session.completed` webhook → mark user active.
4. Turn on Radar; lower the block threshold; require email verification; hard-cap
   trial scans server-side (a $1 price point is the textbook card-testing
   profile).
5. Stand up an MoR (Paddle/Lemon Squeezy) as a **day-one backup** — Stripe's
   prohibited-business list names both "$1 reduced-price trials" and
   "get-rich-quick" marketing, and they review landing pages.

## Server gate for the analyzer (the real lock)

When the backend lands, the flow is:

```
client → POST /api/scan  (auth cookie/JWT)
server:
  user = authFromRequest()
  if (!user || !subscriptionActive(user)) return 402 "Subscribe to scan"
  if (user.scansThisPeriod >= plan.cap) return 402 "Out of scans"
  ...run the real vision + comp pipeline, decrement quota, log cost...
```

The front-end swaps `analyze()` for a `fetch('/api/scan')` and keeps the same
return shape — the UI doesn't change. The head-guard redirect stays as a
courtesy; the 402 is the enforcement.

## Compliance already wired in

- Price + renewal amount/date shown **next to** the pay button (AB 2863).
- "Cancel in one click / we'll email before the trial ends" copy present.
- Sign-out clears the session.

Still to add for a real launch: the day-3/day-5 trial-reminder emails, a genuine
one-click cancel endpoint, and a billing-descriptor that matches the brand name.
See GAME-PLAN.md §4 and the saas-launch-playbook skill.
