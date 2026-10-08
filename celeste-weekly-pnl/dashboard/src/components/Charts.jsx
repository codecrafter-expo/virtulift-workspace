import React, { useEffect, useState } from 'react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  Cell,
  PieChart,
  Pie,
  Label,
} from 'recharts'
import { money, moneyAxis, num, isKnown, pct } from '../lib/format.js'
import { CERTAINTY, CERTAINTY_ORDER } from '../lib/week.js'

const POS = '#6D4AA8'
const POS_TOP = '#4E2A6E'
const NEG = '#E0567A'
const NEG_TOP = '#C0392B'
const INCOMPLETE = '#B9AFC9'
const GRID = '#E7E1F0'
const AXIS_INK = '#6E6480'

function usePrefersReducedMotion() {
  const [reduced, setReduced] = useState(false)
  useEffect(() => {
    try {
      const mq = window.matchMedia('(prefers-reduced-motion: reduce)')
      setReduced(mq.matches)
      const on = (e) => setReduced(e.matches)
      mq.addEventListener ? mq.addEventListener('change', on) : mq.addListener(on)
      return () => {
        mq.removeEventListener ? mq.removeEventListener('change', on) : mq.removeListener(on)
      }
    } catch {
      return undefined
    }
  }, [])
  return reduced
}

/** Narrow phones get shorter category labels so the plot area never collapses. */
function useNarrow() {
  const [narrow, setNarrow] = useState(false)
  useEffect(() => {
    try {
      const mq = window.matchMedia('(max-width: 400px)')
      setNarrow(mq.matches)
      const on = (e) => setNarrow(e.matches)
      mq.addEventListener ? mq.addEventListener('change', on) : mq.addListener(on)
      return () => {
        mq.removeEventListener ? mq.removeEventListener('change', on) : mq.removeListener(on)
      }
    } catch {
      return undefined
    }
  }, [])
  return narrow
}

/**
 * Symmetric-aware numeric domain that ALWAYS contains zero.
 *
 * Recharts will happily draw a chart whose axis starts at the data minimum. On
 * a dataset that is mostly losses that hides the zero line, and a bar reading
 * -$89.65 then looks like any other bar. Forcing 0 into the domain is what makes
 * a negative bar legible AS a negative bar.
 */
function niceStep(span, target) {
  const raw = span / Math.max(1, target)
  const mag = Math.pow(10, Math.floor(Math.log10(raw)))
  const norm = raw / mag
  return (norm >= 5 ? 10 : norm >= 2.5 ? 5 : norm >= 1.2 ? 2 : 1) * mag
}

/**
 * Ticks on a round step, so ZERO always lands on a tick.
 *
 * Recharts' automatic ticks divide the padded domain evenly, which on a
 * mixed-sign dataset produced −$102 / −$57 / −$12 / $33 / $72 — an axis with no
 * tick at zero, on a chart whose entire point is which side of zero a bar falls.
 * Every step below is a multiple of 1/2/5×10ⁿ, and 0 is a multiple of all of
 * them, so the zero tick is guaranteed.
 */
function zeroAxis(values, target = 5, padFrac = 0.08) {
  const nums = values.filter((v) => typeof v === 'number' && Number.isFinite(v))
  const lo = Math.min(0, ...nums)
  const hi = Math.max(0, ...nums)
  const span = hi - lo || 1
  // The domain hugs the data (with a little breathing room) rather than snapping
  // out to whole steps - snapping to [-100, 100] for a -89.65..60.12 dataset
  // shrank every bar to a sliver for no gain.
  const dLo = lo - (lo < 0 ? span * padFrac : 0)
  const dHi = hi + (hi > 0 ? span * padFrac : 0)
  const step = niceStep(dHi - dLo, target)
  const ticks = []
  for (let t = Math.ceil(dLo / step) * step; t <= dHi + step / 1000; t += step) {
    ticks.push(Math.round(t * 100) / 100)
  }
  // 0 is a multiple of every step on the 1/2/5x10^n ladder and always lies inside
  // [dLo, dHi], so the zero tick is present by construction. Asserted anyway:
  // an axis without a zero tick is the one failure this whole helper exists to
  // prevent, and a silent regression here would be invisible.
  if (!ticks.some((t) => Math.abs(t) < step / 1000)) ticks.push(0)
  return { domain: [dLo, dHi], ticks: ticks.sort((a, b) => a - b) }
}

