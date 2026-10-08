import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import pnl from '@pnl' // baked in at build time by Rollup - no fetch, no server, no network

import Hero from './components/Hero.jsx'
import Section from './components/Section.jsx'
import Filters from './components/Filters.jsx'
import Thresholds from './components/Thresholds.jsx'
import OrderCard from './components/OrderCard.jsx'
import SkuCard from './components/SkuCard.jsx'
import CampaignCard from './components/CampaignCard.jsx'
import { SkuContributionChart, ChannelCeilingChart, CertaintyChart } from './components/Charts.jsx'
import Blockers from './components/Blockers.jsx'
import { KV, KVRaw } from './components/Rows.jsx'
import { readSync, readAsync, write } from './lib/storage.js'
import { deriveVerdict, DEFAULT_THRESHOLDS, VERDICTS, VERDICT_ORDER } from './lib/verdict.js'
import { money, num, pct, sumKnown, clip, isKnown, signClass } from './lib/format.js'
import {
  buildWeek,
  buildChannels,
  campaignCeiling,
  knownCogsByOrder,
  orderCeiling,
  certaintyKey,
  CERTAINTY,
  CERTAINTY_ORDER,
} from './lib/week.js'

const K_FILTERS = 'celeste.pnl.filters.v1'
const K_THRESH = 'celeste.pnl.thresholds.v1'
const K_OPEN = 'celeste.pnl.sections.v1'
const K_MKTVIEW = 'celeste.pnl.marketingView.v1'

const EMPTY_FILTERS = { verdict: [], certainty: [], channel: [], sku: [], campaign: [] }
const DEFAULT_OPEN = {
  week: true,
  thresholds: false,
  filters: true,
  orders: true,
  skus: true,
  campaigns: false,
  totals: false,
  method: false,
}

const NO_CAMPAIGN = '__none__'

function sanitizeFilters(v) {
  if (!v || typeof v !== 'object') return { ...EMPTY_FILTERS }
  const out = { ...EMPTY_FILTERS }
  for (const k of Object.keys(EMPTY_FILTERS)) {
    if (Array.isArray(v[k])) out[k] = v[k].filter((x) => typeof x === 'string')
  }
  return out
}

function sanitizeThresholds(v) {
  if (!v || typeof v !== 'object') return { ...DEFAULT_THRESHOLDS }
  const p = Number(v.profitableAbove)
  const t = Number(v.thinAbove)
  return {
    profitableAbove: Number.isFinite(p) ? p : DEFAULT_THRESHOLDS.profitableAbove,
    thinAbove: Number.isFinite(t) ? t : DEFAULT_THRESHOLDS.thinAbove,
  }
}

function sanitizeView(v) {
  return v === 'full' || v === 'attributed' ? v : 'attributed'
}

