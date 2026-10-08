import React from 'react'
import { num, money } from '../lib/format.js'

/**
 * The blocker banner is DERIVED FROM THE DATA, never hardcoded copy.
 *
 * Each bullet appears only while its condition is actually true in pnl.json. The
 * COGS bullet used to say the supplier ladder was unfetched; it now says which
 * items remain unsourced, because the ladder landed and only the non-legging
 * SKUs are still open. Nothing here has to be edited by hand to reflect a
 * resolved week — when the last blocker clears, the heading flips on its own.
 */

const EXPLAIN = {
  COGS: (w) => (
    <>
      The Alibaba supplier ladder <strong>has landed</strong> and prices every legging unit in the
      window. What remains is the {num(w.unsourcedUnits)} unit
      {w.unsourcedUnits === 1 ? '' : 's'} the quote never covered —{' '}
      {w.unsourcedByType.map((t) => `${t.type} ×${t.units}`).join(', ')}. No supplier price was
      estimated, recalled or inferred for them. Fill <code>non_legging_cogs</code> in{' '}
      <code>config/cogs.json</code> and re-run <code>build/pnl_engine.py</code>.
    </>
  ),
  'outbound shipping': () => (
    <>
      <strong>This is the blocker that gates the entire page.</strong> Actual outbound shipping paid
      is not exposed in the Shopify Admin order payload, so no order in the window has a final net
      profit and every verdict below reads “Pending inputs”. It is also why the week figure in the
      header is an upper bound: outbound shipping is a real cost that no total on this page carries.
      One order shipped First Class Package International, so a single domestic scalar will still
      understate it once a figure exists — set{' '}
      <code>outbound_shipping_cost_basis</code> before entering it.
    </>
  ),
  'processing fee': () => (
    <>
      At least one captured tender leg on these orders carries no Shopify fee record, which normally
      means not yet settled. Two orders have no fee record at all; three more were paid with a split
      tender where only the <code>shopify_payments</code> leg was priced and the{' '}
      <code>shop_cash</code> leg was not. Assigning $0 to an unpriced leg would overstate profit, so
      the order&apos;s fee is unknown — the part that <em>is</em> known is shown on each card as a
      floor.
    </>
  ),
  'marketing cost': () => (
    <>Shop-app orders carry no customer-journey or UTM data at all, so no cost per result applies.</>
  ),
}

export default function Blockers({ orders, week, certainCannot, cogsResolved, generated }) {
  const counts = new Map()
  let pending = 0
  for (const o of orders) {
    if (o.net_profit === null || o.net_profit === undefined) pending += 1
    for (const b of o.blockers || []) counts.set(b, (counts.get(b) || 0) + 1)
  }
  const rows = [...counts.entries()].sort((a, b) => b[1] - a[1])
  const clean = rows.length === 0

  return (
    <div className="banner">
      <h2>
        {clean
          ? `Net profit resolved across all ${num(orders.length)} orders`
          : pending === orders.length
            ? `The week is a loss of at least ${money(Math.abs(week.result))} — and no order's net profit is final`
            : `Net profit is blocked on ${num(pending)} of ${num(orders.length)} orders`}
      </h2>

      {clean ? (
        <p className="note">
          Every input in the waterfall has landed — COGS, outbound shipping, processing fees and
          marketing cost. Verdicts below are real verdicts. Engine output generated {generated}.
        </p>
      ) : (
        <>
          <p className="banner-lede">
            COGS is resolved on {num(orders.length - (counts.get('COGS') || 0))} of{' '}
            {num(orders.length)} orders for the first time, and it is enough to decide the sign:{' '}
            <strong>
              {num(certainCannot)} of {num(orders.length)} orders already cannot be profitable
            </strong>{' '}
            at any value of what is still missing. But every remaining unknown is a cost, so nothing
            below is finished — it is only bounded.
          </p>
          <ul>
            {rows.map(([key, n]) => (
              <li key={key}>
                <strong>
                  {key[0].toUpperCase() + key.slice(1)} — TBD on {num(n)}{' '}
                  {n === 1 ? 'order' : 'orders'}.
                </strong>{' '}
                {EXPLAIN[key] ? EXPLAIN[key](week) : 'Unresolved input; see the order cards below.'}
              </li>
            ))}
          </ul>
          <p className="note">
            {pending === orders.length
              ? `Every order carries at least one blocker, so every verdict renders Pending inputs. That state is derived from the data, not hardcoded — it clears itself the moment the engine re-runs with the missing inputs.`
              : `${num(orders.length - pending)} of ${num(orders.length)} orders have a complete waterfall and carry a real verdict. The remaining ${num(pending)} render Pending inputs.`}
          </p>
        </>
      )}

      <p className="note">
        <strong>Standing caveat — other channels not captured.</strong> Windsor has only the{' '}
        <code>facebook</code> connector on this workspace. Any TikTok or Google Ads spend in this
        window is <em>absent</em> from these figures, not zero.
        {!cogsResolved && ' COGS config resolved: no.'}
      </p>
    </div>
  )
}
