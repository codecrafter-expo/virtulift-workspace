/**
 * ============================================================================
 * WEEK, COHORT AND CEILING ROLL-UPS
 * ============================================================================
 *
 * NO BUSINESS LOGIC IS RECOMPUTED HERE.
 *
 * `build/pnl_engine.py` is the only thing allowed to decide what a number means.
 * Everything in this file is arithmetic on figures the engine already emitted
 * into `data/pnl.json` — sums, differences and groupings, nothing else. Same
 * discipline `BREAKEVEN.md` states for itself: "every figure is an arithmetic
 * rearrangement of numbers the engine already produced".
 *
 * The engine emits NO week-level net profit (`summary` has no such field, and
 * `summary.net_profit_computable` is false, because outbound shipping is
 * unresolved on all 45 orders). So the week figure here is deliberately NOT
 * called net profit. It is a WEEK RESULT with a named, exhaustive exclusion
 * list, and because every excluded item is a COST, it is an UPPER BOUND: the
 * real week is at or below it. Never above.
 */

import { isKnown } from './format.js'

const r2 = (v) => Math.round(v * 100) / 100

/* ==========================================================================
   Marketing views
   ========================================================================== */

/**
 * SPEC 2.3 leaves two defensible ways to charge Meta spend to the week, and
 * refuses to pick one silently. Both are offered; neither is hidden.
 */
export const MARKETING_VIEWS = {
  attributed: {
    key: 'attributed',
    label: 'Attributed only',
    short: 'attributed',
    blurb:
      'Charges the week only the spend that per-result attribution assigns to an order. The flattering view: it quietly forgets money that still left the bank.',
  },
  full: {
    key: 'full',
    label: 'Full Meta spend',
    short: 'full spend',
    blurb:
      'Charges every dollar that actually left the bank this week, including the 0-result campaign and the per-result residual. The cash-truthful view.',
  },
}

export const MARKETING_VIEW_ORDER = ['attributed', 'full']

/* ==========================================================================
   Per-order known COGS
   ========================================================================== */

/**
 * The engine sets an order's `cogs` to null the moment ANY line in it is
 * unpriced — correct, because a partial sum is not that order's COGS. But the
 * priced lines in those orders still carry a real, known `cogs_total`, and at
 * week level that money is known. This walks the line items to recover it.
 *
 * Returns Map<orderId, {known:number, tbdLines:number, tbdUnits:number}>.
 */
export function knownCogsByOrder(lineItems) {
  const m = new Map()
  for (const l of lineItems) {
    const cur = m.get(l.order) || { known: 0, tbdLines: 0, tbdUnits: 0 }
    if (isKnown(l.cogs_total)) cur.known += l.cogs_total
    else {
      cur.tbdLines += 1
      cur.tbdUnits += l.qty || 0
    }
    m.set(l.order, cur)
  }
  for (const v of m.values()) v.known = r2(v.known)
  return m
}

/* ==========================================================================
   Profit ceiling — the honest way to make a blocked row informative
   ========================================================================== */

/**
 * PROFIT CEILING = the highest net profit this order could still turn out to
 * have, once every unresolved input is held at $0 — its most favourable
 * possible value.
 *
 * Every unresolved input in this dataset is a COST:
 *   · outbound shipping paid          >= 0
 *   · the unsourced non-legging COGS  >= 0
 *   · the unsettled processing-fee leg >= 0
 *   · the unknown marketing cost       >= 0
 * so zeroing them can only push the figure UP. The result is therefore a strict
 * upper bound: real net profit is at or below it, never above.
 *
 * WHAT THIS DOES AND DOES NOT LICENSE
 *   · ceiling <= 0  PROVES the order cannot be profitable, whatever the missing
 *     inputs turn out to be. That is a real, defensible finding.
 *   · ceiling  > 0  PROVES NOTHING. It is not a forecast, not an estimate and
 *     not a verdict. It is the ONLY thing still on the table.
 *
 * It is never fed to deriveVerdict() and never colours a pill green. See
 * lib/verdict.js — a null net profit has exactly one destination there.
 */
