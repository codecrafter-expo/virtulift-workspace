# Scan Output Spec — Resale / Flip Appraiser

Status: draft v1 · 2026-07-30
Owner: Mory
Shared template with: calorie tracker (same shell, different scanner + lookup)

This is the contract between the vision model, the data layer, and the UI card.
Build to this. If a field can't be filled honestly, it degrades — it never guesses.

---

## 1. What the user asked for

Screenshot a deal → get back:

1. Average market price
2. Resale value (what it actually sells for, used)
3. Over or under **retail**
4. Is it a good investment
5. A **% score** — should you buy this
6. How to flip it — where, at what price, for how much

Six verdicts. Note that #3 needs a retail/MSRP dataset, which is **separate from
sold comps**. That is two data sources, not one. See §5.

---

## 2. The result object

```jsonc
{
  "item": {
    "name": "Nike Air Max 90 Infrared",
    "brand": "Nike",
    "model": "CT1685-100",
    "category": "sneakers",
    "size": "US 10",
    "condition_est": "used_good",        // new | like_new | used_good | used_fair | parts
    "id_confidence": 0.86                // 0-1. Drives whether we show a score at all.
  },

  "retail": {
    "msrp": 140.00,
    "current_new": 129.99,
    "source": "manufacturer|retailer|null",
    "as_of": "2026-07-28"
  },

  "market": {
    "avg_sold": 96.40,
    "median_sold": 92.00,
    "p25": 78.00,
    "p90": 121.00,
    "sample_size": 47,                   // < 8 => low confidence, see §4
    "window_days": 90,
    "sources": ["ebay_sold", "stockx"]
  },

  "deal": {
    "asking_price": 45.00,               // parsed from the screenshot
    "vs_retail_pct": -67.9,              // negative = under retail
    "vs_market_pct": -53.3,              // negative = under used market
    "position": "under_market"           // under_market | at_market | over_market
  },

  "flip": {
    "best_platform": "eBay",
    "suggested_list": 95.00,
    "fees": {
      "platform": 12.35,                 // eBay ~13% FVF
      "payment": 0.30,
      "shipping": 12.00,                 // est., or 0 if buyer-paid
      "total": 24.65
    },
    "net_proceeds": 70.35,
    "net_profit": 25.35,                 // net_proceeds - asking_price
    "roi_pct": 56.3,
    "est_days_to_sell": 21,
    "alt_platforms": [
      { "name": "StockX", "net_profit": 21.10, "est_days_to_sell": 7 }
    ]
  },

  "score": {
    "value": 74,                         // 0-100, see §3
    "band": "BUY",
    "drivers": [
      { "factor": "margin", "contribution": 31, "note": "56% ROI" },
      { "factor": "liquidity", "contribution": 18, "note": "sells in ~3 weeks" },
      { "factor": "confidence", "contribution": 15, "note": "47 comps, tight spread" },
      { "factor": "condition_risk", "contribution": -6, "note": "used, sole wear visible" }
    ]
  },

  "caveats": [
    "Size not confirmed from photo — verify before buying.",
    "Comps include 3 outliers above $150 that were excluded."
  ]
}
```

---

## 3. The score

The % is the product. It's what makes the reel work and what people screenshot
back. It must be legible, reproducible, and honest.

```
score = 100 * (
    0.40 * margin_score      +
    0.25 * liquidity_score   +
    0.20 * confidence_score  +
    0.10 * demand_trend      +
    0.05 * condition_score
)
```

| Component | Definition | Maps to 0–1 by |
|---|---|---|
| `margin_score` | net_profit / asking_price (ROI) | 0% → 0, 100%+ → 1, clipped |
| `liquidity_score` | est_days_to_sell | ≤7d → 1, 90d+ → 0 |
| `confidence_score` | comp sample size + inverse spread | see §4 |
| `demand_trend` | 90d median vs prior 90d median | −20% → 0, +20% → 1 |
| `condition_score` | condition_est vs comp condition mix | penalty only |

**Bands**

| Score | Band | UI |
|---|---|---|
| 80–100 | STRONG BUY | green, bold |
| 60–79 | BUY | green |
| 40–59 | RISKY | amber |
| 0–39 | PASS | red |
| — | NOT ENOUGH DATA | grey, no number shown |

**The rule that keeps this credible:** if `id_confidence < 0.6` or
`sample_size < 8`, the product does **not** print a score. It prints
NOT ENOUGH DATA and shows whatever comps it found. A confidently wrong number on
someone's $400 buy is how a tool like this earns a r/ScamChecker thread — which
is exactly what happened to the reference product we're modelling.

---

## 4. Confidence

```
confidence_score = 0.6 * size_factor + 0.4 * tightness_factor

size_factor      = min(sample_size / 30, 1)
tightness_factor = 1 - min((p90 - p25) / median, 1)
```

Surface it. A visible "47 comps · tight spread" line does more for trust than any
badge, and it's the honest differentiator against the free AI appraisers that
state a number with no backing.

---

## 5. Data sources required

Two distinct problems. Do not conflate them.

| Need | Feeds | Candidate sources | Status |
|---|---|---|---|
| **Sold comps** | avg, median, spread, days-to-sell, trend | eBay Marketplace Insights API, PriceCharting, category-specific DBs | researching |
| **Retail / MSRP** | over-under-retail, "good investment" | manufacturer sites, retailer feeds, product DBs (UPC → MSRP) | **newly added by this spec** |

The retail dataset is the new scope from this round. Without it, fields
`retail.*` and `deal.vs_retail_pct` are null and the "over/under retail" claim
cannot ship. Decide early: either source it, or cut that verdict from the
marketing.

---

## 6. UI card — order matters

Vertical stack, mobile first. This ordering is deliberate: the score is the
screenshot-back moment, so it goes first, and everything below it is
justification.

```
┌─────────────────────────────────┐
│  74        BUY                  │  ← big, colored, above the fold
│  Nike Air Max 90 · US 10        │
├─────────────────────────────────┤
│  Asking      $45                │
│  Used market $96  ▼ 53% under   │
│  Retail      $140 ▼ 68% under   │
├─────────────────────────────────┤
│  FLIP IT                        │
│  List on eBay at $95            │
│  − fees & shipping      $24.65  │
│  = net profit           $25.35  │
│  ROI 56%  ·  ~21 days to sell   │
├─────────────────────────────────┤
│  47 comps · tight spread        │
│  ⚠ Verify size before buying    │
└─────────────────────────────────┘
```

The three-line FLIP IT block is the answer to "how do I flip this" — platform,
price, net. Anything more becomes a spreadsheet and kills the demo.

---

## 7. Degradation ladder

The product must stay useful when data is thin, and must never bluff. In order
of graceful failure:

| Situation | What ships |
|---|---|
| Full data | Score + all six verdicts + flip plan |
| No retail/MSRP found | Everything except `vs_retail_pct`. Say so plainly. |
| Comps thin (`sample_size` 3–7) | Comps shown, spread shown, **no score** |
| Comps absent or ID weak | NOT ENOUGH DATA + what we did identify + ask for a better photo |
| Item unidentifiable | Say so. Offer manual search. Never invent a match. |

Never substitute a plausible-looking number for a missing one. The whole
credibility position rests on this ladder holding.

---

## 8. Open — resolved by the research run in flight

- [ ] Sold-comp source, cost, and legal standing
- [ ] Retail/MSRP source — or cut the over/under-retail verdict
- [ ] Cost per scan → gross margin at the candidate price point
- [ ] Which sub-vertical leads (general vs vintage clothing vs tools vs surplus)
- [ ] Price point, set against category churn benchmarks
