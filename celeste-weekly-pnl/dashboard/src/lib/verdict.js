/**
 * Verdict derivation.
 *
 * ===================== THE CRITICAL TRUTHFULNESS RULE =====================
 * A verdict is only ever derived from a NON-NULL net profit figure.
 * If net profit is null, the card renders a neutral grey "Pending inputs"
 * pill that names the blockers. It must NEVER render green. There is no code
 * path from a null net profit to Profitable / Thin / Unprofitable.
 * ==========================================================================
 *
 * 2026-08-30 — the supplier ladder LANDED and COGS is now resolved on 40 of 45
 * orders. Net profit is still null on ALL 45, because outbound shipping paid is
 * unresolved on every one of them and `pnl_engine.py` emits `net_profit` only
 * when every input in the waterfall resolves. So every pill on this page is
 * still "Pending inputs", and that is correct, not a stale build.
 *
 * What DID become knowable is the SIGN of many of those orders. That lives in
 * lib/week.js as a PROFIT CEILING - an upper bound built by holding every
 * unknown at $0. It is rendered as its own clearly-labelled line and its own
 * badge, and it is deliberately NOT wired into this file: a ceiling can prove
 * an order cannot be profitable, and can never prove that one is. Nothing here
 * may promote a blocked row to a colour verdict.
 *
 * Thresholds arrive as React state (see App.jsx), never as module constants,
 * so every pill on the page re-derives the moment the user edits them.
 */

export const DEFAULT_THRESHOLDS = { profitableAbove: 25, thinAbove: 5 }

export const VERDICTS = {
  profitable: { key: 'profitable', label: 'Profitable', color: '#15935E', bg: '#E5F4EE', fg: '#0F6B45' },
  thin: { key: 'thin', label: 'Thin', color: '#C77D11', bg: '#FBF0DE', fg: '#8E580A' },
  unprofitable: { key: 'unprofitable', label: 'Unprofitable', color: '#C0392B', bg: '#FBE9E7', fg: '#8E2A20' },
  pending: { key: 'pending', label: 'Pending inputs', color: '#6E6480', bg: '#EFECF4', fg: '#4A4159' },
  // REPAIR D10. A SKU has no net profit in this dataset: marketing (52.9% of net
  // revenue for the week) and outbound shipping live at order level. A positive
  // product contribution therefore CANNOT establish that a SKU is profitable, so it
  // must not borrow the green pill. A negative contribution still can establish
  // unprofitable - marketing only makes it worse - so that verdict is left alone.
  contribution: { key: 'contribution', label: 'Contribution positive', color: '#2C6E9B', bg: '#E6F0F7', fg: '#1D4C6B' },
}

// Order-level verdicts only. 'contribution' is a SKU-only verdict (see
// deriveSkuVerdict) and must not appear as an order filter chip or pie slice.
export const VERDICT_ORDER = ['profitable', 'thin', 'unprofitable', 'pending']

/**
 * @param {number|null|undefined} netProfit  absolute net profit; null => pending, always
 * @param {number|null|undefined} marginPct  net margin %, as produced by the engine
 * @param {string[]} blockers                what is unresolved for this row
 * @param {{profitableAbove:number, thinAbove:number}} thresholds  live React state
 */
export function deriveVerdict(netProfit, marginPct, blockers, thresholds) {
  const hasBlockers = Array.isArray(blockers) && blockers.length > 0

  // Rule 1 - null net profit can never produce a colour verdict.
  if (netProfit === null || netProfit === undefined || Number.isNaN(netProfit)) {
    return { ...VERDICTS.pending, blockers: hasBlockers ? blockers : ['net profit not computed'] }
  }
  // Rule 2 - a net profit that exists but has no margin is still not judgeable.
  if (marginPct === null || marginPct === undefined || Number.isNaN(marginPct)) {
    return { ...VERDICTS.pending, blockers: hasBlockers ? blockers : ['net margin not computed'] }
  }
  // Rule 3 - a figure that is still missing an input is not a finished figure.
  if (hasBlockers) {
    return { ...VERDICTS.pending, blockers }
  }

  const hi = Number(thresholds?.profitableAbove ?? DEFAULT_THRESHOLDS.profitableAbove)
  const lo = Number(thresholds?.thinAbove ?? DEFAULT_THRESHOLDS.thinAbove)

  if (marginPct > hi) return { ...VERDICTS.profitable, blockers: [] }
  if (marginPct >= lo) return { ...VERDICTS.thin, blockers: [] }
  return { ...VERDICTS.unprofitable, blockers: [] }
}

/**
 * SKU-level verdict. The engine emits no per-SKU net profit today, so this walks
 * a measure ladder and reports WHICH basis the pill was derived from. The basis
 * is printed next to the pill so a green pill can never be read as a claim about
 * a number the data does not contain.
 */
export function deriveSkuVerdict(sku, thresholds) {
  const rev = sku.net_product_revenue
  if (sku.net_profit !== null && sku.net_profit !== undefined && rev) {
    const margin = (sku.net_profit / rev) * 100
    return { ...deriveVerdict(sku.net_profit, margin, [], thresholds), basis: 'net profit' }
  }
  if (sku.cogs !== null && sku.cogs !== undefined && rev) {
    const contribution = rev - sku.cogs
    const margin = (contribution / rev) * 100
    const v = deriveVerdict(contribution, margin, [], thresholds)
    // Contribution excludes marketing and outbound shipping, so it can only ever
    // DISPROVE profitability, never prove it. Green is not available on this basis.
    const safe = v.key === 'profitable' || v.key === 'thin' ? VERDICTS.contribution : v
    return {
      ...safe,
      blockers: v.key === 'unprofitable' ? [] : ['marketing cost (order level)', 'outbound shipping'],
      basis: 'product contribution margin (excl. marketing & outbound shipping)',
      contribution,
      margin,
    }
  }
  return {
    ...VERDICTS.pending,
    blockers: ['COGS', 'outbound shipping'],
    basis: null,
  }
}