export function orderCeiling(order, cogsInfo) {
  const heldAtZero = []

  let cogs
  if (isKnown(order.cogs)) cogs = order.cogs
  else {
    cogs = cogsInfo?.known ?? 0
    heldAtZero.push(
      `COGS on ${cogsInfo?.tbdUnits ?? '?'} unsourced unit${cogsInfo?.tbdUnits === 1 ? '' : 's'}`
    )
  }

  let fee
  if (isKnown(order.processing_fee)) fee = order.processing_fee
  else {
    fee = order.processing_fee_known_portion ?? 0
    heldAtZero.push('the unsettled processing-fee leg')
  }

  let mkt
  if (isKnown(order.marketing_cost)) mkt = order.marketing_cost
  else {
    mkt = 0
    heldAtZero.push('marketing cost')
  }

  let outbound
  if (isKnown(order.outbound_shipping_cost)) outbound = order.outbound_shipping_cost
  else {
    outbound = 0
    heldAtZero.push('outbound shipping')
  }

  const value = r2(order.total_net_revenue - cogs - fee - mkt - outbound)

  return {
    value,
    cogs: r2(cogs),
    fee: r2(fee),
    marketing: r2(mkt),
    outbound: r2(outbound),
    heldAtZero,
    /** True only when the sign is already decided and nothing can rescue it. */
    cannotBeProfitable: value <= 0,
    /** True when the ceiling is exact: nothing was held at zero. */
    exact: heldAtZero.length === 0,
  }
}

export const CERTAINTY = {
  cannot: {
    key: 'cannot',
    label: 'Cannot be profitable',
    color: '#C0392B',
    bg: '#FBE9E7',
    fg: '#8E2A20',
  },
  open: {
    key: 'open',
    label: 'Still open',
    color: '#6E6480',
    bg: '#EFECF4',
    fg: '#4A4159',
  },
}

export const CERTAINTY_ORDER = ['cannot', 'open']

export function certaintyKey(ceiling) {
  return ceiling.cannotBeProfitable ? 'cannot' : 'open'
}

/* ==========================================================================
   Week roll-up
   ========================================================================== */

/**
 * The week waterfall, for one marketing view.
 *
 * Charged:   total net revenue − landed COGS − settled processing fees − marketing
 * Excluded:  everything named in `excluded` below, each one a COST.
 *
 * Because every exclusion is a cost, `result` is an UPPER BOUND on the week.
 * The real loss is LARGER. That sentence is rendered next to the figure.
 */
