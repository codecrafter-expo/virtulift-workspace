# Flipiz — working front-end

Open `index.html` in a browser. Everything works offline, no build step.

| Page | What it is |
|---|---|
| `index.html` | Landing page. Live result card at the bottom. |
| `dashboard.html` | Tool grid — mirrors the reference dashboard layout |
| `analyzer.html` | **Core tool.** Screenshot tab + type-the-item tab → result card |
| `trade.html` | Trade Check — you give / you get, with cash on top |
| `pricing.html` | $19 / $39 / $79 metered tiers, $1 trial, FAQ |
| `assets/style.css` | Design system |
| `assets/app.js` | Mock analysis engine |

## Try these

In the analyzer, type any of: `carhartt`, `patagonia`, `single stitch tee`,
`nike air max`. Those are seeded with realistic comps. Anything else falls
through to a deterministic generic result, so demos are repeatable.

In Trade Check, try giving `nike air max` for `carhartt detroit jacket`.

## The one thing that matters when you wire the real backend

`analyze()` in `app.js` is a **mock**. Replace it with `fetch('/api/scan')` —
but **keep the returned object shape identical** and none of the rendering
code changes.

The real pipeline, per GAME-PLAN.md §2:

1. **Vision call** → identification fields ONLY, forced tool-use JSON
2. **Code** → comps, lot filter, IQR trim, condition bucketing, fees, score
3. **Text call** → narrates arithmetic it did not compute

**The model must never produce a price.** Every number in the card comes from
step 2. That is what makes the output auditable and what lets you show the
comps — which is both the UX differentiator and the liability shield.

## Deliberate design decisions

- **"Not enough data" is a first-class state.** Below 5 comps the card refuses
  to show a score. See `analyze()` → `thin`. This is the anti-scam design.
- **Evidence line under every result** ("63 sold comparables · tight spread").
  Free tools state numbers with nothing behind them; this is the differentiator.
- **Verdict language is descriptive, not instructive** — "Good buy at this
  price" rather than a bare command. Keeps the marketing punch, sheds the
  reliance claim. Same reason the word "appraisal" appears nowhere.
- **Score AND confidence are separate.** Score = is this a good deal.
  Confidence = how sure are we. Conflating them is how tools lose trust.
- Light theme only, matching the reference. Dark mode is a later decision.

## Not built yet

Daily Finds, Comp Watch and Flip Tracker are cards on the dashboard that link
nowhere. That's intentional — build them after the analyzer converts.
