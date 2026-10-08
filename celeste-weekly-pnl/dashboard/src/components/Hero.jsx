import React from 'react'
import { money, num, pct, isKnown } from '../lib/format.js'
import { MARKETING_VIEWS, MARKETING_VIEW_ORDER } from '../lib/week.js'

/**
 * Net margin ring.
 *
 * Three states, all visually distinct:
 *   · unknown  -> dashed indeterminate track reading TBD. Never a 0% arc,
 *                 because 0% is a claim and TBD is not.
 *   · positive -> arc sweeps CLOCKWISE from 12 o'clock, in the band colour.
 *   · negative -> arc sweeps COUNTER-CLOCKWISE from 12 o'clock, in red, and the
 *                 label carries a real minus sign. A loss must never be able to
 *                 look like a gain of the same size, which is exactly what an
 *                 abs() sweep would have produced.
 */
function MarginRing({ marginPct, color, negative }) {
  const size = 116
  const stroke = 11
  const r = (size - stroke) / 2
  const c = 2 * Math.PI * r
  const known = isKnown(marginPct)
  const clamped = known ? Math.max(-100, Math.min(100, marginPct)) : 0
  const dash = known ? (Math.abs(clamped) / 100) * c : 0
  const label = known ? pct(marginPct, 0) : 'TBD'

  return (
    <svg
      width={size}
      height={size}
      viewBox={`0 0 ${size} ${size}`}
      role="img"
      aria-label={
        known
          ? `Net margin ${marginPct < 0 ? 'minus ' : ''}${Math.abs(marginPct).toFixed(1)} percent`
          : 'Net margin: to be determined'
      }
    >
      <circle
        cx={size / 2}
        cy={size / 2}
        r={r}
        fill="none"
        stroke="rgba(255,255,255,0.22)"
        strokeWidth={stroke}
        strokeDasharray={known ? undefined : '4 8'}
        strokeLinecap="round"
      />
      {known && (
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeDasharray={`${dash} ${c - dash}`}
          strokeLinecap="round"
          /* negative sweeps the other way: mirror the ring, then start at 12. */
          transform={
            negative
              ? `rotate(-90 ${size / 2} ${size / 2}) scale(1,-1) translate(0,${-size})`
              : `rotate(-90 ${size / 2} ${size / 2})`
          }
        />
      )}
      <text
        x="50%"
        y="50%"
        textAnchor="middle"
        dominantBaseline="central"
        fill="#ffffff"
        fontFamily="'Bricolage Grotesque', system-ui, sans-serif"
        fontWeight="800"
        fontSize={known ? (label.length > 4 ? 21 : 24) : 21}
        letterSpacing="-0.02em"
      >
        {label}
      </text>
    </svg>
  )
}

export default function Hero({ summary, week, marketingView, onMarketingView, filtersActive }) {
  const s = summary
  const result = week.result
  const margin = week.marginPct
  const negative = isKnown(result) && result < 0

  const ringColor = !isKnown(margin)
    ? 'rgba(255,255,255,0.5)'
    : margin < 0
      ? '#F2748F' /* brand rose, lightened just enough to clear contrast on the plum gradient */
      : margin > 25
        ? '#57D6A0'
        : '#EFC069'

  return (
    <header className="hero">
      <div className="hero-inner">
        <p className="hero-eyebrow">Celeste L&apos;Amour · Weekly P&amp;L</p>
        <h1 className="hero-title">
          Week of {s.window.start} → {s.window.end}
        </h1>
        <p className="hero-window">{s.window.timezone} · USD</p>

        <div className="hero-main">
          <div className="hero-figure">
            <p className="hero-figure-label">
              Week result — {negative ? 'LOSS' : 'result'}, {week.view.short} marketing
            </p>
            <p className={`hero-figure-value${negative ? ' is-loss' : ''}`}>{money(result)}</p>
            <p className="hero-figure-note">
              <strong>This is an upper bound, not a final figure.</strong> It charges{' '}
              {money(week.cogs)} of landed COGS on {num(week.leggingUnits)} legging units,{' '}
              {money(week.fees)} of settled processing fees and {money(week.marketing)} of marketing.
              It does <em>not</em> charge outbound shipping on any of the {num(s.orders_total)}{' '}
              orders, nor COGS on the unsourced units. Every excluded item is a cost, so{' '}
              <strong>the real loss is larger than this.</strong>
            </p>
          </div>
          <div className="ring-wrap">
            <MarginRing marginPct={margin} color={ringColor} negative={negative} />
            <p className="ring-caption">Net margin</p>
          </div>
        </div>

        <div className="hero-toggle" role="group" aria-label="Marketing cost treatment">
          <p className="hero-toggle-label">Charge marketing as</p>
          <div className="hero-toggle-row">
            {MARKETING_VIEW_ORDER.map((k) => (
              <button
                key={k}
                type="button"
                className="hero-toggle-btn"
                aria-pressed={marketingView === k}
                onClick={() => onMarketingView(k)}
              >
                {MARKETING_VIEWS[k].label}
              </button>
            ))}
          </div>
          <p className="hero-toggle-note">{week.view.blurb}</p>
        </div>

        <div className="hero-stats">
          <div className="hero-stat">
            <p className="hero-stat-k">Orders</p>
            <p className="hero-stat-v">{num(s.orders_total)}</p>
            <p className="hero-stat-sub">
              {num(s.orders_with_revenue)} revenue · {num(s.orders_zero_revenue_seeding)} gifted at $0
            </p>
          </div>
          <div className="hero-stat">
            <p className="hero-stat-k">Total net revenue</p>
            <p className="hero-stat-v">{money(s.total_net_revenue)}</p>
            <p className="hero-stat-sub">
              excl. {money(s.sales_tax_collected_passthrough)} pass-through tax
            </p>
          </div>
          <div className="hero-stat">
            <p className="hero-stat-k">Landed COGS</p>
            <p className="hero-stat-v is-neg-on-dark">{money(-week.cogs)}</p>
            <p className="hero-stat-sub">
              {num(week.leggingUnits)} legging units priced · {num(week.unsourcedUnits)} units
              unpriced
            </p>
          </div>
          <div className="hero-stat">
            <p className="hero-stat-k">Meta spend</p>
            <p className="hero-stat-v is-neg-on-dark">{money(-s.total_meta_spend)}</p>
            <p className="hero-stat-sub">
              {pct((s.total_meta_spend / s.total_net_revenue) * 100)} of net revenue
            </p>
          </div>
        </div>

        {filtersActive && (
          <p className="hero-figure-note" style={{ marginTop: 16 }}>
            Filters are active. These headline figures stay at full-week scope — see
            “Selection” below for the filtered subtotals.
          </p>
        )}
      </div>
    </header>
  )
}