export function buildWeek(pnl, viewKey) {
  const s = pnl.summary
  const view = MARKETING_VIEWS[viewKey] || MARKETING_VIEWS.attributed

  // Week COGS: every priced line in the window. 59 legging units are priced by
  // the resolved supplier ladder; "Shipping protection" carries an explicit
  // (documented, non-default) $0. Unsourced lines are excluded and named below.
  let cogs = 0
  const tbdUnitsByType = new Map()
  let tbdUnits = 0
  for (const l of pnl.line_items) {
    if (isKnown(l.cogs_total)) cogs += l.cogs_total
    else {
      tbdUnits += l.qty || 0
      tbdUnitsByType.set(l.product_type, (tbdUnitsByType.get(l.product_type) || 0) + (l.qty || 0))
    }
  }
  cogs = r2(cogs)

  const marketing = viewKey === 'full' ? s.total_meta_spend : s.marketing_cost_attributed_sum
  // REPAIR R-10. This charged `processing_fees_known` ($42.98) and left the
  // $8.27 Shopify has ALREADY REPORTED on the settled legs of the 5 unsettled
  // orders sitting in the excluded list. That dropped real, known money from the
  // headline in the flattering direction, and made this figure disagree with the
  // sum of the per-order ceilings (which always charged the floor) by exactly
  // $8.27. The engine now emits the floor as `processing_fees_known_floor`; both
  // sides charge it, and under the attributed view the two figures are identical.
  const fees = s.processing_fees_known_floor
  const revenue = s.total_net_revenue
  const result = r2(revenue - cogs - fees - marketing)
  const marginPct = revenue ? (result / revenue) * 100 : null

  // Landed-cost tiers actually used, derived from the line items - not typed in.
  const tierMap = new Map()
  for (const l of pnl.line_items) {
    if (!l.cogs_tier_units) continue
    const cur = tierMap.get(l.cogs_tier_units) || {
      tier: l.cogs_tier_units,
      perUnit: l.landed_cost_per_unit,
      units: 0,
      cost: 0,
    }
    cur.units += l.qty || 0
    cur.cost += l.cogs_total || 0
    tierMap.set(l.cogs_tier_units, cur)
  }
  const tiers = [...tierMap.values()]
    .map((t) => ({ ...t, cost: r2(t.cost) }))
    .sort((a, b) => a.tier - b.tier)
  const leggingUnits = tiers.reduce((a, t) => a + t.units, 0)

  /**
   * Known costs the figure above does NOT carry. Each entry either has a dollar
   * amount (`amount`) or is genuinely unquantified (`amount: null`). Every one
   * of them makes the loss BIGGER. None of them can make it smaller.
   */
  const excluded = [
    {
      key: 'outbound',
      label: 'Outbound shipping paid to the carrier',
      amount: null,
      scope: `TBD on all ${pnl.orders.length} orders`,
      why: 'Not exposed in the Shopify Admin order payload. One order shipped First Class Package International, so a single domestic scalar would understate it even once a figure exists.',
    },
    {
      key: 'nonleg',
      label: `Landed COGS on ${tbdUnits} unsourced unit${tbdUnits === 1 ? '' : 's'}`,
      amount: null,
      scope: [...tbdUnitsByType.entries()].map(([t, n]) => `${t} ×${n}`).join(' · '),
      why: 'Not covered by the Alibaba quote, which prices the legging only. No supplier price was estimated or inferred.',
    },
    {
      key: 'feeleg',
      label: 'Processing fees on the unpriced captured tender legs',
      amount: null,
      scope: `${s.processing_fees_tbd_orders} orders carry a captured leg with no Shopify fee record`,
      why:
        'The figure above already charges the $' +
        s.processing_fees_known_floor.toFixed(2) +
        ' floor ($' +
        s.processing_fees_known.toFixed(2) +
        ' fully settled + $' +
        s.processing_fees_known_partial_on_tbd_orders.toFixed(2) +
        ' already reported on the unsettled orders). What is still missing is the fee on the legs Shopify has not priced at all — unknown, and greater than or equal to $0.',
    },
  ]

  if (viewKey === 'attributed') {
    excluded.push({
      key: 'unallocated',
      label: 'Meta spend not assigned to any order',
      amount: s.marketing_spend_unallocated,
      scope: 'a 0-result campaign plus the per-result residual',
      why: 'Real money that left the bank and is deliberately never spread across orders. Switch to Full Meta spend to charge it.',
    })
  }

  const quantifiedExcluded = r2(
    excluded.reduce((a, e) => a + (isKnown(e.amount) ? e.amount : 0), 0)
  )

  return {
    view,
    revenue,
    cogs,
    fees,
    marketing,
    result,
    marginPct,
    tiers,
    leggingUnits,
    /** Units in the window with no landed cost anywhere in config/cogs.json. */
    unsourcedUnits: tbdUnits,
    unsourcedByType: [...tbdUnitsByType.entries()].map(([type, units]) => ({ type, units })),
    excluded,
    quantifiedExcluded,
    /** result once the quantified exclusions above are also charged. */
    resultWithQuantified: r2(result - quantifiedExcluded),
    unquantifiedCount: excluded.filter((e) => !isKnown(e.amount)).length,
  }
}

/* ==========================================================================
   Channel cohorts
   ========================================================================== */

/**
 * Per-campaign ceiling, charging the campaign its FULL spend rather than the
 * per-result amount assigned to matched orders. That is the cash-truthful view
 * for a campaign: the 0-result campaign spent $39.28 and matched no order, so
 * its result is exactly −$39.28 and nothing else.
 *
 * The engine's own `net_profit_after_cogs` stays null (outbound shipping is
 * unknown and no campaign carries an allocable share of it), but as of repair
 * R-11 it now also emits `cogs_known` and `profit_ceiling_after_cogs`. Both are
 * rendered alongside this figure. The two ceilings differ by design: the engine's
 * charges revenue − COGS − spend, this one ALSO charges the matched orders'
 * processing fees, so it is the stricter of the two.
 */