/**
 * Category tick that wraps onto up to two lines instead of being cut off with an
 * ellipsis. A truncated "Seeding/Gi…" or "L'Amour Ul…" is not a label. Anything
 * that still will not fit is resolved by the full text key printed under the
 * chart, which doubles as the chart's text alternative.
 */
function WrapTick({ x, y, payload, chars = 13, lines = 2 }) {
  const words = String(payload?.value ?? '').split(/\s+/)
  const rows = []
  let cur = ''
  for (const w of words) {
    if (!cur) cur = w
    else if ((cur + ' ' + w).length <= chars) cur += ' ' + w
    else {
      rows.push(cur)
      cur = w
    }
    if (rows.length === lines) break
  }
  if (rows.length < lines && cur) rows.push(cur)
  const shown = rows.slice(0, lines).map((t, i) => {
    const last = i === lines - 1
    const more = rows.length > lines || (last && words.join(' ').length > rows.join(' ').length)
    const clipped = t.length > chars + 2 ? `${t.slice(0, chars + 1)}…` : t
    return more && last ? `${clipped}…` : clipped
  })
  const dy = shown.length > 1 ? -4 : 4
  return (
    <g transform={`translate(${x},${y})`}>
      {shown.map((t, i) => (
        <text
          key={i}
          x={-6}
          y={dy + i * 13}
          textAnchor="end"
          fill="#241430"
          fontSize={12}
          fontFamily="Inter, system-ui, sans-serif"
        >
          {t}
        </text>
      ))}
    </g>
  )
}

/* ==========================================================================
   1. Contribution by SKU
   ========================================================================== */

/**
 * Product contribution = net product revenue − landed COGS.
 *
 * It is NOT net profit: outbound shipping and marketing sit at order level and
 * are not allocable to a SKU. Because both are costs, contribution is an UPPER
 * BOUND on what a SKU contributes — a negative bar is therefore certain, while a
 * positive bar proves nothing. The card says exactly that, and the axis is
 * labelled with the measure actually plotted, never with "net profit".
 *
 * Lines whose COGS is unsourced are EXCLUDED and named underneath. They are not
 * plotted at revenue, because a revenue bar sitting on a contribution axis would
 * read as an enormously profitable SKU.
 */
export function buildSkuContribution(lines) {
  const byTitle = new Map()
  const excluded = new Map()
  for (const l of lines) {
    if (!isKnown(l.cogs_total)) {
      const cur = excluded.get(l.title) || { title: l.title, units: 0, type: l.product_type }
      cur.units += l.qty || 0
      excluded.set(l.title, cur)
      continue
    }
    const cur = byTitle.get(l.title) || {
      name: l.title,
      type: l.product_type,
      value: 0,
      revenue: 0,
      cogs: 0,
      units: 0,
    }
    cur.revenue += l.net_product_revenue || 0
    cur.cogs += l.cogs_total || 0
    cur.value += (l.net_product_revenue || 0) - (l.cogs_total || 0)
    cur.units += l.qty || 0
    byTitle.set(l.title, cur)
  }
  const data = [...byTitle.values()]
    .map((r) => ({
      ...r,
      value: Math.round(r.value * 100) / 100,
      revenue: Math.round(r.revenue * 100) / 100,
      cogs: Math.round(r.cogs * 100) / 100,
    }))
    .sort((a, b) => a.value - b.value)
  return { data, excluded: [...excluded.values()] }
}

function ContribTip({ active, payload }) {
  if (!active || !payload?.length) return null
  const d = payload[0].payload
  const marginPct = d.revenue ? (d.value / d.revenue) * 100 : null
  return (
    <div className="tooltip">
      <p className="t-name">{d.name}</p>
      <p className={`t-val${d.value < 0 ? ' is-neg' : ''}`}>{money(d.value)}</p>
      <p className="t-sub">
        {money(d.revenue)} net revenue − {money(d.cogs)} landed COGS ·{' '}
        {num(d.units)} unit{d.units === 1 ? '' : 's'}
        {isKnown(marginPct) ? ` · ${pct(marginPct, 0)} contribution margin` : ''}
      </p>
    </div>
  )
}

