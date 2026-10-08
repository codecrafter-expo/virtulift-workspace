import React from 'react'
import Pill from './Pill.jsx'
import { KV, KVRaw } from './Rows.jsx'
import { money, pct, shortDate, isKnown, num, signClass } from '../lib/format.js'
import { deriveVerdict } from '../lib/verdict.js'

/** One order, as a full-width stacked card. No table, so no horizontal scroll. */
export default function OrderCard({ o, lines, ceiling, thresholds }) {
  const verdict = deriveVerdict(o.net_profit, o.net_margin_pct, o.blockers, thresholds)

  // The landed cost actually applied to this order's legging units, read off the
  // line items the engine priced. Not recomputed, not looked up from a table.
  const legLine = (lines || []).find((l) => isKnown(l.cogs_tier_units))

  return (
    <article className="rec">
      <div className="rec-head">
        <div>
          <p className="rec-id">{o.order}</p>
          <p className="rec-meta">
            {shortDate(o.date)} · {num(o.units_total)} unit{o.units_total === 1 ? '' : 's'} ·{' '}
            {o.financial_status?.toLowerCase()}
          </p>
        </div>
        <Pill verdict={verdict} />
      </div>

      <div className="rec-tags">
        <span className="tag">{o.attribution}</span>
        {o.campaign_name && <span className="tag">{o.campaign_name}</span>}
        {o.utm_medium && <span className="tag">adset: {o.utm_medium}</span>}
        {o.visit_source && <span className="tag">{o.visit_source}</span>}
        {o.legging_units > 0 && legLine && (
          <span className="tag rose">
            {o.legging_units} legging unit{o.legging_units === 1 ? '' : 's'} →{' '}
            {legLine.cogs_tier_units}-unit tier @ {money(legLine.landed_cost_per_unit)}/unit
          </span>
        )}
      </div>

      <div className="kv">
        <KV k="Gross product revenue" v={o.gross_product_revenue} />
        <KV k="Product discounts" v={o.discounts === null ? null : -o.discounts} />
        <KV k="Net product revenue" v={o.net_product_revenue} />
        <KV k="Shipping charged (what the customer actually paid)" v={o.shipping_charged} />
        {o.shipping_discount > 0 && (
          <KV k="  of which shipping discount (not a product discount)" v={-o.shipping_discount} />
        )}
        <KV k="COGS (landed)" v={o.cogs === null ? null : -o.cogs} />
        <KV
          k="Outbound shipping paid"
          v={o.outbound_shipping_cost === null ? null : -o.outbound_shipping_cost}
        />
        <KV k="Processing fee" v={o.processing_fee === null ? null : -o.processing_fee} />
        {o.processing_fee === null && isKnown(o.processing_fee_known_portion) && (
          <KV
            k="  known so far on settled tender legs (floor, not the total)"
            v={-o.processing_fee_known_portion}
          />
        )}
        <KV k="Marketing cost" v={o.marketing_cost === null ? null : -o.marketing_cost} />
        <KV
          k="Contribution before marketing (after COGS, outbound shipping, fees)"
          v={o.contribution_before_marketing}
        />
        <KV k="Net profit" v={o.net_profit} total />
        <KVRaw
          k="Net margin"
          v={isKnown(o.net_margin_pct) ? pct(o.net_margin_pct) : <span className="tbd-chip">TBD</span>}
        />
      </div>

      {/* ---- profit ceiling: the bound the data DOES support ---------------- */}
      <div className={`ceiling${ceiling.cannotBeProfitable ? ' is-cannot' : ''}`}>
        <div className="ceiling-head">
          <p className="ceiling-k">Profit ceiling — best case still available</p>
          <p className={`ceiling-v ${signClass(ceiling.value)}`}>{money(ceiling.value)}</p>
        </div>
        <p className="ceiling-note">
          {ceiling.exact ? (
            <>Every input on this order is known, so this is the exact figure.</>
          ) : (
            <>
              Computed with {ceiling.heldAtZero.join(', ')} held at $0 — each one&apos;s most
              favourable possible value. Real net profit is at or below this, never above.
            </>
          )}
        </p>
        {ceiling.cannotBeProfitable ? (
          <p className="ceiling-verdict">
            <strong>This order cannot be profitable.</strong> Revenue minus the costs already known
            is {money(ceiling.value)} before a dollar of outbound shipping. No value of the missing
            inputs can rescue it — they are all costs.
          </p>
        ) : (
          <p className="ceiling-note">
            A ceiling above $0 is <strong>not</strong> a forecast and not a verdict. It is only what
            is still on the table; the order can still land anywhere at or below it.
          </p>
        )}
      </div>

      <div className="kv">
        <KVRaw
          k="Sales tax collected (pass-through liability, not revenue)"
          v={money(o.sales_tax_collected)}
        />
        <KVRaw k="Total charged to customer" v={money(o.order_total_charged)} />
        {isKnown(o.marketing_pct_of_net_rev) && (
          <KVRaw k="Marketing as % of net revenue" v={pct(o.marketing_pct_of_net_rev)} />
        )}
        <KVRaw k="Refunds" v={money(o.refunded)} />
      </div>

      {o.attribution === 'Seeding/Gifted' && (
        <p className="note note-rose">
          <strong>Gifted — $0 revenue against real COGS.</strong> {money(ceiling.cogs)} of goods
          left the building against nothing coming back. This is not a break-even order; it is a
          pure cost that the week has to carry.
        </p>
      )}

      {o.cogs_tbd && o.cogs_tbd_items?.length > 0 && (
        <p className="note">
          <strong>
            COGS TBD on {o.cogs_tbd_items.length} line{o.cogs_tbd_items.length === 1 ? '' : 's'}:
          </strong>{' '}
          {[...new Set(o.cogs_tbd_items)].join(' · ')}. The order-level COGS above is therefore TBD;
          the ceiling charges only the {money(ceiling.cogs)} that is priced.
        </p>
      )}
      {o.processing_fee_note && <p className="note">Processing fee: {o.processing_fee_note}</p>}
      {o.marketing_note && <p className="note">Marketing: {o.marketing_note}</p>}
      {o.marketing_cost === 0 && o.marketing_cost_basis === 'rule' && (
        <p className="note">
          <strong>This $0.00 marketing cost is a rule, not a measurement.</strong> It is the single
          assumption every non-negative figure on this card rests on.
        </p>
      )}
      <p className="note">
        Outbound shipping is applied on a{' '}
        <strong>{o.outbound_shipping_basis === 'per_order' ? 'per-order' : 'per-physical-unit'}</strong>{' '}
        basis ({num(o.units_physical)} physical unit{o.units_physical === 1 ? '' : 's'} on this
        order) — but the figure itself is still TBD, so nothing on this card carries it.
      </p>
    </article>
  )
}
