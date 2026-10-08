import React from 'react'
import Pill from './Pill.jsx'
import { KV, KVRaw } from './Rows.jsx'
import { num, isKnown, pct, money, signClass } from '../lib/format.js'
import { deriveSkuVerdict } from '../lib/verdict.js'

/**
 * One SKU, as a full-width stacked card.
 *
 * The engine emits no per-SKU net profit, so the pill's basis is printed under
 * it. A coloured SKU pill therefore always says which measure it judged — it can
 * never be misread as a net-profit claim the dataset does not support.
 *
 * Asymmetry that matters now that COGS has landed: contribution excludes only
 * COSTS (marketing, outbound shipping), so a NEGATIVE contribution proves the
 * SKU loses money and earns a red pill honestly. A positive one proves nothing
 * and gets the blue "Contribution positive" pill instead of green.
 */
export default function SkuCard({
  sku,
  thresholds,
  unitsInSelection,
  revenueInSelection,
  filtered,
  unallocatedSpend,
}) {
  const verdict = deriveSkuVerdict(sku, thresholds)
  const contribution = isKnown(sku.cogs) ? Math.round((sku.net_product_revenue - sku.cogs) * 100) / 100 : null
  const perUnitRev = sku.units ? sku.net_product_revenue / sku.units : null
  const perUnitCogs = isKnown(sku.cogs) && sku.units ? sku.cogs / sku.units : null

  return (
    <article className="rec">
      <div className="rec-head">
        <div style={{ flex: '1 1 200px' }}>
          <p className="rec-id">{sku.title}</p>
          <p className="rec-meta">
            {sku.product_type} · {num(sku.units)} units across {num(sku.orders)} orders (week)
          </p>
        </div>
        <Pill verdict={verdict} />
      </div>

      <div className="kv">
        <KV k="Gross revenue (week)" v={sku.gross_revenue} />
        <KV k="Net product revenue (week)" v={sku.net_product_revenue} />
        <KV k="COGS (landed)" v={sku.cogs === null ? null : -sku.cogs} />
        <KV k="Product contribution" v={contribution} total />
        <KVRaw
          k="Contribution margin"
          v={
            isKnown(contribution) && sku.net_product_revenue ? (
              <span className={signClass(contribution)}>
                {pct((contribution / sku.net_product_revenue) * 100)}
              </span>
            ) : (
              <span className="tbd-chip">TBD</span>
            )
          }
        />
      </div>

      <div className="kv">
        <KVRaw
          k="Net revenue per unit"
          v={isKnown(perUnitRev) ? money(perUnitRev) : <span className="tbd-chip">TBD</span>}
        />
        <KVRaw
          k="Landed cost per unit (blended across tiers used)"
          v={isKnown(perUnitCogs) ? money(perUnitCogs) : <span className="tbd-chip">TBD</span>}
        />
      </div>

      {isKnown(contribution) && contribution < 0 && (
        <p className="note note-rose">
          <strong>This SKU loses money before marketing even starts.</strong> Landed COGS of{' '}
          {money(sku.cogs)} exceeds the {money(sku.net_product_revenue)} of net product revenue it
          brought in. Marketing and outbound shipping are excluded from this figure and can only
          make it worse, so the red pill above is a floor, not a judgement call.
        </p>
      )}

      {filtered && (
        <div className="kv">
          <KVRaw k="Units in current selection" v={num(unitsInSelection)} />
          <KV k="Net product revenue in selection" v={revenueInSelection} />
        </div>
      )}

      <p className="note">
        No per-SKU net profit exists in the dataset: outbound shipping and marketing cost are
        carried at order level and are not allocable to a SKU here. Marketing cost is deliberately
        not spread — {money(unallocatedSpend)} of the week&apos;s Meta spend is unallocated by
        design. Because contribution excludes both, a positive contribution can never establish that
        this SKU is profitable, so its pill reads <em>Contribution positive</em> rather than green.
      </p>
      <p className="note">
        <strong>Known limit on this SKU&apos;s net revenue.</strong> Order-level discounts are
        allocated pro-rata across every line in the order, but 20 of 36 discount applications this
        week are <code>ENTITLED</code> (restricted to specific products), so some discount may be
        landing on lines the code did not entitle. Order and week totals are unaffected; per-SKU
        splits are. Shopify&apos;s own measured <code>lineItems.discountAllocations</code> would
        settle it and was not requested in the extraction — see D-07 on the workbook&apos;s
        Assumptions sheet.
      </p>
    </article>
  )
}