export function SkuContributionChart({ lines }) {
  const reduced = usePrefersReducedMotion()
  const narrow = useNarrow()
  const { data, excluded } = buildSkuContribution(lines)
  const height = Math.max(180, data.length * 48 + 62)
  const { domain, ticks } = zeroAxis(data.map((d) => d.value), narrow ? 4 : 5)
  const worst = data.length ? data[0].value : null
  const labelW = narrow ? 92 : 112
  const labelChars = narrow ? 12 : 15

  return (
    <div className="card chart-card">
      <div className="chart-head">
        <h3 className="chart-title">Product contribution by SKU</h3>
        <p className="chart-measure">
          Plotting: net product revenue − landed COGS. This is not net profit.
        </p>
        <p className="chart-sub">
          Outbound shipping and marketing sit at order level and are not allocable to a SKU. Both
          are costs, so a bar below zero is <strong>certain</strong>; a bar above zero proves
          nothing on its own.
        </p>
        <p className="chart-sub">Reacts to the filters above — selected orders only.</p>
      </div>

      <div className="chart-body">
        {data.length === 0 ? (
          <p className="chart-empty">No priced line items in the current selection.</p>
        ) : (
          <ResponsiveContainer width="100%" height={height}>
            <BarChart data={data} layout="vertical" margin={{ top: 4, right: 14, bottom: 6, left: 2 }}>
              <CartesianGrid horizontal={false} stroke={GRID} />
              <XAxis
                type="number"
                domain={domain}
                ticks={ticks}
                tick={{ fill: AXIS_INK, fontSize: 12 }}
                tickFormatter={moneyAxis}
                stroke={GRID}
              />
              <YAxis
                type="category"
                dataKey="name"
                width={labelW}
                tick={<WrapTick chars={labelChars} />}
                stroke={GRID}
                interval={0}
              />
              <ReferenceLine x={0} stroke="#241430" strokeWidth={1.5} />
              <Tooltip cursor={{ fill: 'rgba(109,74,168,0.07)' }} content={<ContribTip />} />
              <Bar dataKey="value" radius={3} isAnimationActive={!reduced} maxBarSize={22}>
                {data.map((d) => (
                  <Cell
                    key={d.name}
                    fill={d.value < 0 ? (d.value === worst ? NEG_TOP : NEG) : POS}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>

      {data.length > 0 && (
        <p className="chart-axis-label">
          Horizontal axis: product contribution in USD. The heavy vertical rule is $0.
        </p>
      )}

      {data.length > 0 && (
        <ul className="chart-key">
          {data.map((d) => (
            <li key={d.name}>
              <span className="chart-key-name">{d.name}</span>
              <span className={`chart-key-val ${d.value < 0 ? 'is-neg' : ''}`}>{money(d.value)}</span>
              <span className="chart-key-sub">
                {d.type} · {num(d.units)} unit{d.units === 1 ? '' : 's'} · {money(d.revenue)} net
                revenue − {money(d.cogs)} landed COGS
              </span>
            </li>
          ))}
        </ul>
      )}

      {excluded.length > 0 && (
        <p className="note">
          <strong>
            Not plotted — {excluded.reduce((a, e) => a + e.units, 0)} unit
            {excluded.reduce((a, e) => a + e.units, 0) === 1 ? '' : 's'} with no landed cost:
          </strong>{' '}
          {excluded.map((e) => `${e.title} (${e.type}, ×${e.units})`).join(' · ')}. The Alibaba quote
          prices the legging only. Plotting them at revenue would put a revenue bar on a
          contribution axis and read as an enormously profitable SKU, so they are named here
          instead of drawn.
        </p>
      )}
    </div>
  )
}

/* ==========================================================================
   2. Profit ceiling by channel
   ========================================================================== */

function ChannelTip({ active, payload }) {
  if (!active || !payload?.length) return null
  const d = payload[0].payload
  return (
    <div className="tooltip">
      <p className="t-name">{d.channel}</p>
      <p className={`t-val${d.ceiling < 0 ? ' is-neg' : ''}`}>{money(d.ceiling)}</p>
      <p className="t-sub">
        {money(d.revenue)} net revenue − {money(d.cogs)} COGS − {money(d.fees)} fees −{' '}
        {money(d.marketing)} marketing · {num(d.orders)} order{d.orders === 1 ? '' : 's'},{' '}
        {num(d.units)} units
      </p>
      <p className="t-sub">
        {d.costCoveragePct}% of this channel&apos;s cost inputs are measured
        {d.tbdKinds.length ? ` — missing ${d.tbdKinds.join(', ')}` : ''}
      </p>
    </div>
  )
}

export function ChannelCeilingChart({ channels }) {
  const reduced = usePrefersReducedMotion()
  const narrow = useNarrow()
  const data = channels
  const { domain, ticks } = zeroAxis(data.map((d) => d.ceiling), narrow ? 4 : 5)
  const height = Math.max(170, data.length * 50 + 62)
  const unmeasured = data.filter((d) => d.mostlyUnmeasured)

  return (
    <div className="card chart-card">
      <div className="chart-head">
        <h3 className="chart-title">Profit ceiling by channel</h3>
        <p className="chart-measure">
          Plotting: net revenue − COGS − fees − marketing, every unknown held at $0
        </p>
        <p className="chart-sub">
          The best case each channel could still turn out to have. Real results are at or below
          these bars, never above — outbound shipping alone will push every one of them further
          down.
        </p>
        <p className="chart-sub">Reacts to the filters above — selected orders only.</p>
      </div>

      <div className="chart-body">
        {data.length === 0 ? (
          <p className="chart-empty">No orders in the current selection.</p>
        ) : (
          <ResponsiveContainer width="100%" height={height}>
            <BarChart data={data} layout="vertical" margin={{ top: 4, right: 14, bottom: 6, left: 2 }}>
              <CartesianGrid horizontal={false} stroke={GRID} />
              <XAxis
                type="number"
                domain={domain}
                ticks={ticks}
                tick={{ fill: AXIS_INK, fontSize: 12 }}
                tickFormatter={moneyAxis}
                stroke={GRID}
              />
              <YAxis
                type="category"
                dataKey="channel"
                /* "Seeding/Gifted" is a single unbreakable token ~88px wide at
                   12px, so the gutter has to clear it outright - WrapTick can
                   only wrap on spaces. */
                width={narrow ? 104 : 116}
                tick={<WrapTick chars={narrow ? 14 : 16} />}
                stroke={GRID}
                interval={0}
              />
              <ReferenceLine x={0} stroke="#241430" strokeWidth={1.5} />
              <Tooltip cursor={{ fill: 'rgba(109,74,168,0.07)' }} content={<ChannelTip />} />
              <Bar dataKey="ceiling" radius={3} isAnimationActive={!reduced} maxBarSize={26}>
                {data.map((d) => (
                  <Cell
                    key={d.channel}
                    fill={d.mostlyUnmeasured ? INCOMPLETE : d.ceiling < 0 ? NEG_TOP : POS_TOP}
                    stroke={d.mostlyUnmeasured ? '#8E86A0' : undefined}
                    strokeDasharray={d.mostlyUnmeasured ? '4 3' : undefined}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>

      {data.length > 0 && (
        <p className="chart-axis-label">
          Horizontal axis: profit ceiling in USD. The heavy vertical rule is $0.
        </p>
      )}

      <ul className="chart-key">
        {data.map((d) => (
          <li key={d.channel}>
            <span className="chart-key-name">{d.channel}</span>
            <span className={`chart-key-val ${d.ceiling < 0 ? 'is-neg' : ''}`}>
              {money(d.ceiling)}
            </span>
            <span className="chart-key-sub">
              {num(d.orders)} order{d.orders === 1 ? '' : 's'} · {money(d.revenue)} net revenue −{' '}
              {money(d.cogs)} COGS − {money(d.fees)} fees − {money(d.marketing)} marketing ·{' '}
              <strong>{d.costCoveragePct}% of cost inputs measured</strong>
              {d.tbdKinds.length ? ` (missing ${d.tbdKinds.join(', ')})` : ''}
            </span>
          </li>
        ))}
      </ul>

      <p className="note">
        <strong>Outbound shipping is missing on every order in every channel</strong>, so it is
        excluded from the coverage figures above rather than scoring all four bars identically. It
        will push all four bars down once it lands.
      </p>
      {unmeasured.length > 0 && (
        <p className="note note-rose">
          <strong>Dashed grey bars are unmeasured, not neutral.</strong> A bar is drawn dashed when
          under 80% of that channel&apos;s cost inputs (COGS, processing fee, marketing, per order)
          are actually measured.{' '}
          {unmeasured
            .map(
              (d) =>
                `${d.channel} sits at ${d.costCoveragePct}% — missing ${d.tbdKinds.join(', ')}`
            )
            .join('; ')}
          . A channel whose costs were never measured will always plot high; that is the shape of
          missing data, not of a profitable channel.
        </p>
      )}
    </div>
  )
}

/* ==========================================================================
   3. Outcome certainty
   ========================================================================== */

function CertaintyTip({ active, payload, total }) {
  if (!active || !payload?.length) return null
  const d = payload[0].payload
  return (
    <div className="tooltip">
      <p className="t-name">{d.name}</p>
      <p className="t-val">
        {num(d.value)} order{d.value === 1 ? '' : 's'}
      </p>
      <p className="t-sub">{total ? `${((d.value / total) * 100).toFixed(0)}% of selection` : ''}</p>
    </div>
  )
}

/**
 * Every order on this page still renders "Pending inputs" — net profit is null
 * on all 45 because outbound shipping is unresolved. A pie of that would be a
 * single dead slice. This splits the same rows by what the data ALREADY
 * entails: whether the profit ceiling has already crossed zero.
 */
export function CertaintyChart({ mix }) {
  const reduced = usePrefersReducedMotion()
  const data = mix.filter((m) => m.value > 0)
  const total = data.reduce((a, b) => a + b.value, 0)
  const cannot = mix.find((m) => m.key === 'cannot')?.value || 0

  return (
    <div className="card chart-card">
      <div className="chart-head">
        <h3 className="chart-title">Outcome certainty</h3>
        <p className="chart-measure">
          Not a verdict — every order below still reads “Pending inputs”
        </p>
        <p className="chart-sub">
          Orders whose profit ceiling has already crossed zero cannot be profitable at any value of
          the missing inputs. The rest are simply still open; that is not a prediction that they are
          fine.
        </p>
      </div>

      <div className="chart-body">
        {total === 0 ? (
          <p className="chart-empty">No orders in the current selection.</p>
        ) : (
          <>
            <ResponsiveContainer width="100%" height={222}>
              <PieChart>
                <Pie
                  data={data}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={52}
                  outerRadius={86}
                  paddingAngle={data.length > 1 ? 2 : 0}
                  stroke="#fff"
                  strokeWidth={data.length > 1 ? 2 : 0}
                  isAnimationActive={!reduced}
                >
                  {data.map((d) => (
                    <Cell key={d.key} fill={d.color} />
                  ))}
                  {/* The centre of a 52px-radius hole fits a number and one short
                      word, nothing more. The sentence lives under the chart. */}
                  <Label
                    value={`${cannot} / ${total}`}
                    position="center"
                    dy={-7}
                    style={{
                      fill: cannot > 0 ? NEG_TOP : '#2D1B3D',
                      fontSize: 26,
                      fontWeight: 800,
                      fontFamily: "'Bricolage Grotesque', system-ui, sans-serif",
                    }}
                  />
                  <Label
                    value="orders"
                    position="center"
                    dy={16}
                    style={{ fill: AXIS_INK, fontSize: 12, fontWeight: 600 }}
                  />
                </Pie>
                <Tooltip content={<CertaintyTip total={total} />} />
              </PieChart>
            </ResponsiveContainer>
            <div className="legend">
              {data.map((d) => (
                <span className="legend-item" key={d.key}>
                  <span className="legend-swatch" style={{ background: d.color }} />
                  {d.name} · {num(d.value)}
                </span>
              ))}
            </div>
            <p className="note">
              <strong>
                {num(cannot)} of {num(total)} orders in this selection cannot be profitable
              </strong>{' '}
              — their profit ceiling is already at or below $0, so no value of outbound shipping,
              unsourced COGS, an unsettled fee leg or an unknown marketing cost can turn them
              around. The remaining {num(total - cannot)} are still open, which is a statement about
              what is unknown, not a claim that they are healthy.
            </p>
          </>
        )}
      </div>
    </div>
  )
}

export { CERTAINTY, CERTAINTY_ORDER }