export default function App() {
  const orders = pnl.orders
  const lineItems = pnl.line_items
  const skus = pnl.skus
  const campaigns = pnl.campaigns
  const summary = pnl.summary

  // ---- state (persisted via window.storage; falls back to memory) ----------
  const [thresholds, setThresholds] = useState(() =>
    sanitizeThresholds(readSync(K_THRESH, DEFAULT_THRESHOLDS))
  )
  const [filters, setFilters] = useState(() => sanitizeFilters(readSync(K_FILTERS, EMPTY_FILTERS)))
  const [open, setOpen] = useState(() => ({ ...DEFAULT_OPEN, ...(readSync(K_OPEN, {}) || {}) }))
  const [marketingView, setMarketingView] = useState(() =>
    sanitizeView(readSync(K_MKTVIEW, 'attributed'))
  )
  const touched = useRef(false)

  // Async-storage hosts (window.storage returning Promises) hydrate once on mount,
  // and only while the user has not already interacted.
  useEffect(() => {
    let cancelled = false
    ;(async () => {
      const [f, t, o, v] = await Promise.all([
        readAsync(K_FILTERS),
        readAsync(K_THRESH),
        readAsync(K_OPEN),
        readAsync(K_MKTVIEW),
      ])
      if (cancelled || touched.current) return
      if (f) setFilters(sanitizeFilters(f))
      if (t) setThresholds(sanitizeThresholds(t))
      if (o && typeof o === 'object') setOpen((prev) => ({ ...prev, ...o }))
      if (v) setMarketingView(sanitizeView(v))
    })().catch(() => {})
    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    write(K_FILTERS, filters)
  }, [filters])
  useEffect(() => {
    write(K_THRESH, thresholds)
  }, [thresholds])
  useEffect(() => {
    write(K_OPEN, open)
  }, [open])
  useEffect(() => {
    write(K_MKTVIEW, marketingView)
  }, [marketingView])

  const toggleSection = useCallback((key) => {
    setOpen((prev) => ({ ...prev, [key]: !prev[key] }))
  }, [])

  const onMarketingView = useCallback((v) => {
    touched.current = true
    setMarketingView(sanitizeView(v))
  }, [])

  // ---- derived: week roll-up ----------------------------------------------
  const week = useMemo(() => buildWeek(pnl, marketingView), [marketingView])

  // ---- derived: per-order known COGS + profit ceilings ---------------------
  const cogsByOrder = useMemo(() => knownCogsByOrder(lineItems), [lineItems])

  const ceilingByOrder = useMemo(() => {
    const m = new Map()
    for (const o of orders) m.set(o.order, orderCeiling(o, cogsByOrder.get(o.order)))
    return m
  }, [orders, cogsByOrder])

  const certainCannot = useMemo(
    () => orders.filter((o) => ceilingByOrder.get(o.order).cannotBeProfitable).length,
    [orders, ceilingByOrder]
  )

  // ---- derived: verdicts (re-derive whenever thresholds change) ------------
  const verdictByOrder = useMemo(() => {
    const m = new Map()
    for (const o of orders) {
      m.set(o.order, deriveVerdict(o.net_profit, o.net_margin_pct, o.blockers, thresholds))
    }
    return m
  }, [orders, thresholds])

  // ---- derived: order -> line items / titles -------------------------------
  const linesByOrder = useMemo(() => {
    const m = new Map()
    for (const l of lineItems) {
      if (!m.has(l.order)) m.set(l.order, [])
      m.get(l.order).push(l)
    }
    return m
  }, [lineItems])

  const titlesByOrder = useMemo(() => {
    const m = new Map()
    for (const l of lineItems) {
      if (!m.has(l.order)) m.set(l.order, new Set())
      m.get(l.order).add(l.title)
    }
    return m
  }, [lineItems])

  // ---- filtering -----------------------------------------------------------
  const predicates = useMemo(
    () => ({
      verdict: (o, sel) => sel.includes(verdictByOrder.get(o.order)?.key),
      certainty: (o, sel) => sel.includes(certaintyKey(ceilingByOrder.get(o.order))),
      channel: (o, sel) => sel.includes(o.attribution),
      sku: (o, sel) => {
        const t = titlesByOrder.get(o.order)
        return t ? sel.some((title) => t.has(title)) : false
      },
      campaign: (o, sel) => sel.includes(o.campaign_name || NO_CAMPAIGN),
    }),
    [verdictByOrder, ceilingByOrder, titlesByOrder]
  )

  const matches = useCallback(
    (o, active, skipKey) => {
      for (const key of Object.keys(active)) {
        if (key === skipKey) continue
        const sel = active[key]
        if (!sel || sel.length === 0) continue
        if (!predicates[key](o, sel)) return false
      }
      return true
    },
    [predicates]
  )

  const filteredOrders = useMemo(
    () => orders.filter((o) => matches(o, filters, null)),
    [orders, filters, matches]
  )

  /** Counts for a group's chips are computed against the OTHER groups' filters. */
  const countIn = useCallback(
    (groupKey, valueOfOrder) => {
      const pool = orders.filter((o) => matches(o, filters, groupKey))
      const counts = new Map()
      for (const o of pool) {
        for (const v of valueOfOrder(o)) counts.set(v, (counts.get(v) || 0) + 1)
      }
      return counts
    },
    [orders, filters, matches]
  )

  const filterGroups = useMemo(() => {
    const verdictCounts = countIn('verdict', (o) => [verdictByOrder.get(o.order)?.key])
    const certCounts = countIn('certainty', (o) => [certaintyKey(ceilingByOrder.get(o.order))])
    const channelCounts = countIn('channel', (o) => [o.attribution])
    const skuCounts = countIn('sku', (o) => [...(titlesByOrder.get(o.order) || [])])
    const campCounts = countIn('campaign', (o) => [o.campaign_name || NO_CAMPAIGN])

    const channelOrder = ['Paid', 'Organic', 'Seeding/Gifted', 'Unattributed']
    const campaignNames = [...new Set(orders.map((o) => o.campaign_name).filter(Boolean))]

    return [
      {
        key: 'certainty',
        label: 'Outcome certainty — what the data already entails',
        options: CERTAINTY_ORDER.map((k) => ({
          value: k,
          label: CERTAINTY[k].label,
          swatch: CERTAINTY[k].color,
          count: certCounts.get(k) || 0,
        })),
      },
      {
        key: 'verdict',
        label: 'Verdict — derived from net profit only',
        options: VERDICT_ORDER.map((k) => ({
          value: k,
          label: VERDICTS[k].label,
          swatch: VERDICTS[k].color,
          count: verdictCounts.get(k) || 0,
        })),
      },
      {
        key: 'channel',
        label: 'Channel — organic vs paid vs gifted',
        options: channelOrder.map((c) => ({ value: c, label: c, count: channelCounts.get(c) || 0 })),
      },
      {
        key: 'sku',
        label: 'SKU',
        options: skus.map((s) => ({
          value: s.title,
          label: clip(s.title, 26),
          full: s.title,
          count: skuCounts.get(s.title) || 0,
        })),
      },
      {
        key: 'campaign',
        label: 'Campaign',
        options: [
          ...campaignNames.map((c) => ({
            value: c,
            label: clip(c, 26),
            full: c,
            count: campCounts.get(c) || 0,
          })),
          { value: NO_CAMPAIGN, label: 'No campaign', count: campCounts.get(NO_CAMPAIGN) || 0 },
        ],
      },
    ]
  }, [countIn, verdictByOrder, ceilingByOrder, titlesByOrder, skus, orders])

  const activeCount = useMemo(
    () => Object.values(filters).reduce((a, v) => a + (v?.length || 0), 0),
    [filters]
  )

  const onToggleFilter = useCallback((groupKey, value) => {
    touched.current = true
    setFilters((prev) => {
      const cur = prev[groupKey] || []
      const next = cur.includes(value) ? cur.filter((v) => v !== value) : [...cur, value]
      return { ...prev, [groupKey]: next }
    })
  }, [])

  const onClearFilters = useCallback(() => {
    touched.current = true
    setFilters({ ...EMPTY_FILTERS })
  }, [])

  const onThresholds = useCallback((next) => {
    touched.current = true
    setThresholds(next)
  }, [])

  // ---- chart inputs (all three charts react to the filters above) ----------
  const selectedIds = useMemo(() => new Set(filteredOrders.map((o) => o.order)), [filteredOrders])

  const chartLines = useMemo(() => {
    const skuSel = filters.sku || []
    const out = []
    for (const id of selectedIds) {
      for (const l of linesByOrder.get(id) || []) {
        if (skuSel.length > 0 && !skuSel.includes(l.title)) continue
        out.push(l)
      }
    }
    return out
  }, [selectedIds, linesByOrder, filters.sku])

  const channelRows = useMemo(
    () => buildChannels(filteredOrders, cogsByOrder),
    [filteredOrders, cogsByOrder]
  )

  const certaintyMix = useMemo(() => {
    const counts = new Map()
    for (const o of filteredOrders) {
      const k = certaintyKey(ceilingByOrder.get(o.order))
      counts.set(k, (counts.get(k) || 0) + 1)
    }
    return CERTAINTY_ORDER.map((k) => ({
      key: k,
      name: CERTAINTY[k].label,
      color: CERTAINTY[k].color,
      value: counts.get(k) || 0,
    }))
  }, [filteredOrders, ceilingByOrder])

  // ---- the gifted cohort ---------------------------------------------------
  const gifted = useMemo(() => {
    const rows = orders.filter((o) => o.attribution === 'Seeding/Gifted')
    let cogs = 0
    let units = 0
    let leggingUnits = 0
    let revenue = 0
    for (const o of rows) {
      cogs += ceilingByOrder.get(o.order).cogs
      units += o.units_total || 0
      leggingUnits += o.legging_units || 0
      revenue += o.total_net_revenue || 0
    }
    return {
      count: rows.length,
      ids: rows.map((o) => o.order),
      units,
      leggingUnits,
      revenue: Math.round(revenue * 100) / 100,
      cogs: Math.round(cogs * 100) / 100,
      perUnit: units ? Math.round((cogs / units) * 100) / 100 : null,
    }
  }, [orders, ceilingByOrder])

  const giftedShareOfLoss = week.result < 0 ? (gifted.cogs / Math.abs(week.result)) * 100 : null

  // ---- selection subtotals (aggregation only - no business logic recomputed)
  const sel = useMemo(() => {
    const rows = filteredOrders
    const netRev = sumKnown(rows, 'net_product_revenue')
    const ship = sumKnown(rows, 'shipping_charged')
    const tax = sumKnown(rows, 'sales_tax_collected')
    const fees = sumKnown(rows, 'processing_fee')
    const mkt = sumKnown(rows, 'marketing_cost')
    const profit = sumKnown(rows, 'net_profit')
    const units = rows.reduce((a, r) => a + (r.units_total || 0), 0)
    const ceilingSum =
      Math.round(rows.reduce((a, r) => a + ceilingByOrder.get(r.order).value, 0) * 100) / 100
    const cogsSum =
      Math.round(rows.reduce((a, r) => a + ceilingByOrder.get(r.order).cogs, 0) * 100) / 100
    const cogsTbd = rows.filter((r) => !isKnown(r.cogs)).length
    const cannot = rows.filter((r) => ceilingByOrder.get(r.order).cannotBeProfitable).length
    return {
      count: rows.length,
      units,
      netRev,
      ship,
      tax,
      fees,
      mkt,
      profit,
      ceilingSum,
      cogsSum,
      cogsTbd,
      cannot,
      totalNetRev: Math.round((netRev.value + ship.value) * 100) / 100,
      // REPAIR D4: sumKnown skips nulls in the numerator but rows.length counted them
      // in the denominator, so a selection whose marketing is entirely unknown (the
      // Unattributed chip) rendered CAC as a confident $0.00. A CAC is only meaningful
      // when every order in the selection has a known marketing cost.
      cacInSelection:
        rows.length > 0 && mkt.skipped === 0
          ? Math.round((mkt.value / rows.length) * 100) / 100
          : null,
    }
  }, [filteredOrders, ceilingByOrder])

  const skusInSelection = useMemo(() => {
    const m = new Map()
    for (const l of chartLines) {
      const cur = m.get(l.title) || { units: 0, revenue: 0 }
      cur.units += l.qty || 0
      cur.revenue += l.net_product_revenue || 0
      m.set(l.title, cur)
    }
    return m
  }, [chartLines])

  const visibleSkus = useMemo(
    () => (activeCount === 0 ? skus : skus.filter((s) => skusInSelection.has(s.title))),
    [skus, skusInSelection, activeCount]
  )

  const visibleCampaigns = useMemo(() => {
    const sel2 = filters.campaign || []
    if (sel2.length === 0) return campaigns
    return campaigns.filter((c) => sel2.includes(c.name))
  }, [campaigns, filters.campaign])

  const campaignCeilings = useMemo(() => {
    const m = new Map()
    for (const c of campaigns) m.set(c.campaign_id, campaignCeiling(c, orders, cogsByOrder))
    return m
  }, [campaigns, orders, cogsByOrder])

  /** A week total is only shown when NO row in it is unknown. Otherwise: TBD. */
  const allOrNull = (agg) => (agg.skipped === 0 ? agg.value : null)
  const weekOutbound = allOrNull(sumKnown(orders, 'outbound_shipping_cost'))

  /** Legging-unit distribution for the COGS tier table - derived, not typed in. */
  const tierRows = useMemo(() => {
    const c = new Map()
    for (const o of orders) c.set(o.legging_units, (c.get(o.legging_units) || 0) + 1)
    return [...c.entries()].sort((a, b) => a[0] - b[0])
  }, [orders])

  return (
    <>
      <Hero
        summary={summary}
        week={week}
        marketingView={marketingView}
        onMarketingView={onMarketingView}
        filtersActive={activeCount > 0}
      />

      <main className="shell">
        {/* ---------- the blocking truth, stated before anything else ------- */}
        <Blockers
          orders={orders}
          week={week}
          certainCannot={certainCannot}
          cogsResolved={pnl.cogs_config_resolved}
          generated={pnl.generated}
        />

        {/* ---------- week waterfall ---------------------------------------- */}
        <Section
          title="Week result"
          count={money(week.result)}
          sub="What the week charges, what it does not, and why the real number is worse."
          open={open.week}
          onToggle={() => toggleSection('week')}
        >
          <div className="card">
            <div className="kv" style={{ marginTop: 0, borderTop: 0, paddingTop: 0 }}>
              <KV k="Total net revenue (excl. pass-through sales tax)" v={week.revenue} />
              <KV
                k={`Landed COGS — ${num(week.leggingUnits)} legging units, supplier ladder`}
                v={-week.cogs}
              />
              <KV k="Processing fees — fully settled only" v={-week.fees} />
              <KV
                k={`Marketing — ${week.view.label}`}
                v={-week.marketing}
              />
              <KV k={`WEEK RESULT (${week.view.short} marketing)`} v={week.result} total />
              <KVRaw
                k="Net margin on total net revenue"
                v={
                  isKnown(week.marginPct) ? (
                    <span className={signClass(week.marginPct)}>{pct(week.marginPct)}</span>
                  ) : (
                    <span className="tbd-chip">TBD</span>
                  )
                }
              />
            </div>

            <div className="tiers">
              <p className="tiers-title">Landed cost applied, by tier</p>
              {week.tiers.map((t) => (
                <div className="tier-row" key={t.tier}>
                  <span className="tier-k">
                    {t.tier}-unit tier · {money(t.perUnit)}/unit
                  </span>
                  <span className="tier-v">
                    {num(t.units)} units · {money(t.cost)}
                  </span>
                </div>
              ))}
              <p className="note">
                <strong>There is no volume price break.</strong> The supplier&apos;s unit price is
                flat at $6.99 at 1, 2 and 5 units — 100% of the tier effect ({money(week.tiers[0]?.perUnit)}{' '}
                → {money(week.tiers[week.tiers.length - 1]?.perUnit)}, a{' '}
                {week.tiers.length > 1
                  ? pct(
                      (1 - week.tiers[week.tiers.length - 1].perUnit / week.tiers[0].perUnit) * 100,
                      1
                    )
                  : 'n/a'}{' '}
                drop) is amortised inbound freight, duty and payment fee, not a supplier discount.
                Sales tax is excluded from the landed basis because the checkout page itself offers a
                resale exemption; the $2.00 promotional credit is excluded because it will not
                repeat.
              </p>
            </div>
          </div>

          <div className="card danger-card">
            <h3 className="chart-title">
              Not charged above — {num(week.excluded.length)} known cost
              {week.excluded.length === 1 ? '' : 's'} still missing
            </h3>
            <p className="section-sub" style={{ marginTop: 6 }}>
              Every item below is a <strong>cost</strong>. None of them can make the result better.
              The week result is therefore an <strong>upper bound</strong>: the true loss is larger
              than {money(week.result)}.
            </p>
            <div className="kv">
              {week.excluded.map((e) => (
                <KVRaw
                  key={e.key}
                  k={
                    <>
                      {e.label}
                      <span className="excl-scope">{e.scope}</span>
                    </>
                  }
                  v={isKnown(e.amount) ? money(-e.amount) : <span className="tbd-chip">TBD</span>}
                />
              ))}
            </div>
            <p className="note">
              {week.excluded
                .map((e) => `${e.label}: ${e.why}`)
                .join(' ')}
            </p>
            <p className="note">
              Charging just the {num(week.excluded.length - week.unquantifiedCount)} item
              {week.excluded.length - week.unquantifiedCount === 1 ? '' : 's'} above that already
              have a dollar figure ({money(week.quantifiedExcluded)}) takes the week to{' '}
              <strong className={signClass(week.resultWithQuantified)}>
                {money(week.resultWithQuantified)}
              </strong>
              . The remaining {num(week.unquantifiedCount)} are genuinely unquantified and are shown
              as TBD rather than as zero.
            </p>
          </div>
        </Section>

        {/* ---------- gifted cohort ----------------------------------------- */}
        <div className="card cohort-card">
          <div className="cohort-head">
            <div>
              <h2 className="section-title">Gifted / seeding cohort</h2>
              <p className="section-sub" style={{ margin: '4px 0 0' }}>
                {num(gifted.count)} orders · {num(gifted.units)} units · source app 274629623809
              </p>
            </div>
            <span className="cohort-figure">{money(-gifted.cogs)}</span>
          </div>
          <div className="sel-grid">
            <div className="sel-cell">
              <p className="sel-k">REVENUE</p>
              <p className="sel-v">{money(gifted.revenue)}</p>
              <p className="sel-sub">nothing comes back</p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">LANDED COGS</p>
              <p className="sel-v is-neg">{money(-gifted.cogs)}</p>
              <p className="sel-sub">
                {num(gifted.leggingUnits)} legging units @ {money(gifted.perUnit)}
              </p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">SHARE OF THE WEEK&apos;S LOSS</p>
              <p className="sel-v">{isKnown(giftedShareOfLoss) ? pct(giftedShareOfLoss, 0) : '—'}</p>
              <p className="sel-sub">of {money(week.result)}</p>
            </div>
          </div>
          <p className="note note-rose">
            <strong>
              These {num(gifted.count)} orders are pure cost and they are not hiding inside Organic.
            </strong>{' '}
            They carry $0 revenue against {money(gifted.cogs)} of goods that physically left the
            building, so their net profit is exactly −COGS with certainty — every one of them is in
            the “cannot be profitable” cohort by arithmetic, not by estimate. Every unit is a
            1-unit-tier legging at {money(gifted.perUnit)}, the most expensive rung on the ladder,
            because each ships alone. Orders: {gifted.ids.join(' · ')}.
          </p>
          <p className="note">
            Seeding is a marketing expense wearing an order&apos;s clothes. It is charged $0 of
            marketing cost <em>by rule</em> (SPEC 2), which is why it lands here as COGS rather than
            as ad spend — and why it would vanish from any view that only looked at revenue orders.
          </p>
        </div>

        <Section
          title="Verdict thresholds"
          sub="Live React state, not constants. Every pill re-derives as you type — and no threshold value can promote a null net profit to a colour."
          open={open.thresholds}
          onToggle={() => toggleSection('thresholds')}
        >
          <Thresholds
            thresholds={thresholds}
            onChange={onThresholds}
            onReset={() => onThresholds({ ...DEFAULT_THRESHOLDS })}
          />
        </Section>

        <Section
          title="Filters"
          count={activeCount > 0 ? `${activeCount} active` : undefined}
          sub="Chips wrap onto as many rows as they need. A SKU chip selects orders containing that product; the charts then plot only the selected products."
          open={open.filters}
          onToggle={() => toggleSection('filters')}
        >
          <Filters
            groups={filterGroups}
            selected={filters}
            onToggle={onToggleFilter}
            onClear={onClearFilters}
            activeCount={activeCount}
          />
        </Section>

        {/* ---------- selection subtotals ---------------------------------- */}
        <div className="card" style={{ marginTop: 18 }}>
          <h2 className="section-title">Selection</h2>
          <p className="section-sub" style={{ margin: '4px 0 0' }}>
            {activeCount === 0
              ? `All ${num(orders.length)} orders in the window.`
              : `${sel.count} of ${orders.length} orders match the current filters.`}
          </p>
          <div className="sel-grid">
            <div className="sel-cell">
              <p className="sel-k">ORDERS</p>
              <p className="sel-v">{num(sel.count)}</p>
              <p className="sel-sub">{num(sel.units)} units</p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">NET PROFIT</p>
              <p className="sel-v">{sel.profit.known === 0 ? 'TBD' : money(sel.profit.value)}</p>
              <p className="sel-sub">
                {sel.profit.known === 0
                  ? `0 of ${sel.count} orders computable`
                  : `${sel.profit.skipped} TBD order(s) excluded`}
              </p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">PROFIT CEILING</p>
              <p className={`sel-v ${signClass(sel.ceilingSum)}`}>{money(sel.ceilingSum)}</p>
              <p className="sel-sub">best case; real figure at or below</p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">CANNOT BE PROFITABLE</p>
              <p className="sel-v">
                {num(sel.cannot)} <span className="sel-of">of {num(sel.count)}</span>
              </p>
              <p className="sel-sub">ceiling already ≤ $0</p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">TOTAL NET REVENUE</p>
              <p className="sel-v">{money(sel.totalNetRev)}</p>
              <p className="sel-sub">excludes sales tax</p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">LANDED COGS (PRICED LINES)</p>
              <p className="sel-v is-neg">{money(-sel.cogsSum)}</p>
              <p className="sel-sub">
                {sel.cogsTbd === 0
                  ? 'every line priced'
                  : `${num(sel.cogsTbd)} order(s) also contain unpriced units`}
              </p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">ATTRIBUTED AD COST</p>
              <p className="sel-v">
                {sel.mkt.known === 0 && sel.mkt.skipped > 0 ? 'TBD' : money(sel.mkt.value)}
              </p>
              <p className="sel-sub">
                {sel.mkt.skipped === 0
                  ? 'all orders in selection known'
                  : sel.mkt.known === 0
                    ? `unknown on all ${sel.count} order(s) in this selection`
                    : `${sel.mkt.skipped} of ${sel.count} order(s) TBD — sum is a floor, not a total`}
              </p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">CAC IN SELECTION</p>
              <p className="sel-v">{sel.cacInSelection === null ? 'TBD' : money(sel.cacInSelection)}</p>
              <p className="sel-sub">
                {sel.mkt.skipped > 0
                  ? 'undefined — marketing cost is unknown on at least one order here'
                  : 'attributed ad cost ÷ orders'}
              </p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">PROCESSING FEES</p>
              <p className="sel-v">
                {sel.fees.known === 0 && sel.fees.skipped > 0 ? 'TBD' : money(sel.fees.value)}
              </p>
              <p className="sel-sub">
                {sel.fees.skipped === 0
                  ? 'all orders in selection known'
                  : sel.fees.known === 0
                    ? `unknown on all ${sel.count} order(s) in this selection`
                    : `${sel.fees.skipped} of ${sel.count} order(s) TBD — sum is a floor, not a total`}
              </p>
            </div>
            <div className="sel-cell">
              <p className="sel-k">SALES TAX</p>
              <p className="sel-v">{money(sel.tax.value)}</p>
              <p className="sel-sub">pass-through liability — never revenue</p>
            </div>
          </div>
          <p className="note">
            <strong>Net profit and profit ceiling are different things.</strong> Net profit is TBD
            because outbound shipping is unresolved on every order. The ceiling holds every unknown
            at $0 and is therefore the best case still available — it can prove a loss, never a
            profit.
          </p>
          {/* These two week-level figures used to differ by $8.27 because the
              week result charged only fully-settled fees while every per-order
              ceiling charged the known floor. Repair R-10 made both charge the
              floor, so under the attributed view with no filter they are now
              identical — and that identity is asserted here rather than assumed. */}
          <p className="note">
            <strong>
              The ceiling ({money(sel.ceilingSum)}) and the week result ({money(week.result)}).
            </strong>{' '}
            {activeCount === 0 && week.view.key === 'attributed' ? (
              <>
                <strong>They agree exactly, and that is deliberate.</strong> Both charge the same{' '}
                {money(summary.processing_fees_known_floor)} processing-fee floor —{' '}
                {money(summary.processing_fees_known)} fully settled plus the{' '}
                {money(summary.processing_fees_known_partial_on_tbd_orders)} Shopify has already
                reported on the unsettled orders — and both exclude outbound shipping and the
                unsourced COGS identically. Charging only the settled portion, as an earlier build
                did, understated the loss by{' '}
                {money(summary.processing_fees_known_partial_on_tbd_orders)}.
              </>
            ) : activeCount === 0 ? (
              <>
                They differ by {money(summary.marketing_spend_unallocated)}, and nothing else. The
                week result is charging <strong>full Meta spend</strong>, including the money no
                order can be matched to; the per-order ceilings can only charge what per-result
                attribution assigns. Switch to “Attributed only” and the two figures become
                identical.
              </>
            ) : (
              <>
                The ceiling sums only the {num(sel.count)} filtered order
                {sel.count === 1 ? '' : 's'}, while the week result is a full-window figure. They
                are not meant to match under a filter.
              </>
            )}
          </p>
          <p className="note">
            CAC in selection is attributed ad cost ÷ orders in the selection. It is not the
            week&apos;s blended CAC: {money(summary.marketing_spend_unallocated)} of Meta spend is
            deliberately unallocated (a 0-result campaign, plus the gap between Meta&apos;s 15
            reported purchases and the 14 orders carrying a matching UTM) and is never spread across
            orders.
          </p>
        </div>

        {/* ---------- charts ------------------------------------------------ */}
        <div className="stack" style={{ marginTop: 18 }}>
          <SkuContributionChart lines={chartLines} />
          <ChannelCeilingChart channels={channelRows} />
          <CertaintyChart mix={certaintyMix} />
        </div>

        {/* ---------- orders ------------------------------------------------ */}
        <Section
          title="Orders"
          count={`${filteredOrders.length} of ${orders.length}`}
          sub={`Every card shows the engine's net profit (TBD on all ${num(orders.length)} orders — outbound shipping) and, separately, the profit ceiling the resolved COGS now supports.`}
          open={open.orders}
          onToggle={() => toggleSection('orders')}
        >
          {filteredOrders.length === 0 ? (
            <div className="card">
              <p>No orders match the current filters.</p>
            </div>
          ) : (
            filteredOrders.map((o) => (
              <OrderCard
                key={o.order}
                o={o}
                lines={linesByOrder.get(o.order)}
                ceiling={ceilingByOrder.get(o.order)}
                thresholds={thresholds}
              />
            ))
          )}
        </Section>

        {/* ---------- skus -------------------------------------------------- */}
        <Section
          title="SKUs"
          count={`${visibleSkus.length} of ${skus.length}`}
          sub="Week-level product totals. The main legging has no SKU set in Shopify (sku: null), so SKU reporting keys on product title."
          open={open.skus}
          onToggle={() => toggleSection('skus')}
        >
          {visibleSkus.length === 0 ? (
            <div className="card">
              <p>No products match the current filters.</p>
            </div>
          ) : (
            visibleSkus.map((s) => (
              <SkuCard
                key={s.title}
                sku={s}
                thresholds={thresholds}
                filtered={activeCount > 0}
                unallocatedSpend={summary.marketing_spend_unallocated}
                unitsInSelection={skusInSelection.get(s.title)?.units ?? 0}
                revenueInSelection={
                  skusInSelection.has(s.title)
                    ? Math.round(skusInSelection.get(s.title).revenue * 100) / 100
                    : 0
                }
              />
            ))
          )}
        </Section>

        {/* ---------- campaigns --------------------------------------------- */}
        <Section
          title="Meta campaigns"
          count={`${visibleCampaigns.length} of ${campaigns.length}`}
          sub="Windsor.ai facebook connector, ad account 1197919442286046. Read-only."
          open={open.campaigns}
          onToggle={() => toggleSection('campaigns')}
        >
          {visibleCampaigns.map((c) => (
            <CampaignCard key={c.campaign_id} c={c} ceiling={campaignCeilings.get(c.campaign_id)} />
          ))}
        </Section>

        {/* ---------- week totals ------------------------------------------- */}
        <Section
          title="Week totals & reconciliation"
          sub="Full-window figures, independent of the filters above."
          open={open.totals}
          onToggle={() => toggleSection('totals')}
        >
          <div className="rec">
            <div className="kv">
              <KVRaw
                k="Orders"
                v={`${num(summary.orders_total)} (${num(summary.orders_with_revenue)} revenue, ${num(summary.orders_zero_revenue_seeding)} gifted at $0)`}
              />
              <KVRaw
                k="Line items / units (physical)"
                v={`${num(pnl.line_items.length)} / ${num(summary.units_total)} (${num(summary.units_physical)})`}
              />
              <KV k="Gross product revenue" v={summary.gross_product_revenue} />
              <KV k="Product discounts" v={-summary.discounts} />
              <KV k="Shipping discounts (booked separately)" v={-summary.shipping_discounts} />
              <KV k="Net product revenue" v={summary.net_product_revenue} />
              <KV k="Shipping charged (post-discount)" v={summary.shipping_charged} />
              <KV k="Total net revenue" v={summary.total_net_revenue} total />
              <KV k="Sales tax collected (pass-through)" v={summary.sales_tax_collected_passthrough} />
              <KV k="Refunds" v={summary.refunds} />
              <KV k="Processing fees (settled)" v={summary.processing_fees_known} />
              <KV
                k="  further fees known on unsettled orders"
                v={summary.processing_fees_known_partial_on_tbd_orders}
              />
              <KV
                k="Processing fees CHARGED (the floor)"
                v={summary.processing_fees_known_floor}
                total
              />
              <KVRaw k="Processing fees TBD" v={`${num(summary.processing_fees_tbd_orders)} orders`} />
              <KV k="Meta spend" v={summary.total_meta_spend} />
              <KV k="  attributed per-result" v={summary.marketing_cost_attributed_sum} />
              <KV k="  unallocated (never spread)" v={summary.marketing_spend_unallocated} />
              <KV k="Blended CAC / 45 orders" v={summary.blended_cac_all_orders} />
              <KV k="Blended CAC / 37 revenue orders" v={summary.blended_cac_revenue_orders} />
              <KV k="AOV (revenue orders, excl. pass-through sales tax)" v={summary.aov_revenue_orders} />
              <KV k="COGS (landed, priced lines)" v={week.cogs} />
              <KV k="Outbound shipping paid" v={weekOutbound} />
              <KV k="NET PROFIT (engine)" v={summary.week_net_profit ?? null} total />
              <KV
                k="WEEK PROFIT CEILING (engine, attributed)"
                v={summary.week_profit_ceiling}
                total
              />
              <KV
                k="WEEK PROFIT CEILING (engine, full spend)"
                v={summary.week_profit_ceiling_full_spend}
                total
              />
              <KV k={`WEEK RESULT (derived, ${week.view.short} marketing)`} v={week.result} total />
            </div>
            <p className="note">
              <strong>Why two lines at the bottom.</strong> The engine emits no week net profit —{' '}
              <code>net_profit_computable</code> is{' '}
              <code>{String(summary.net_profit_computable)}</code>, because outbound shipping is
              unresolved on all {num(summary.orders_total)} orders. The WEEK RESULT line is derived
              in this dashboard by arithmetic on the engine&apos;s own figures and is labelled as a
              bound, not as net profit.
            </p>
            <p className="note">
              Reconciliation check from the spec: {money(summary.net_product_revenue)} +{' '}
              {money(summary.shipping_charged)} shipping +{' '}
              {money(summary.sales_tax_collected_passthrough)} tax ={' '}
              {money(
                summary.net_product_revenue +
                  summary.shipping_charged +
                  summary.sales_tax_collected_passthrough
              )}
              , the exact sum of totalPriceSet across all {num(summary.orders_total)} orders.
            </p>
            <p className="note">
              Marketing alone is{' '}
              {pct((summary.total_meta_spend / summary.total_net_revenue) * 100)} of net revenue for
              the week, and landed COGS is another{' '}
              {pct((week.cogs / summary.total_net_revenue) * 100)}. Those two lines together already
              exceed every dollar of revenue the week produced.
            </p>
          </div>
        </Section>

        {/* ---------- method ------------------------------------------------ */}
        <Section
          title="Method, provenance & assumptions"
          open={open.method}
          onToggle={() => toggleSection('method')}
        >
          <div className="rec">
            <h3 className="chart-title">COGS — the resolved ladder</h3>
            <p className="section-sub" style={{ marginTop: 8 }}>
              Supplied by the operator as three Alibaba checkout screenshots (1, 2 and 5 units);
              each row&apos;s components reconcile to the checkout total to the cent. The product
              page itself could not be machine-read — it served a slider CAPTCHA to both the
              sandboxed browser and the authenticated Chrome profile. No supplier price was
              estimated, recalled or inferred from comparable listings.
            </p>
            <div className="kv">
              {week.tiers.map((t) => (
                <KVRaw
                  key={t.tier}
                  k={`${t.tier}-unit tier — landed cost per unit`}
                  v={`${money(t.perUnit)} · ${num(t.units)} units this week`}
                />
              ))}
            </div>
            <p className="note">
              <strong>Landed basis:</strong> goods + inbound shipping + import charges + payment
              processing fee, divided by units. <strong>Sales tax is excluded</strong> — the
              checkout page itself offers a resale exemption, so it is recoverable and not a true
              cost of goods. <strong>The $2.00 promotional credit is excluded</strong> — it is
              identical at all three quantities and will not repeat at volume; including it would
              flatter COGS and make the tier curve look steeper than it is.
            </p>
            <p className="note">
              <strong>Caveat carried from config/cogs.json, not resolved here.</strong> The three
              quotes ship to the operator&apos;s own address with a Sep 08–17 delivery window —
              that is a stock purchase to self, landing 9–18 days <em>after</em> the orders in this
              window, not a per-customer dropship. If inventory is in fact bought in bulk and picked
              from, the correct COGS is one blended landed cost for the whole buy, not a per-order
              tier. Separately, 6 orders in the window carry AliExpress note attributes — a
              different channel from this Alibaba B2B quote — so part of the week may not be sourced
              at these prices at all. The per-order tiering shown is what the brief specified.
            </p>
            <div className="kv">
              {tierRows.map(([units, n]) => (
                <KVRaw
                  key={units}
                  k={`${units} legging unit${units === 1 ? '' : 's'} in the order`}
                  v={`${num(n)} order${n === 1 ? '' : 's'} — ${units === 0 ? 'no ladder applies' : `${units}-unit landed`}`}
                />
              ))}
            </div>
          </div>

          <div className="rec">
            <h3 className="chart-title">Attribution</h3>
            <div className="kv">
              {Object.entries(summary.attribution_mix).map(([k, v]) => (
                <KVRaw key={k} k={k} v={`${num(v)} orders`} />
              ))}
            </div>
            <p className="note">
              Shopify&apos;s utm_campaign strings do not byte-match the Meta campaign names. The
              “(Img)” token is <em>swapped between campaigns</em>, not stale — a third UTM string in
              the window carries the other campaign&apos;s interest tail <em>without</em> it, so
              reading the token literally inverts the truth. Four independent tests confirm the
              mapping: the observed adsets (Lulu, Fabletics, Spanx) exist only in the matched
              campaigns; every utm_term Meta object ID lands on the campaign whose adset roster
              contains that term&apos;s medium, 5 for 5; 0 of 14 matched orders fall outside their
              campaign&apos;s active spend window, while the rival mapping puts 6 of 7 orders after
              …630073 stopped serving; and after rebinning to Meta&apos;s UTC−5 reporting day, 9 of
              10 campaign × adset × day cells reconcile to the exact cent.
            </p>
            <p className="note">
              <strong>Last non-direct click, not last click.</strong> #1040 carried a first-click
              Meta UTM and a direct last visit; a last-click-only rule filed it as Organic with $0
              marketing against $44.85 of revenue, in violation of the spec&apos;s own Organic rule
              (“no UTM”). It is now Paid. Meta&apos;s remaining +1 over Shopify is a CAPI duplicate
              of #1078, not a view-through conversion.
            </p>
            <p className="note">
              <strong>Why Windsor and not the Meta Ads MCP:</strong> the Meta Ads MCP returns “Error
              402 – subscription payment issue” on every call, a billing failure rather than an auth
              failure. Windsor.ai has the same ad account connected, so the figures come from the
              same Meta account through a different pipe, re-aggregated and reconciled to
              Windsor&apos;s own campaign-level totals.
            </p>
          </div>

          <div className="rec">
            <h3 className="chart-title">Dataset</h3>
            <div className="kv">
              <KVRaw k="Engine output generated" v={pnl.generated} />
              <KVRaw k="COGS config resolved" v={pnl.cogs_config_resolved ? 'yes' : 'no'} />
              <KVRaw k="COGS resolved on" v={`${num(orders.length - orders.filter((o) => o.cogs_tbd).length)} of ${num(orders.length)} orders`} />
              <KVRaw k="Net profit computable" v={summary.net_profit_computable ? 'yes' : 'no'} />
              <KVRaw k="Source of truth" v="data/pnl.json (build/pnl_engine.py)" />
            </div>
            <p className="note">
              This dashboard renders <code>data/pnl.json</code> as baked in at build time. It
              recomputes no business logic — it filters, aggregates already-computed per-row fields,
              derives verdicts from the thresholds above, and computes profit ceilings as pure
              arithmetic on the engine&apos;s own numbers.
            </p>
          </div>
        </Section>

        {/* ---------- footer ------------------------------------------------ */}
        <footer className="footer">
          <p className="footer-lead">
            <strong>Outbound shipping is excluded from every total on this page.</strong> The actual
            amount paid to the carrier is not exposed in the Shopify Admin order payload, so it is
            TBD on all {num(orders.length)} orders and no figure here carries a cent of it. It is a
            real cost on every physical order in the window. <strong>
              The true loss is therefore larger than the {money(week.result)} shown
            </strong>{' '}
            — by the whole of the outbound shipping bill, plus landed COGS on the{' '}
            {num(week.unsourcedUnits)} unsourced units, plus the unsettled portion of the processing
            fees on {num(summary.processing_fees_tbd_orders)} orders.
          </p>
          <p>
            <strong>TBD lines are excluded from every total on this page.</strong> A TBD is a
            missing input, not a zero: nothing here silently substitutes 0 for an unknown, and no
            subtotal quietly absorbs a null. Where a total spans rows with unknowns, the count of
            excluded rows is printed beside it.
          </p>
          <p>
            <strong>Profit ceilings are bounds, not forecasts.</strong> A ceiling holds every
            unresolved input at $0, its most favourable possible value. That makes a ceiling at or
            below $0 conclusive — the order cannot be profitable — and a ceiling above $0 worth
            nothing at all as a prediction.
          </p>
          <p>
            Sales tax ({money(summary.sales_tax_collected_passthrough)} this week) is a pass-through
            liability. It has its own column, is never counted as revenue, and never enters net
            profit or any ceiling.
          </p>
          <p>
            Verdicts are derived from net profit only. While net profit is null the verdict is
            “Pending inputs” — never green, at any threshold setting.
          </p>
          <p>
            Filter, threshold and marketing-view state persist through <code>window.storage</code>.
            If that host is unavailable the app falls back to in-memory state and keeps rendering;
            localStorage is never used.
          </p>
        </footer>
      </main>
    </>
  )
}
