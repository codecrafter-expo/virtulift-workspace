/**
 * Formatting helpers.
 *
 * HARD RULE: a null is a TBD, never a zero. Every formatter here returns the
 * TBD marker for null/undefined/NaN rather than silently printing 0.
 */
export const TBD = 'TBD'

export function isKnown(v) {
  return v !== null && v !== undefined && !(typeof v === 'number' && Number.isNaN(v))
}

const usd = new Intl.NumberFormat('en-US', {
  style: 'currency',
  currency: 'USD',
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
})

/**
 * Currency. Negatives keep an explicit leading minus and are NEVER rendered in
 * parentheses or with the sign stripped: the week is a loss and the sign is the
 * most load-bearing character on the page.
 *
 * Intl's en-US currency format already emits "-$317.79"; the U+2212 swap below
 * is purely visual - a real minus sign reads at a glance where a hyphen can be
 * mistaken for a dash at small sizes. It is applied to the leading sign only.
 */
export function money(v) {
  if (!isKnown(v)) return TBD
  const s = usd.format(v)
  return s.startsWith('-') ? `−${s.slice(1)}` : s
}

/** True for a real number strictly below zero. Used to drive the loss styling. */
export function isNegative(v) {
  return isKnown(v) && typeof v === 'number' && v < 0
}

/**
 * Class name for a money figure, so a loss is red and legible everywhere it
 * appears rather than only in the hero.
 */
export function signClass(v, { onLight = true } = {}) {
  if (!isKnown(v)) return ''
  if (v < 0) return onLight ? 'is-neg' : 'is-neg-on-dark'
  return ''
}

/** Signed, for deltas where "+" carries meaning. */
export function signedMoney(v) {
  if (!isKnown(v)) return TBD
  return v > 0 ? `+${money(v)}` : money(v)
}

export function moneyCompact(v) {
  if (!isKnown(v)) return TBD
  const abs = Math.abs(v)
  if (abs >= 1000) return `${v < 0 ? '−' : ''}$${(abs / 1000).toFixed(abs >= 10000 ? 0 : 2)}k`
  return money(v)
}

/** Axis-tick currency. Compact, signed, and never drops a minus. */
export function moneyAxis(v) {
  if (!isKnown(v)) return ''
  const abs = Math.abs(v)
  const sign = v < 0 ? '−' : ''
  if (abs >= 1000) return `${sign}$${(abs / 1000).toFixed(1)}k`
  return `${sign}$${Math.round(abs)}`
}

export function pct(v, digits = 1) {
  if (!isKnown(v)) return TBD
  const s = v.toFixed(digits)
  return `${s.startsWith('-') ? `−${s.slice(1)}` : s}%`
}

export function num(v) {
  if (!isKnown(v)) return TBD
  return new Intl.NumberFormat('en-US').format(v)
}

export function shortDate(iso) {
  if (!iso) return TBD
  // iso is a plain YYYY-MM-DD store-local date; parse as parts so no tz shift occurs.
  const [y, m, d] = String(iso).split('-').map(Number)
  if (!y || !m || !d) return String(iso)
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
  return `${months[m - 1]} ${d}`
}

/** Sum a numeric field, skipping nulls. Returns {value, known, skipped}. */
export function sumKnown(rows, field) {
  let value = 0
  let known = 0
  let skipped = 0
  for (const r of rows) {
    const v = typeof field === 'function' ? field(r) : r[field]
    if (isKnown(v)) {
      value += v
      known += 1
    } else {
      skipped += 1
    }
  }
  return { value: Math.round(value * 100) / 100, known, skipped }
}

/** Truncate for chart axis ticks; full text stays in the tooltip. */
export function clip(s, n = 18) {
  const t = String(s ?? '')
  return t.length > n ? `${t.slice(0, n - 1)}\u2026` : t
}
