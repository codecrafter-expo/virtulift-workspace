# Celeste Weekly P&L — dashboard

Mobile-first React dashboard over `../data/pnl.json`. Self-contained: the dataset is
imported as a module, so Rollup inlines it into the bundle at build time. The built
app needs no server, no API and no network (it fetches nothing but the Google Fonts
stylesheet, and degrades to its fallback stacks without it).

## Run

```bash
npm install
npm run build      # -> dist/  (static, open dist/index.html or host the folder)
npm run dev        # dev server
npm run preview    # serve the production build on :4173
```

## Data contract

`data/pnl.json` is the only source of numbers. This app **recomputes no business
logic** — it filters, aggregates already-computed per-row fields, derives verdicts
from the editable thresholds, and does arithmetic on figures the engine already
emitted. `build/pnl_engine.py` owns the maths; `SPEC.md` owns the rules.

A `null` in the dataset is a **TBD, never a zero**. Every formatter in
`src/lib/format.js` renders a TBD marker for null rather than substituting 0, and
every total that spans rows with unknowns prints the count it excluded.

### The one rule that matters

`src/lib/verdict.js` will not produce a colour verdict from a null net profit. An
order with a null `net_profit`, a null `net_margin_pct`, or any remaining entry in
`blockers` renders a neutral grey **Pending inputs** pill listing its blockers —
at any threshold setting, including absurd ones. There is no code path from null
to green.

## State of the data (2026-08-30)

The supplier ladder **has landed**. `config/cogs.json` carries the resolved 1 / 2 /
5-unit landed costs ($18.36 / $15.87 / $14.02 per unit), and COGS is now resolved on
40 of 45 orders — 59 legging units, $995.02.

**Net profit is still `null` on all 45 orders.** `outbound_shipping_cost_paid` is
unresolved, and the engine emits `net_profit` only when every input in the waterfall
resolves, so `summary.net_profit_computable` is `false` and every pill on the page is
still *Pending inputs*. That is correct, not a stale build.

### Week result vs net profit

The engine emits no week-level net profit, so the hero does **not** claim one. It
shows a **week result** — `total net revenue − landed COGS − processing-fee floor −
marketing` — computed in `src/lib/week.js` as pure arithmetic on the engine's own
figures, and labelled as an **upper bound**. Two marketing treatments are offered,
both from SPEC 2.3, and the choice is a persisted toggle rather than a silent
decision:

| Marketing charged | Week result |
|---|---|
| Attributed per-result only ($606.40) | **−$326.06** |
| Full Meta spend ($701.16) | **−$420.82** |

Both match `summary.week_profit_ceiling` and
`summary.week_profit_ceiling_full_spend` in `data/pnl.json` exactly.

**Repair R-10.** An earlier build charged only the $42.98 of *fully settled* fees and
left the $8.27 Shopify had already reported on the 5 unsettled orders in the excluded
list. That understated the loss by $8.27 and made the hero disagree with the sum of
the per-order ceilings, which always charged the floor. Both sides now charge the
$51.25 floor, and under the attributed view the two figures are **identical** — the
Selection card asserts that identity rather than assuming it.

Neither figure carries outbound shipping (TBD on all 45 orders), landed COGS on the
8 unsourced non-legging units, or the fee on the captured tender legs Shopify has not
priced at all. Every one of those is a **cost**, so the real loss is larger. The
*Not charged above* card names each one, and the footer says it in plain words.

### Profit ceilings

`src/lib/week.js` also derives a **profit ceiling** per order, per channel and per
campaign: the same waterfall with every unresolved input held at `$0`, its most
favourable possible value. Because every unknown here is a cost, the ceiling is a
strict upper bound.

- ceiling ≤ $0 **proves** the row cannot be profitable, whatever the missing inputs
  turn out to be. **35 of 45 orders are in that state.**
- ceiling > $0 proves **nothing**. It is not a forecast and is never shown as one.

Ceilings are deliberately **not** wired into `verdict.js`. A ceiling can disprove
profitability and can never establish it, so it gets its own labelled block and its
own filter chip group — it never colours a verdict pill.

### When outbound shipping lands

Fill `outbound_shipping_cost_paid` **and** `outbound_shipping_cost_basis` in
`config/cogs.json`, plus `non_legging_cogs` for the 8 unsourced units, then re-run
`build/pnl_engine.py` and rebuild. The pills, the hero, the ring and the charts all
light up on their own — nothing is hardcoded to the blocked state, and the blockers
banner is derived from the data row by row.

### Dry-running a what-if dataset

```bash
PNL_DATA=/abs/path/to/what-if.json npm run build
```

`PNL_DATA` is a build-time seam for testing a what-if dataset without touching
`data/pnl.json`. Unset — the normal case — it resolves to `../data/pnl.json`.

## Negative numbers

The week is a loss, so signs are load-bearing. `money()` emits a real U+2212 minus,
never parentheses and never a stripped sign; `signClass()` puts every negative in the
loss colour in card rows, stat tiles, tooltips and the hero alike. The margin ring
sweeps **counter-clockwise** for a negative margin so a −24% can never look like a
+24%. Both bar charts force `0` into the axis domain, put a tick exactly on zero
(`zeroAxis()` in `Charts.jsx`) and draw a heavy zero rule, so a bar crossing zero
reads as crossing zero.

## Persistence

Filter state, thresholds, the marketing-view toggle and section open/closed state
persist through **`window.storage`**. `localStorage` is never used — verified by
instrumenting `localStorage`/`sessionStorage` and driving every control: zero calls.

`src/lib/storage.js` makes no assumption about the host's shape
(`getItem`/`setItem`, `get`/`set`, plain object, sync or Promise-returning) and wraps
every read and write in try/catch. If the host is absent or throws, it falls back to
an in-memory Map and the app renders normally. `storageKind()` **probes** the host
with a real guarded write and read rather than sniffing for a method name, so a host
that exposes `getItem` and then throws is reported honestly as in-memory — the filter
card then says the state will *not* survive a reload.

## Accessibility & layout guarantees

- No horizontal scroll at 320 / 375 / 768 px (verified: `document.scrollWidth ===
  clientWidth`, and no element's box extends past the viewport).
- Base font 16px; every interactive control ≥ 44px tall.
- `prefers-reduced-motion: reduce` is respected twice: a CSS block neutralises all
  transitions and animations, and `usePrefersReducedMotion()` gates
  `isAnimationActive` on every recharts component.
- Truncated chart axis labels are unavoidable on a 320px phone, so each bar chart
  prints a full text key beneath it with the complete name, the exact figure and the
  arithmetic behind it. That key is also the chart's text alternative.
