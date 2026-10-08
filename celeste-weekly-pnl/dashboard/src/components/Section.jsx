import React, { useId } from 'react'

/** Collapsible section. The header is a >=44px tap target and a real button. */
export default function Section({ title, count, sub, open, onToggle, children }) {
  const id = useId()
  return (
    <section className="section">
      <button
        type="button"
        className="section-head"
        aria-expanded={open}
        aria-controls={id}
        onClick={onToggle}
      >
        <span>
          <span className="section-title">{title}</span>
          {count !== undefined && count !== null && (
            <span className="section-count">{count}</span>
          )}
        </span>
        <span className={`chevron${open ? ' open' : ''}`} aria-hidden="true">
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
            <path
              d="M3 5l4 4 4-4"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </span>
      </button>
      {open && (
        <div id={id}>
          {sub && <p className="section-sub">{sub}</p>}
          {children}
        </div>
      )}
    </section>
  )
}
