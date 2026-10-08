import React from 'react'
import { isKnown, money, signClass } from '../lib/format.js'
import { TbdChip } from './Pill.jsx'

/**
 * One key/value line inside a stacked record card.
 *
 * A null value renders a TBD chip, never a zero and never a blank. A negative
 * value renders in the loss colour with a real minus sign, in every card on the
 * page — the sign is never left to the reader to infer from context.
 */
export function KV({ k, v, total = false, hint }) {
  return (
    <div className={`kv-row${total ? ' total' : ''}`}>
      <span className="k">
        {k}
        {hint && (
          <>
            {' '}
            <span style={{ fontSize: 12 }}>({hint})</span>
          </>
        )}
      </span>
      <span className={`v ${signClass(v)}`}>{isKnown(v) ? money(v) : <TbdChip />}</span>
    </div>
  )
}

export function KVRaw({ k, v, total = false }) {
  return (
    <div className={`kv-row${total ? ' total' : ''}`}>
      <span className="k">{k}</span>
      <span className="v">{v}</span>
    </div>
  )
}