export function campaignCeiling(campaign, orders, cogsByOrder) {
  const matched = orders.filter((o) => o.campaign_id === campaign.campaign_id)
  let revenue = 0
  let cogs = 0
  let fees = 0
  const heldAtZero = new Set()
  for (const o of matched) {
    const c = orderCeiling(o, cogsByOrder.get(o.order))
    revenue += o.total_net_revenue || 0
    cogs += c.cogs
    fees += c.fee
    for (const h of c.heldAtZero) if (h !== 'marketing cost') heldAtZero.add(h)
  }
  heldAtZero.add('outbound shipping')
  const value = r2(revenue - cogs - fees - (campaign.spend || 0))
  return {
    matched: matched.length,
    revenue: r2(revenue),
    cogs: r2(cogs),
    fees: r2(fees),
    spend: campaign.spend || 0,
    value,
    heldAtZero: [...heldAtZero],
    cannotBeProfitable: value <= 0,
  }
}

export const CHANNEL_ORDER = ['Paid', 'Organic', 'Seeding/Gifted', 'Unattributed']

export const CHANNEL_COLOR = {
  Paid: '#6D4AA8',
  Organic: '#4E2A6E',
  'Seeding/Gifted': '#E0567A',
  Unattributed: '#8E86A0',
}

/**
 * Per-channel roll-up of the SAME ceiling arithmetic, so the channel bars and
 * the order cards can never disagree. `complete` says whether every cost in
 * that channel is actually known; where it is false the bar is drawn as
 * explicitly incomplete rather than being quietly trusted.
 */
export function buildChannels(orders, cogsByOrder) {
  const m = new Map()
  for (const o of orders) {
    const c = orderCeiling(o, cogsByOrder.get(o.order))
    const cur = m.get(o.attribution) || {
      channel: o.attribution,
      color: CHANNEL_COLOR[o.attribution] || '#8E86A0',
      orders: 0,
      units: 0,
      leggingUnits: 0,
      revenue: 0,
      cogs: 0,
      fees: 0,
      marketing: 0,
      ceiling: 0,
      cogsTbd: 0,
      feeTbd: 0,
      marketingTbd: 0,
      outboundTbd: 0,
      cannot: 0,
    }
    cur.orders += 1
    cur.units += o.units_total || 0
    cur.leggingUnits += o.legging_units || 0
    cur.revenue += o.total_net_revenue || 0
    cur.cogs += c.cogs
    cur.fees += c.fee
    cur.marketing += c.marketing
    cur.ceiling += c.value
    if (!isKnown(o.cogs)) cur.cogsTbd += 1
    if (!isKnown(o.processing_fee)) cur.feeTbd += 1
    if (!isKnown(o.marketing_cost)) cur.marketingTbd += 1
    if (!isKnown(o.outbound_shipping_cost)) cur.outboundTbd += 1
    if (c.cannotBeProfitable) cur.cannot += 1
    m.set(o.attribution, cur)
  }
  const rows = [...m.values()].map((r) => {
    /**
     * COST COVERAGE — the share of this channel's cost inputs that are actually
     * measured, over the three order-level costs the ceiling consumes: COGS,
     * processing fee, marketing.
     *
     * Outbound shipping is deliberately EXCLUDED from the denominator. It is
     * unknown on all 45 orders in every channel, so including it would score
     * every channel identically and the signal would carry no information at
     * all — which is exactly what happened on the first pass. Its universal
     * absence is stated on the card instead, where it cannot be missed.
     *
     * The point of the measure: a bar sitting high because its costs were never
     * measured must not read as a bar sitting high because the channel earned
     * it. Unattributed scores 0% here, and that is the whole story of its bar.
     */
    const cells = r.orders * 3
    const missing = r.cogsTbd + r.feeTbd + r.marketingTbd
    const costCoverage = cells ? (cells - missing) / cells : 1
    return {
      ...r,
      revenue: r2(r.revenue),
      cogs: r2(r.cogs),
      fees: r2(r.fees),
      marketing: r2(r.marketing),
      ceiling: r2(r.ceiling),
      costCoverage,
      costCoveragePct: Math.round(costCoverage * 100),
      complete: missing === 0,
      /** Below this the bar is drawn dashed: too little of its cost is measured to read. */
      mostlyUnmeasured: costCoverage < 0.8,
      tbdKinds: [
        r.cogsTbd ? `COGS ×${r.cogsTbd}` : null,
        r.feeTbd ? `fee ×${r.feeTbd}` : null,
        r.marketingTbd ? `marketing ×${r.marketingTbd}` : null,
      ].filter(Boolean),
    }
  })
  rows.sort((a, b) => CHANNEL_ORDER.indexOf(a.channel) - CHANNEL_ORDER.indexOf(b.channel))
  return rows
}
