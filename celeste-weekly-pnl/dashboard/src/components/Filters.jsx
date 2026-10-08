import React from 'react'
import { storageKind } from '../lib/storage.js'

/**
 * Filter chips. Every group is a wrapping chip row - there is no horizontally
 * scrolling filter strip anywhere in this app. Each chip is a >=44px tap target.
 * Empty selection in a group means "all" for that group.
 */
export default function Filters({ groups, selected, onToggle, onClear, activeCount }) {
  return (
    <div className="card">
      {groups.map((g) => (
        <div className="filter-group" key={g.key}>
          <p className="filter-label" id={`flt-${g.key}`}>
            {g.label}
          </p>
          <div className="chip-row" role="group" aria-labelledby={`flt-${g.key}`}>
            {g.options.map((opt) => {
              const on = (selected[g.key] || []).includes(opt.value)
              return (
                <button
                  key={String(opt.value)}
                  type="button"
                  className="chip"
                  aria-pressed={on}
                  title={opt.full || opt.label}
                  onClick={() => onToggle(g.key, opt.value)}
                >
                  {opt.swatch && (
                    <span
                      className="dot"
                      style={{ background: opt.swatch, width: 9, height: 9, borderRadius: '50%' }}
                      aria-hidden="true"
                    />
                  )}
                  <span>{opt.label}</span>
                  <span className="chip-n">{opt.count}</span>
                </button>
              )
            })}
          </div>
        </div>
      ))}

      <div className="filter-actions">
        <button type="button" className="btn-ghost" onClick={onClear} disabled={activeCount === 0}>
          Clear all filters
        </button>
        <span className="persist-note">
          {activeCount === 0
            ? 'No filters applied'
            : `${activeCount} filter${activeCount === 1 ? '' : 's'} applied`}
          {storageKind() === 'window.storage'
            ? ' · saved to window.storage — survives a reload'
            : ' · held in memory only — window.storage is unavailable or failing, so this will NOT survive a reload'}
        </span>
      </div>
    </div>
  )
}
