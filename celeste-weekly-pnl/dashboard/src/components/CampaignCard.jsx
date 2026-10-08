import React from 'react'
import { KV, KVRaw } from './Rows.jsx'
import { num, isKnown, money, signClass } from '../lib/format.js'

/** One Meta campaign, as a full-width stacked card. */
export default function CampaignCard({ c, ceiling }) {
  return (
    <article className="rec">
      <div className="rec-head">
        <div style={{ flex: '1 1 200px' }}>
          <p className="rec-id">{c.name}</p>
          <p className="rec-meta">id {c.campaign_id}</p>
        </div>
      </div>

      <div className="kv">
        <KV k="Spend" v={c.spend} />
        <KVRaw k="Impressions" v={num(c.impressions)} />
        <KVRaw k="Clicks" v={num(c.clicks)} />
        <KVRaw k="Meta-reported purchases" v={num(c.meta_purchases)} />
        <KVRaw k="Shopify orders matched by UTM" v={num(c.shopify_matched_orders)} />
        <KVRaw
          k="Cost per result"
          v={isKnown(c.cost_per_result) ? money(c.cost_per_result) : <span className="tbd-chip">n/a</span>}
        />
        <KV k="Shopify-attributed revenue" v={c.shopify_attributed_revenue} />
        {/* REPAIR D12: these threw on a null ROAS, which the engine emits whenever a
            campaign's spend is 0. A null must render TBD, never crash the page. */}
        <KVRaw
          k="ROAS (Shopify orders)"
          v={isKnown(c.roas_shopify) ? `${c.roas_shopify.toFixed(2)}x` : <span className="tbd-chip">TBD</span>}
        />
        <KVRaw
          k="ROAS (Meta-reported)"
          v={
            isKnown(c.roas_meta_reported) ? (
              `${c.roas_meta_reported.toFixed(2)}x`
            ) : (
              <span className="tbd-chip">TBD</span>
            )
          }
        />
        <KVRaw
          k="Cost per MATCHED Shopify order (alternative allocation, not applied)"
          v={
            isKnown(c.cost_per_matched_order) ? (
              money(c.cost_per_matched_order)
            ) : (
              <span className="tbd-chip">n/a</span>
            )
          }
        />
      </div>

      {ceiling && (
        <div className={`ceiling${ceiling.cannotBeProfitable ? ' is-cannot' : ''}`}>
          <div className="ceiling-head">
            <p className="ceiling-k">Campaign ceiling — full spend charged</p>
            <p className={`ceiling-v ${signClass(ceiling.value)}`}>{money(ceiling.value)}</p>
          </div>
          <p className="ceiling-note">
            {money(ceiling.revenue)} net revenue from {num(ceiling.matched)} matched order
            {ceiling.matched === 1 ? '' : 's'} − {money(ceiling.cogs)} landed COGS −{' '}
            {money(ceiling.fees)} processing fees − {money(ceiling.spend)} spend. Charges the
            campaign every dollar it actually spent, not the per-result amount assigned to matched
            orders. {ceiling.heldAtZero.join(', ')} held at $0, so the real figure is at or below
            this.
          </p>
          {ceiling.cannotBeProfitable && (
            <p className="ceiling-verdict">
              <strong>This campaign cannot have paid for itself this week.</strong>
            </p>
          )}
        </div>
      )}

      <div className="kv">
        <KV k="Net profit after COGS (engine field)" v={c.net_profit_after_cogs} total />
        {isKnown(c.cogs_known) && <KV k="COGS of matched orders (engine)" v={c.cogs_known} />}
        {isKnown(c.profit_ceiling_after_cogs) && (
          <KV k="Profit ceiling after COGS (engine)" v={c.profit_ceiling_after_cogs} total />
        )}
      </div>
      {c.net_profit_note && <p className="note">{c.net_profit_note}</p>}
      {isKnown(c.profit_ceiling_after_cogs) && (
        <p className="note">
          The engine&apos;s ceiling charges attributed revenue minus COGS minus full campaign spend.
          The card ceiling above is <strong>stricter</strong>: it also charges the processing fees on
          the matched orders. Both hold outbound shipping at $0, so both are upper bounds.
        </p>
      )}

      {c.cost_per_result_note && <p className="note">{c.cost_per_result_note}</p>}
      <p className="note">
        Cost per result divides spend by <strong>Meta&apos;s</strong> purchase count (
        {num(c.meta_purchases)}), per SPEC 2.2. Dividing the same spend by the{' '}
        {num(c.shopify_matched_orders)} matched Shopify order(s) instead gives{' '}
        {isKnown(c.cost_per_matched_order) ? money(c.cost_per_matched_order) : 'n/a'} — an equally
        defensible allocation that would make several orders materially less profitable. The
        canonical figure is the Meta-count one; the alternative is shown so the choice is visible.
        {isKnown(c.assignment_residual) && Math.abs(c.assignment_residual) > 0 && (
          <>
            {' '}
            Assigned to orders: {money(c.assigned_to_orders)}; residual{' '}
            {money(c.assignment_residual)}
            {c.assignment_residual < 0 ? ' (over-allocated by a rounding cent).' : '.'}
          </>
        )}
      </p>
    </article>
  )
}
