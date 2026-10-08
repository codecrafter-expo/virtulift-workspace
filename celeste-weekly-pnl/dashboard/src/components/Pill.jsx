import React from 'react'

/**
 * Verdict pill. The colour and label come entirely from the verdict object
 * produced by lib/verdict.js, which refuses to emit a colour verdict for a
 * null net profit. Nothing here can promote a pending row to green.
 */
export default function Pill({ verdict, showBlockers = true }) {
  const blockers = Array.isArray(verdict.blockers) ? verdict.blockers : []
  const pending = verdict.key === 'pending'
  return (
    <div>
      <span
        className="pill"
        style={{ background: verdict.bg, color: verdict.fg }}
        title={pending && blockers.length ? `Blocked on: ${blockers.join(', ')}` : verdict.label}
      >
        <span className="dot" style={{ background: verdict.color }} aria-hidden="true" />
        {verdict.label}
      </span>
      {pending && showBlockers && blockers.length > 0 && (
        <p className="pill-blockers">Blocked on: {blockers.join(' · ')}</p>
      )}
      {!pending && verdict.basis && <p className="pill-basis">Basis: {verdict.basis}</p>}
    </div>
  )
}

export function TbdChip({ children = 'TBD' }) {
  return <span className="tbd-chip">{children}</span>
}
