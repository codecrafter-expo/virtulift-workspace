import React from 'react'
import { VERDICTS, DEFAULT_THRESHOLDS } from '../lib/verdict.js'

/**
 * The verdict thresholds are React state owned by App, not module constants.
 * Editing either number re-derives every pill on the page on the next render.
 */
export default function Thresholds({ thresholds, onChange, onReset }) {
  const invalid = Number(thresholds.thinAbove) > Number(thresholds.profitableAbove)

  const set = (key) => (e) => {
    const raw = e.target.value
    if (raw === '') {
      onChange({ ...thresholds, [key]: '' })
      return
    }
    const v = Number(raw)
    if (Number.isNaN(v)) return
    onChange({ ...thresholds, [key]: v })
  }

  const commit = (key) => (e) => {
    const v = Number(e.target.value)
    onChange({ ...thresholds, [key]: Number.isNaN(v) ? DEFAULT_THRESHOLDS[key] : v })
  }

  return (
    <div className="card">
      <div className="thresh-grid">
        <div className="thresh-field">
          <label htmlFor="th-profitable">Profitable above</label>
          <div className="thresh-input">
            <input
              id="th-profitable"
              type="number"
              inputMode="decimal"
              step="1"
              value={thresholds.profitableAbove}
              onChange={set('profitableAbove')}
              onBlur={commit('profitableAbove')}
            />
            <span className="unit">%</span>
          </div>
        </div>
        <div className="thresh-field">
          <label htmlFor="th-thin">Thin above</label>
          <div className="thresh-input">
            <input
              id="th-thin"
              type="number"
              inputMode="decimal"
              step="1"
              value={thresholds.thinAbove}
              onChange={set('thinAbove')}
              onBlur={commit('thinAbove')}
            />
            <span className="unit">%</span>
          </div>
        </div>
      </div>

      {invalid && (
        <p className="thresh-warn">
          “Thin above” is higher than “Profitable above”, so nothing can land in the Thin band.
          Pills still derive from these values exactly as entered.
        </p>
      )}

      <div className="thresh-legend">
        <span className="pill" style={{ background: VERDICTS.profitable.bg, color: VERDICTS.profitable.fg }}>
          <span className="dot" style={{ background: VERDICTS.profitable.color }} />
          Profitable &gt; {thresholds.profitableAbove}%
        </span>
        <span className="pill" style={{ background: VERDICTS.thin.bg, color: VERDICTS.thin.fg }}>
          <span className="dot" style={{ background: VERDICTS.thin.color }} />
          Thin {thresholds.thinAbove}–{thresholds.profitableAbove}%
        </span>
        <span className="pill" style={{ background: VERDICTS.unprofitable.bg, color: VERDICTS.unprofitable.fg }}>
          <span className="dot" style={{ background: VERDICTS.unprofitable.color }} />
          Unprofitable &lt; {thresholds.thinAbove}%
        </span>
        <span className="pill" style={{ background: VERDICTS.pending.bg, color: VERDICTS.pending.fg }}>
          <span className="dot" style={{ background: VERDICTS.pending.color }} />
          Pending inputs — no threshold applies
        </span>
      </div>

      <div className="filter-actions">
        <button type="button" className="btn-ghost" onClick={onReset}>
          Reset to spec (25 / 5)
        </button>
      </div>

      <p className="note">
        A row whose net profit is <strong>null</strong> never reaches these thresholds. It renders
        “Pending inputs” regardless of where you set the bands — that is the point of the rule,
        not a side effect of today’s numbers.
      </p>
    </div>
  )
}
