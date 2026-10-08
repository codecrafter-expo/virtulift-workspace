# -*- coding: utf-8 -*-
"""Celeste weekly P&L engine. Reads orders + meta + cogs config -> data/pnl.json.

Never invents a number: anything unknown is emitted as None and surfaces as TBD.

Repair pass 2026-08-30 (three independent verifier audits). See REPAIRS below.
"""
import json, os, collections
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(*a): return os.path.join(ROOT, *a)

orders = json.load(open(P('data', 'orders_all.json'), encoding='utf-8'))
meta   = json.load(open(P('data', 'meta.json'), encoding='utf-8'))
cogs   = json.load(open(P('config', 'cogs.json'), encoding='utf-8'))
rates  = json.load(open(P('config', 'payment_rates.json'), encoding='utf-8'))

A = "120249315035630073"
B = "120249400824310073"
C = "120249500843860073"

# ---------------------------------------------------------------- attribution
# Shopify utm_campaign strings do NOT byte-match Meta campaign names.
# Mapping is evidence-based; see SPEC.md 2.1 for the full justification.
# The discriminating payload is the parenthetical interest tail, which is unique
# per campaign; the floating "(Img)" / "Bronny Method" tokens are swapped, not stale.
UTM_TO_CAMPAIGN = {
    "Creative Testing (Img) | 5 Interest (Lulu/Broad/Fabeletics/Spanx/Yoga)": B,
    "Creative Testing - Bronny Method (ABO| 1 Adset | TOF UGC Winners)": C,
    # Third string observed in the window; its tail matches ...630073's adset roster.
    "Creative Testing | 5 Interest (Lulu/Legging/Spanx/Tights/Yoga": A,
}
SEEDING_APP = "274629623809"   # zero-revenue gifted / seeding channel
SHOP_APP    = "3890849"        # Shop app; carries no customer-journey data


class MissingMoneyField(Exception):
    """A money node the engine requires was absent. Never silently $0.00."""


def money(x, *path, **kw):
    """Read a nested money amount.

    REPAIR D13: this used to be `float(x or 0.0)`, which turned any absent field
    into a $0.00 revenue or cost with no blocker raised. It now returns None for a
    genuinely absent node, and raises unless the caller explicitly opted out with
    required=False. Absence must always be a decision, never a default.
    """
    required = kw.pop('required', True)
    node = x
    for k in path:
        if not isinstance(node, dict):
            node = None
            break
        node = node.get(k)
    if node is None:
        if required:
            raise MissingMoneyField('missing money field: %s' % '.'.join(path))
        return None
    return float(node)


def r2(x):
    return None if x is None else round(x + 0.0, 2)


# --------------------------------------------------------------- fee model
# FEE PASS 2026-08-30, operator-authorized. Doctrine:
#   * A leg WITH a Shopify fee record uses the ACTUAL fee. The model never
#     overrides a measurement.
#   * A captured leg WITHOUT a fee record gets a MODELED fee =
#     ROUND(rate x amount, 2) + flat, family per config/payment_rates.json
#     modeled_leg_policy (STANDARD domestic for unpriced card AND shop_cash legs),
#     era rate chosen by the leg's processedAt against the derived cutoff.
#     Every modeled figure is an ESTIMATE and is flagged as such downstream.
#   * The operator explicitly authorized modeling fees from the rate card, which
#     supersedes the original never-estimate rule FOR FEES ONLY (Assumptions F-01).
# The rounding ROUND(rate*amount,2)+flat reproduces Shopify's own recorded fees to
# the cent on 35 of 36 priced legs (the exception is #1062's international leg,
# whose recorded fee exceeds rate x amount - measured, kept as-is).
OBSERVED = rates['observed_in_window']
MODEL_FAMILY = 'domestic_card_not_present'   # standard family per modeled_leg_policy

# Derive the rate-era cutoff FROM the data, then assert it matches the config so
# the recorded value can never silently drift from what the transactions show.
_last_29, _first_25 = None, None
for _o in orders:
    for _t in _o.get('transactions') or []:
        if _t.get('status') != 'SUCCESS' or _t.get('kind') not in ('SALE', 'CAPTURE'):
            continue
        for _f in _t.get('fees') or []:
            if _f.get('rateName') != 'domestic_card_not_present':
                continue
            _r, _ts = float(_f['rate']), _t['processedAt']
            if abs(_r - 0.029) < 1e-9 and (_last_29 is None or _ts > _last_29):
                _last_29 = _ts
            if abs(_r - 0.025) < 1e-9 and (_first_25 is None or _ts < _first_25):
                _first_25 = _ts
assert _last_29 and _first_25 and _last_29 < _first_25, (
    'rate-era cutoff underivable: last 2.9%% %s vs first 2.5%% %s'
    % (_last_29, _first_25))
CUTOFF = _first_25
assert rates['rate_era_cutoff'] == CUTOFF, (
    'config/payment_rates.json rate_era_cutoff %r != derived %r - re-derive it'
    % (rates['rate_era_cutoff'], CUTOFF))
CUTOFF_DERIVATION = (
    'Derived from transaction processedAt timestamps: last 2.9%% domestic leg %s, '
    'first 2.5%% leg %s; cutoff = the first new-era timestamp.'
    % (_last_29, _first_25))


def era_rate(family, processed_at):
    """(rate, flat, era_label) for a family at a timestamp, off the observed table.

    ISO-8601 UTC strings compare correctly as text, so processedAt >= CUTOFF is the
    era rule. A family with no on/after observation falls back to its before rates.
    """
    fam = OBSERVED.get(family)
    if fam is None:
        return None, None, None
    era = 'on_after_cutoff' if processed_at >= CUTOFF else 'before_cutoff'
    node = fam.get(era) or fam['before_cutoff']
    return float(node['rate']), float(node['flat']), era


def model_fee(family, amount, processed_at):
    """MODELED (estimated) fee for one leg: ROUND(rate x amount, 2) + flat."""
    rate, flat, era = era_rate(family, processed_at)
    if rate is None:
        return None, None, None, None
    return round(round(rate * amount, 2) + flat, 2), rate, flat, era


# ------------------------------------------------------- campaign cost/result
camp = {}
for cid, t in meta['campaign_totals'].items():
    cpr = (t['spend'] / t['purchases']) if t['purchases'] else None
    camp[cid] = {
        'campaign_id': cid,
        'name': meta['campaign_names'][cid],
        'spend': r2(t['spend']),
        'clicks': t['clicks'],
        'impressions': t['impressions'],
        'meta_purchases': t['purchases'],
        'meta_purchase_value': r2(t['purchase_value']),
        'cost_per_result': r2(cpr),
        'cost_per_result_note': None if cpr else 'No Meta-reported purchases in window; cost per result undefined.',
    }

total_meta_spend = round(sum(c['spend'] for c in camp.values()), 2)

# ------------------------------------------------------------ COGS resolution
tiers = {t['units']: t for t in cogs['supplier_tiers']}


# Components summed into landed cost, named explicitly in config so the basis is a
# stated decision rather than a buried formula. Every component is a TIER TOTAL
# (i.e. the cost for the whole `units` quantity), so the sum is divided by units once.
LANDED_BASIS = cogs.get('landed_cost_basis') or ['unit_price_total', 'shipping_total']


def landed_cost_per_unit(units):
    """Landed = (sum of components named in landed_cost_basis) / units.

    Returns None until every component in the basis is supplied for that tier, so a
    partially-filled ladder reads TBD rather than silently costing goods too cheaply.

    REPAIR (COGS pass 2026-08-30): the ladder from the supplier quote carries import
    charges and a payment processing fee that the old `unit_price + shipping/units`
    formula dropped entirely. On this product import duty alone is $3.49 against a
    $6.99 item, so ignoring it understated landed cost by ~22%.
    """
    t = tiers.get(units)
    if not t:
        return None
    total = 0.0
    for comp in LANDED_BASIS:
        v = t.get(comp)
        if v is None:
            # Back-compat: allow the legacy per-piece `unit_price` to stand in for
            # `unit_price_total` when the total form is absent.
            if comp == 'unit_price_total' and t.get('unit_price') is not None:
                v = float(t['unit_price']) * float(units)
            else:
                return None
        total += float(v)
    return total / float(units)


LEG_TYPES = set(cogs['legging_product_types'])
NONLEG = cogs['non_legging_cogs']
NON_PHYSICAL = set(cogs.get('non_physical_product_types') or [])

# REPAIR D9: outbound shipping was one scalar applied identically to a 1-unit order
# and a 5-unit order, while config/cogs.json's own note invited a "per-order OR
# per-unit" figure. The basis is now explicit and the engine honours it.
OUTB_BASIS = (cogs.get('outbound_shipping_cost_basis') or 'per_order').strip()
if OUTB_BASIS not in ('per_order', 'per_physical_unit'):
    raise ValueError('outbound_shipping_cost_basis must be per_order or per_physical_unit')


def outbound_cost_for(physical_units):
    v = cogs['outbound_shipping_cost_paid']
    if v is None:
        return None
    if OUTB_BASIS == 'per_order':
        return round(float(v), 2)
    return round(float(v) * physical_units, 2)


# ------------------------------------------------------------------ order loop
order_rows, line_rows, tx_rows = [], [], []
for o in orders:
    lis = o['lineItems']['nodes']
    n_leg = sum(l['quantity'] for l in lis
                if ((l.get('product') or {}).get('productType')) in LEG_TYPES)
    units_all = sum(l['quantity'] for l in lis)
    units_physical = sum(l['quantity'] for l in lis
                         if ((l.get('product') or {}).get('productType')) not in NON_PHYSICAL)

    j  = o.get('customerJourneySummary') or {}
    lv = j.get('lastVisit') or {}
    fv = j.get('firstVisit') or {}
    u  = lv.get('utmParameters') or {}
    fu = fv.get('utmParameters') or {}
    utm_c = u.get('campaign')

    # REPAIR (attribution verifier): last-NON-DIRECT-click, not last-click-only.
    # #1040 carried a first-click Meta UTM and a direct last visit, so it fell through
    # to Organic and showed $0 marketing against $44.85 of revenue. Four converging
    # proofs (UTM campaign string, utm_term Meta-object-ID family, the otherwise
    # unmatched Meta purchase of exactly $44.85 on 08-24, and the resulting perfect
    # adset reconciliation) confirm it is Paid. SPEC's own Organic rule requires
    # "no UTM", which #1040 violated.
    utm_from = 'lastVisit'
    if not utm_c and fu.get('campaign'):
        utm_c, u, utm_from = fu.get('campaign'), fu, 'firstVisit (last visit was direct)'
    src = str(o.get('sourceName'))
    total_price = money(o, 'totalPriceSet', 'shopMoney', 'amount')

    cid = UTM_TO_CAMPAIGN.get(utm_c) if utm_c else None
    mk_basis = None
    if cid:
        attr, mk_cost, mk_note = 'Paid', camp[cid]['cost_per_result'], None
        mk_basis = 'measured' if mk_cost is not None else None
        if mk_cost is None:
            mk_note = 'Matched campaign has no Meta-reported purchases; cost per result undefined.'
    elif utm_c:
        attr, cid, mk_cost = 'Unattributed', None, None
        mk_note = 'utm_campaign "%s" did not match any campaign in the window.' % utm_c
    elif src == SEEDING_APP and total_price == 0:
        attr, mk_cost, mk_basis = 'Seeding/Gifted', 0.0, 'rule'
        mk_note = ('Zero-revenue gifted unit; no ad cost attributed. This $0 is a RULE, '
                   'not a measurement.')
    elif src == SHOP_APP:
        attr, mk_cost = 'Unattributed', None
        mk_note = 'Shop app order: Shopify records no customer-journey or UTM data, so paid vs organic cannot be determined.'
    elif lv:
        attr, mk_cost, mk_basis = 'Organic', 0.0, 'rule'
        mk_note = ('Direct visit, no UTM on first or last click. The $0 is a RULE, not a '
                   'measurement: %s of Meta spend is unallocated this week.'
                   % ('$%.2f' % 0))  # filled after unallocated is known
    else:
        attr, mk_cost, mk_note = 'Unattributed', None, 'No customer-journey data on this order.'

    sub      = money(o, 'subtotalPriceSet', 'shopMoney', 'amount')
    disc_all = money(o, 'totalDiscountsSet', 'shopMoney', 'amount')
    tax      = money(o, 'totalTaxSet', 'shopMoney', 'amount')
    refnd    = money(o, 'totalRefundedSet', 'shopMoney', 'amount')

    # REPAIR DEFECT 1 / D2 (material): shipping was read from totalShippingPriceSet,
    # which is PRE-discount, while totalDiscountsSet already includes SHIPPING_LINE
    # discount applications. Two orders (#1052, #1055) carry a 100%-off shipping
    # discount: the customer paid $0.00 shipping, but the engine booked $4.90 of
    # shipping revenue and then allocated the $4.90 shipping discount across the
    # PRODUCT lines. The two errors were equal and opposite, so order totals looked
    # right and the bug hid behind a total-level reconciliation.
    sl = o.get('shippingLine') or {}
    if sl:
        ship_orig = money(sl, 'originalPriceSet', 'shopMoney', 'amount')
        ship      = money(sl, 'discountedPriceSet', 'shopMoney', 'amount')
    else:
        ship_orig = ship = money(o, 'totalShippingPriceSet', 'shopMoney', 'amount')
    ship_disc = round(ship_orig - ship, 2)

    line_disc_sum  = sum(money(l, 'totalDiscountSet', 'shopMoney', 'amount') for l in lis)
    disc_total_sum = sum(money(l, 'discountedTotalSet', 'shopMoney', 'amount') for l in lis)
    # Strip the shipping-line discount before allocating the residual across products.
    order_level_disc = disc_all - line_disc_sum - ship_disc
    product_disc = round(disc_all - ship_disc, 2)

    # ---------------------------------------------------------- processing fees
    # REPAIR D3: the "captured but no fee record" policy is applied PER TRANSACTION
    # LEG, never at order level. AUTHORIZATION legs are excluded - they are not
    # money-moving; #1078's fee sits on the matching CAPTURE.
    # FEE PASS 2026-08-30: a captured leg with no fee record is no longer TBD - it
    # now carries a MODELED fee off the observed era rates (operator-authorized,
    # F-01). Actual legs additionally get a modeled figure so the actual-vs-model
    # variance is reportable; fee_used always prefers the actual.
    fee_known, unfee_legs, has_capture = 0.0, [], False
    fee_modeled_sum, modeled_leg_notes = 0.0, []
    for t in o.get('transactions') or []:
        if t.get('status') != 'SUCCESS' or t.get('kind') not in ('SALE', 'CAPTURE'):
            continue
        has_capture = True
        amt = money(t, 'amountSet', 'shopMoney', 'amount', required=False) or 0.0
        fs = t.get('fees') or []
        actual = round(sum(money(f, 'amount', 'amount') for f in fs), 2) if fs else None
        rate_names = [f.get('rateName') for f in fs]
        # Family used for the MODEL: the primary processing family on a priced leg
        # (rateName of the non-FX fee record); the policy STANDARD family otherwise.
        prim = [n for n in rate_names if n != 'foreign_exchange_fee']
        fam = prim[0] if prim else MODEL_FAMILY
        m_fee, m_rate, m_flat, m_era = model_fee(fam, amt, t['processedAt'])
        leg_note = None
        if 'foreign_exchange_fee' in rate_names:
            leg_note = ('Actual includes a 1.5% foreign_exchange_fee record that is on '
                        'no rate card; the model prices the primary family only, so the '
                        'variance here is expected and measured.')
        if fs:
            fee_known += actual
            fee_used_leg, basis = actual, 'actual'
        else:
            fee_used_leg, basis = m_fee, 'modeled'
            fee_modeled_sum += m_fee
            modeled_leg_notes.append('%s %s $%.2f -> $%.2f MODELED (%s, %s era)'
                                     % (t.get('gateway'), t.get('kind'), amt, m_fee,
                                        fam, 'on/after' if m_era == 'on_after_cutoff'
                                        else 'before'))
            leg_note = ('No Shopify fee record on this captured leg; fee is MODELED '
                        '(ESTIMATE) at the standard-family era rate. A PayPal / Amex / '
                        'premium card would run higher (F-03).'
                        if t.get('gateway') != 'shop_cash' else
                        'No Shopify fee record on this shop_cash leg; MODELED (ESTIMATE) '
                        'at the standard Cards/wallets/Shop Cash era rate per the card.')
            unfee_legs.append({'gateway': t.get('gateway'), 'kind': t.get('kind'),
                               'amount': r2(amt)})
        tx_rows.append({
            'order': o['name'], 'date': t['processedAt'][:10],
            'processedAt': t['processedAt'], 'gateway': t.get('gateway'),
            'kind': t.get('kind'), 'amount': r2(amt),
            'actual_fee': actual,
            'actual_rate_names': ' + '.join(n for n in rate_names if n) or None,
            'modeled_family': fam,
            'modeled_era': m_era,
            'modeled_rate': m_rate, 'modeled_flat': m_flat, 'modeled_fee': m_fee,
            'variance_actual_vs_modeled': (None if actual is None or m_fee is None
                                           else round(actual - m_fee, 2)),
            'fee_used': fee_used_leg, 'fee_basis': basis, 'note': leg_note,
        })

    fee_known_portion = None
    fee_actual = None
    fee_modeled = None
    if not has_capture:
        # Zero-value seeding order: a GENUINE $0 - no payment was captured. This is a
        # measured zero, not a model and not a default.
        proc_fee = proc_used = 0.0
        proc_basis = 'actual'
        proc_note = 'No captured payment (zero-value order); no processing fee.'
    else:
        fee_actual = r2(fee_known) if fee_known else None
        fee_modeled = r2(fee_modeled_sum) if unfee_legs else None
        proc_used = round((fee_actual or 0.0) + (fee_modeled or 0.0), 2)
        if unfee_legs:
            proc_fee = None          # the ACTUAL total is still unknown (legacy field)
            fee_known_portion = fee_actual
            proc_basis = 'mixed' if fee_actual is not None else 'modeled'
            proc_note = ('MODELED (ESTIMATE) on %d leg(s): %s. Actual portion $%.2f + '
                         'modeled $%.2f = $%.2f used. Operator authorized modeling from '
                         'the rate card (F-01); the model never overrides a measurement.'
                         % (len(unfee_legs), '; '.join(modeled_leg_notes),
                            fee_actual or 0.0, fee_modeled or 0.0, proc_used))
        else:
            proc_fee, proc_basis, proc_note = round(fee_known, 2), 'actual', None

    # ------------------------------------------------------------- line loop
    o_gross = o_net = 0.0
    o_cogs = 0.0
    cogs_tbd = False
    tbd_skus = []
    # REPAIR R-09: an order that mixes a PRICED legging with an UNSOURCED non-legging
    # (#1077, #1078) had its whole `cogs` nulled, so summing order-level COGS gave
    # $958.30 while the true known total is $995.02. The known part is now retained
    # explicitly as `cogs_known_portion` (a FLOOR), exactly as processing fees already
    # do, and the unsourced units are counted so the gap is a named quantity.
    tbd_units = 0
    olines = []
    for l in lis:
        q  = l['quantity']
        g  = money(l, 'originalTotalSet', 'shopMoney', 'amount')
        ld = money(l, 'totalDiscountSet', 'shopMoney', 'amount')
        dt = money(l, 'discountedTotalSet', 'shopMoney', 'amount')
        alloc = (order_level_disc * (dt / disc_total_sum)) if disc_total_sum else 0.0
        net = dt - alloc
        ptype = (l.get('product') or {}).get('productType')
        if ptype in LEG_TYPES:
            unit_cogs, tier_used = landed_cost_per_unit(n_leg), n_leg
        else:
            unit_cogs, tier_used = NONLEG.get(ptype), None
        lc_total = None if unit_cogs is None else unit_cogs * q
        if lc_total is None:
            cogs_tbd = True
            tbd_units += q
            tbd_skus.append(l['title'])
        else:
            o_cogs += lc_total
        o_gross += g
        o_net += net
        olines.append({
            'order': o['name'], 'date': o['createdAt'][:10], 'title': l['title'],
            'sku': l.get('sku'), 'variant': l.get('variantTitle'), 'product_type': ptype,
            'qty': q,
            'unit_price': r2(money(l, 'originalUnitPriceSet', 'shopMoney', 'amount')),
            'gross_revenue': r2(g), 'line_discount': r2(ld),
            'order_discount_allocated': r2(alloc), 'net_product_revenue': r2(net),
            'cogs_tier_units': tier_used, 'landed_cost_per_unit': r2(unit_cogs),
            'cogs_total': r2(lc_total), 'attribution': attr, 'campaign_id': cid,
        })
    line_rows += olines

    # REPAIR DEFECT 1 (per-order assertion). The old total-level reconciliation was
    # immune to the shipping/product mis-split because the two halves cancelled.
    # This one is not: it pins the product side on its own, order by order.
    rollup = round(sum(x['net_product_revenue'] for x in olines), 2)
    assert abs(rollup - sub) < 0.005, (
        '%s: line net rollup %.2f != subtotalPriceSet %.2f' % (o['name'], rollup, sub))

    outb_cost = outbound_cost_for(units_physical)

    # REPAIR D1 (critical, latent): `(proc_fee or 0.0)` silently valued an UNKNOWN
    # processing fee at $0.00 inside a rendered dollar figure, and the gate was
    # cogs_tbd only. It now gates on every input it consumes. It also now follows
    # the SPEC 3 waterfall by subtracting outbound shipping, which resolves the
    # workbook/JSON disagreement logged as workbook assumption A-10.
    # FEE PASS: net profit and contribution now consume processing_fee_USED
    # (actual + modeled), so the fee blocker disappears. proc_used is never None:
    # every captured leg is either priced by Shopify or modeled per F-01.
    contribution_before_mkt = None
    if not cogs_tbd and outb_cost is not None:
        contribution_before_mkt = round(o_net + ship - o_cogs - outb_cost - proc_used, 2)

    net_profit = None
    if not cogs_tbd and mk_cost is not None and outb_cost is not None:
        net_profit = round(o_net + ship - o_cogs - outb_cost - proc_used - mk_cost, 2)

    blockers = []
    if cogs_tbd:
        blockers.append('COGS')
    if mk_cost is None:
        blockers.append('marketing cost')
    if outb_cost is None:
        blockers.append('outbound shipping')

    total_net_rev_order = round(o_net + ship, 2)

    order_rows.append({
        'order': o['name'], 'date': o['createdAt'][:10], 'created_at': o['createdAt'],
        'financial_status': o['displayFinancialStatus'],
        'fulfillment_status': o['displayFulfillmentStatus'],
        'source_name': src, 'attribution': attr, 'campaign_id': cid,
        'campaign_name': camp[cid]['name'] if cid else None,
        'utm_campaign': utm_c, 'utm_medium': u.get('medium'), 'utm_source': u.get('source'),
        'utm_term': u.get('term'), 'utm_read_from': utm_from if utm_c else None,
        'visit_source': lv.get('source'), 'referrer': lv.get('referrerUrl'),
        'units_total': units_all, 'units_physical': units_physical,
        'legging_units': n_leg,
        'gross_product_revenue': r2(o_gross),
        'discounts': product_disc,
        'discounts_all_incl_shipping': r2(disc_all),
        'shipping_discount': ship_disc,
        'net_product_revenue': r2(o_net),
        'shipping_charged': r2(ship),
        'shipping_charged_before_discount': r2(ship_orig),
        'total_net_revenue': total_net_rev_order,
        'sales_tax_collected': r2(tax), 'refunded': r2(refnd),
        'cogs': None if cogs_tbd else r2(o_cogs), 'cogs_tbd': cogs_tbd,
        # FLOOR on this order's COGS: what is already priced. Equals `cogs` when
        # nothing is TBD. NEVER a substitute for `cogs` in a profit calculation.
        'cogs_known_portion': r2(o_cogs),
        'cogs_tbd_units': tbd_units,
        'cogs_tbd_items': tbd_skus,
        'outbound_shipping_cost': outb_cost,
        'outbound_shipping_basis': OUTB_BASIS,
        'processing_fee': proc_fee, 'processing_fee_note': proc_note,
        'processing_fee_known_portion': fee_known_portion,
        # FEE PASS 2026-08-30 (F-01): actual = Shopify fee records only (null-safe);
        # modeled = ESTIMATE on record-less captured legs; used = actual + modeled,
        # and is what net profit consumes. basis: actual | modeled | mixed.
        'processing_fee_actual': fee_actual if has_capture else (0.0 if proc_used == 0.0 else None),
        'processing_fee_modeled': fee_modeled,
        'processing_fee_used': proc_used,
        'processing_fee_basis': proc_basis,
        'marketing_cost': mk_cost, 'marketing_cost_basis': mk_basis,
        'marketing_note': mk_note,
        'contribution_before_marketing': contribution_before_mkt,
        'net_profit': net_profit,
        'net_margin_pct': (None if (net_profit is None or total_net_rev_order == 0)
                           else round(100 * net_profit / total_net_rev_order, 1)),
        # REPAIR DEFECT 3: this divided by product revenue only while the summary
        # headline divided by product + shipping. Same metric name, two denominators.
        # Both now use total net revenue = net product revenue + shipping charged.
        'marketing_pct_of_net_rev': (None if (mk_cost is None or total_net_rev_order == 0)
                                     else round(100 * mk_cost / total_net_rev_order, 1)),
        'order_total_charged': r2(total_price), 'blockers': blockers,
    })

# --------------------------------------------------------------------- rollups
# REPAIR D8: `paying` was gated on totalPriceSet, which INCLUDES pass-through sales
# tax. Gate on net revenue instead. (Same 37 orders this week; the gate is now
# correct by construction rather than by coincidence.)
paying = [r for r in order_rows if r['total_net_revenue'] > 0]
net_rev_total = round(sum(r['net_product_revenue'] for r in order_rows), 2)
ship_total    = round(sum(r['shipping_charged'] for r in order_rows), 2)
tax_total     = round(sum(r['sales_tax_collected'] for r in order_rows), 2)
fees_known    = round(sum(r['processing_fee'] for r in order_rows
                          if r['processing_fee'] is not None), 2)
fees_partial  = round(sum(r['processing_fee_known_portion'] for r in order_rows
                          if r['processing_fee_known_portion'] is not None), 2)
fees_tbd_n    = sum(1 for r in order_rows if r['processing_fee'] is None)
# FEE PASS totals: used = actual + modeled, per order and for the week.
fees_actual_total  = round(sum(r['processing_fee_actual'] for r in order_rows
                               if r['processing_fee_actual'] is not None), 2)
fees_modeled_total = round(sum(r['processing_fee_modeled'] for r in order_rows
                               if r['processing_fee_modeled'] is not None), 2)
fees_used_total    = round(sum(r['processing_fee_used'] for r in order_rows), 2)
fees_modeled_n     = sum(1 for r in order_rows
                         if r['processing_fee_basis'] in ('modeled', 'mixed'))
assert abs(fees_used_total - fees_actual_total - fees_modeled_total) < 0.005
assert abs(fees_actual_total - (fees_known + fees_partial)) < 0.005, (
    'actual fee total %.2f != known %.2f + partial %.2f'
    % (fees_actual_total, fees_known, fees_partial))
# per-order used == sum of that order's transaction legs' fee_used
for _r in order_rows:
    _legs = round(sum(t['fee_used'] for t in tx_rows if t['order'] == _r['order']), 2)
    assert abs(_legs - _r['processing_fee_used']) < 0.005, (
        '%s: leg fee_used sum %.2f != order %.2f'
        % (_r['order'], _legs, _r['processing_fee_used']))

# Global reconciliation (kept, but it is now the WEAK check - the per-order
# assertion above is the one that actually catches a product/shipping mis-split).
sub_total_all = round(sum(money(o, 'subtotalPriceSet', 'shopMoney', 'amount')
                          for o in orders), 2)
assert abs(net_rev_total - sub_total_all) < 0.005, (
    'sum net_product_revenue %.2f != sum subtotalPriceSet %.2f'
    % (net_rev_total, sub_total_all))
tot_charged = round(sum(money(o, 'totalPriceSet', 'shopMoney', 'amount') for o in orders), 2)
assert abs(net_rev_total + ship_total + tax_total - tot_charged) < 0.005, (
    'net %.2f + ship %.2f + tax %.2f != sum totalPriceSet %.2f'
    % (net_rev_total, ship_total, tax_total, tot_charged))

summary = {
    'window': {'start': '2026-08-22', 'end': '2026-08-30',
               'timezone': 'America/New_York (EDT, store tz)'},
    'orders_total': len(order_rows),
    'orders_with_revenue': len(paying),
    'orders_zero_revenue_seeding': sum(1 for r in order_rows
                                       if r['attribution'] == 'Seeding/Gifted'),
    'units_total': sum(r['units_total'] for r in order_rows),
    'units_physical': sum(r['units_physical'] for r in order_rows),
    'units_note': ('units_total counts every line-item quantity, including %d units of '
                   '"Shipping protection" (a Kaching cart upsell, not a physical good). '
                   'units_physical excludes them. 88 line items carry these units.'
                   % (sum(r['units_total'] for r in order_rows)
                      - sum(r['units_physical'] for r in order_rows))),
    'gross_product_revenue': round(sum(r['gross_product_revenue'] for r in order_rows), 2),
    'discounts': round(sum(r['discounts'] for r in order_rows), 2),
    'shipping_discounts': round(sum(r['shipping_discount'] for r in order_rows), 2),
    'net_product_revenue': net_rev_total,
    'shipping_charged': ship_total,
    'shipping_charged_before_discount': round(sum(r['shipping_charged_before_discount']
                                                  for r in order_rows), 2),
    'total_net_revenue': round(net_rev_total + ship_total, 2),
    'sales_tax_collected_passthrough': tax_total,
    'refunds': round(sum(r['refunded'] for r in order_rows), 2),
    'processing_fees_known': fees_known,
    'processing_fees_known_partial_on_tbd_orders': fees_partial,
    'processing_fees_tbd_orders': fees_tbd_n,
    # FEE PASS 2026-08-30 (F-01): the week is now charged fees USED everywhere.
    'processing_fees_actual_total': fees_actual_total,
    'processing_fees_modeled_total': fees_modeled_total,
    'processing_fees_used_total': fees_used_total,
    'processing_fees_modeled_orders': fees_modeled_n,
    'processing_fees_used_note': (
        'used $%.2f = actual $%.2f (every Shopify fee record on a SUCCESS captured '
        'leg) + MODELED $%.2f (ESTIMATE, %d legs on %d orders priced off the observed '
        'era rates in config/payment_rates.json - operator-authorized, F-01). The '
        'model never overrides a measurement; an actual record always wins.'
        % (fees_used_total, fees_actual_total, fees_modeled_total,
           sum(1 for t in tx_rows if t['fee_basis'] == 'modeled'), fees_modeled_n)),
    'rate_era_cutoff': CUTOFF,
    'rate_era_cutoff_derivation': CUTOFF_DERIVATION,
    'total_meta_spend': total_meta_spend,
    'blended_cac_all_orders': round(total_meta_spend / len(order_rows), 2),
    'blended_cac_revenue_orders': round(total_meta_spend / len(paying), 2),
    # REPAIR D8/DEFECT 2: AOV was sum(order_total_charged)/n, and order_total_charged
    # includes the $6.88 of pass-through sales tax. Tax is never revenue.
    'aov_revenue_orders': round(sum(r['total_net_revenue'] for r in paying) / len(paying), 2),
    'aov_basis': 'net product revenue + shipping charged, EXCLUDING pass-through sales tax',
    'attribution_mix': dict(collections.Counter(r['attribution'] for r in order_rows)),
    'cogs_resolved': not any(r['cogs_tbd'] for r in order_rows),
    'net_profit_computable': all(r['net_profit'] is not None for r in order_rows),
}
attr_mkt = [r['marketing_cost'] for r in order_rows if r['marketing_cost'] is not None]
summary['marketing_cost_attributed_sum'] = round(sum(attr_mkt), 2)
summary['marketing_spend_unallocated'] = round(total_meta_spend - sum(attr_mkt), 2)

# ------------------------------------------------------- COGS state (week level)
# REPAIR R-09/R-11. Previously `summary` carried NO week COGS and NO week profit at
# all, so the headline loss existed only in prose and no consumer could reproduce it
# from this file. Both are now emitted, with every basis named and every exclusion
# listed. The LINE level is authoritative: an order whose `cogs` is null may still
# contain priced lines.
cogs_known_total = round(sum(l['cogs_total'] for l in line_rows
                             if l['cogs_total'] is not None), 2)
cogs_order_sum = round(sum(r['cogs'] for r in order_rows if r['cogs'] is not None), 2)
legging_units_total = sum(r['legging_units'] for r in order_rows)
cogs_tbd_names = [r['order'] for r in order_rows if r['cogs_tbd']]
unsourced_units = sum(r['cogs_tbd_units'] for r in order_rows)
rev_on_cogs_tbd = round(sum(r['total_net_revenue'] for r in order_rows if r['cogs_tbd']), 2)
tier_units = collections.Counter()
for l in line_rows:
    if l['cogs_tier_units']:
        tier_units[l['cogs_tier_units']] += l['qty']

summary['cogs_ladder_resolved'] = bool(cogs['fetched'])
summary['cogs_resolved_orders'] = len(order_rows) - len(cogs_tbd_names)
summary['cogs_tbd_orders'] = len(cogs_tbd_names)
summary['cogs_tbd_order_names'] = cogs_tbd_names
summary['total_cogs_known'] = cogs_known_total
summary['total_cogs_order_level_sum'] = cogs_order_sum
summary['legging_units'] = legging_units_total
summary['legging_cogs'] = round(sum(l['cogs_total'] for l in line_rows
                                    if l['cogs_total'] is not None
                                    and l['product_type'] in LEG_TYPES), 2)
summary['legging_units_by_tier'] = dict((str(k), v) for k, v in sorted(tier_units.items()))
summary['unsourced_physical_units'] = unsourced_units
summary['revenue_on_cogs_tbd_orders'] = rev_on_cogs_tbd
summary['total_cogs_known_note'] = (
    'FLOOR, not a total. $%.2f prices %d legging units off the supplier ladder plus the '
    'explicit $0.00 on the non-physical Kaching upsell. It does NOT price %d unsourced '
    'physical units (Bikers / Pants / Sports Bras / Tank Tops) across %d orders, whose '
    '$%.2f of revenue IS counted on the credit side. Summing order-level `cogs` gives a '
    'SMALLER number ($%.2f) because an order mixing a priced legging with an unsourced '
    'item is nulled wholesale; use this field or the line level, never that sum.'
    % (cogs_known_total, legging_units_total, unsourced_units, len(cogs_tbd_names),
       rev_on_cogs_tbd, cogs_order_sum))

# ------------------------------------------------------- week profit scenarios
# Every scenario is a CEILING on profit / FLOOR on loss: each excluded item is a real
# cost held at zero. None is `net_profit`, which stays null while any input is TBD.
fees_floor = round(fees_known + fees_partial, 2)
summary['processing_fees_known_floor'] = fees_floor
summary['processing_fees_known_floor_note'] = (
    'known $%.2f + $%.2f already reported by Shopify on the settled legs of the %d '
    'split-tender / unsettled orders. SUPERSEDED as the charged figure by '
    'processing_fees_used_total ($%.2f = this floor + $%.2f modeled) - kept because '
    'it is the measured-only component of the used total.'
    % (fees_known, fees_partial, fees_tbd_n, fees_used_total, fees_modeled_total))

# Alternative marketing allocation (SPEC 2.2): spend / MATCHED Shopify orders rather
# than / Meta purchase count. REPORTED, not applied.
mkt_matched_basis = 0.0
for _cid, _c in camp.items():
    _n = sum(1 for r in order_rows if r['campaign_id'] == _cid)
    if _n:
        mkt_matched_basis += round(_c['spend'] / _n, 2) * _n
mkt_matched_basis = round(mkt_matched_basis, 2)
summary['marketing_cost_matched_order_basis'] = mkt_matched_basis
summary['marketing_cost_matched_order_basis_note'] = (
    'SPEC 2.2 alternative, reported not applied. The canonical $%.2f divides spend by '
    "Meta's purchase count, one of which SPEC 2.1 establishes is a CAPI duplicate of "
    '#1078. Dividing by matched Shopify orders instead charges $%.2f, i.e. $%.2f more.'
    % (summary['marketing_cost_attributed_sum'], mkt_matched_basis,
       round(mkt_matched_basis - summary['marketing_cost_attributed_sum'], 2)))

_excl = ('outbound shipping on all %d orders (unknown, and always a cost); %d unsourced '
         'physical units; any excess of the real fee over the modeled ESTIMATE on %d '
         'legs' % (len(order_rows), unsourced_units,
                   sum(1 for t in tx_rows if t['fee_basis'] == 'modeled')))
_scen = []
for _fname, _f in (('processing_fees_used', fees_used_total),
                   ('processing_fees_known_floor', fees_floor)):
    for _mname, _m in (
            ('meta_spend_attributed_per_result', summary['marketing_cost_attributed_sum']),
            ('meta_spend_full', total_meta_spend),
            ('meta_spend_matched_order_basis', mkt_matched_basis)):
        _scen.append({
            'fee_basis': _fname, 'fees_charged': _f,
            'marketing_basis': _mname, 'marketing_charged': _m,
            'total_net_revenue': summary['total_net_revenue'],
            'cogs_charged': cogs_known_total,
            'profit_ceiling': round(summary['total_net_revenue'] - _f
                                    - cogs_known_total - _m, 2),
        })
summary['week_profit_scenarios'] = _scen


def _ceil(fee_basis, mkt_basis):
    return next(x['profit_ceiling'] for x in _scen
                if x['fee_basis'] == fee_basis and x['marketing_basis'] == mkt_basis)


summary['week_profit_ceiling'] = _ceil('processing_fees_used',
                                       'meta_spend_attributed_per_result')
summary['week_profit_ceiling_full_spend'] = _ceil('processing_fees_used',
                                                  'meta_spend_full')
summary['week_profit_ceiling_matched_order_basis'] = _ceil(
    'processing_fees_used', 'meta_spend_matched_order_basis')
summary['week_profit_ceiling_basis'] = (
    'total_net_revenue - processing_fees_used_total (actual + MODELED estimate, F-01) '
    '- total_cogs_known - marketing. A CEILING on profit, i.e. a FLOOR on the loss: it '
    'excludes %s. Every one of those is a cost, so the real week is worse than this, '
    'never better. This is NOT net_profit.' % _excl)
summary['week_net_profit'] = None
summary['week_net_profit_note'] = (
    'Genuinely unknown, deliberately null. Outbound shipping is unknown on all %d orders '
    'and %d physical units are unsourced, so an exact week net profit does not exist yet. '
    'Use week_profit_ceiling (%.2f) and week_profit_ceiling_full_spend (%.2f), which are '
    'signed bounds: the week is certainly a loss, and certainly a larger one than these.'
    % (len(order_rows), unsourced_units, summary['week_profit_ceiling'],
       summary['week_profit_ceiling_full_spend']))

# Backfill the honest wording on the rule-based $0 marketing notes.
_unalloc = summary['marketing_spend_unallocated']
for r in order_rows:
    if r['attribution'] == 'Organic':
        r['marketing_note'] = ('Direct visit, no UTM on first or last click. The $0 is a '
                               'RULE, not a measurement: $%.2f of Meta spend this week is '
                               'unallocated by design and is never spread across orders.'
                               % _unalloc)

# ------------------------------------------------------------- sku / campaign
sku = {}
for l in line_rows:
    k = l['title']
    s = sku.setdefault(k, {'title': k, 'product_type': l['product_type'], 'units': 0,
                           'gross_revenue': 0.0, 'net_product_revenue': 0.0,
                           'cogs': 0.0, 'cogs_tbd': False, 'orders': set()})
    s['units'] += l['qty']
    s['gross_revenue'] += l['gross_revenue']
    s['net_product_revenue'] += l['net_product_revenue']
    s['orders'].add(l['order'])
    if l['cogs_total'] is None:
        s['cogs_tbd'] = True
    else:
        s['cogs'] += l['cogs_total']
for s in sku.values():
    s['orders'] = len(s['orders'])
    s['gross_revenue'] = r2(s['gross_revenue'])
    s['net_product_revenue'] = r2(s['net_product_revenue'])
    s['cogs'] = None if s['cogs_tbd'] else r2(s['cogs'])
    s['net_profit'] = None
    s['net_profit_note'] = ('No per-SKU net profit exists: outbound shipping and marketing '
                            'cost are carried at order level and are not allocable to a SKU.')

campaign_summary = []
for cid, c in camp.items():
    matched = [r for r in order_rows if r['campaign_id'] == cid]
    rev = round(sum(r['total_net_revenue'] for r in matched), 2)
    assigned = round(sum(r['marketing_cost'] for r in matched
                         if r['marketing_cost'] is not None), 2)
    camp_cogs = round(sum(l['cogs_total'] for l in line_rows
                          if l['campaign_id'] == cid and l['cogs_total'] is not None), 2)
    campaign_summary.append({
        **c,
        'shopify_matched_orders': len(matched),
        'shopify_attributed_revenue': rev,
        'roas_shopify': round(rev / c['spend'], 2) if c['spend'] else None,
        'roas_meta_reported': (round(c['meta_purchase_value'] / c['spend'], 2)
                               if c['spend'] else None),
        # Alternative allocation, reported not applied: SPEC 2.2 divides spend by
        # META's purchase count. Dividing by MATCHED Shopify orders is equally
        # defensible and materially different where the two counts diverge.
        'cost_per_matched_order': (round(c['spend'] / len(matched), 2) if matched else None),
        'assigned_to_orders': assigned,
        'assignment_residual': round(c['spend'] - assigned, 2),
        # REPAIR R-11: this read 'Blocked on COGS ladder.' after the ladder resolved.
        'cogs_known': camp_cogs,
        'net_profit_after_cogs': None,
        'net_profit_note': ('COGS ladder is RESOLVED. This stays null because outbound '
                            'shipping is unknown on every order and the campaign carries '
                            'no allocable share of it. See profit_ceiling_after_cogs.'),
        'profit_ceiling_after_cogs': round(rev - camp_cogs - c['spend'], 2),
        'profit_ceiling_note': ('attributed revenue - cogs_known - FULL campaign spend. '
                                'A ceiling: excludes outbound shipping and processing '
                                'fees, both real costs held at zero.'),
    })

# ------------------------------------------------- fixed-total guard assertions
# These five totals are pinned by SPEC 6 and MUST NOT move under the fee pass.
assert abs(net_rev_total - 1145.02) < 0.005, net_rev_total
assert abs(ship_total - 181.59) < 0.005, ship_total
assert abs(tax_total - 6.88) < 0.005, tax_total
assert abs(total_meta_spend - 701.16) < 0.005, total_meta_spend
# The COGS pin holds only for the SHIPPED config (4 non-legging costs still TBD);
# a probe sandbox that fills them legitimately moves the known total.
if any(v is None for v in NONLEG.values()):
    assert abs(cogs_known_total - 995.02) < 0.005, cogs_known_total
# Transactions array integrity: exactly the SUCCESS SALE/CAPTURE legs, nothing else.
_expect_legs = sum(1 for _o in orders for _t in _o.get('transactions') or []
                   if _t.get('status') == 'SUCCESS'
                   and _t.get('kind') in ('SALE', 'CAPTURE'))
assert len(tx_rows) == _expect_legs, (len(tx_rows), _expect_legs)
assert all(t['kind'] in ('SALE', 'CAPTURE') for t in tx_rows)
assert all(t['fee_used'] is not None for t in tx_rows)
assert abs(sum(t['fee_used'] for t in tx_rows) - fees_used_total) < 0.005

out = {
    'generated': datetime.now().isoformat(timespec='seconds'),
    'cogs_config_resolved': cogs['fetched'],
    'summary': summary,
    'orders': order_rows,
    'line_items': line_rows,
    'transactions': tx_rows,
    'skus': sorted(sku.values(), key=lambda s: -s['net_product_revenue']),
    'campaigns': campaign_summary,
    'meta_daily': meta['daily'],
}
json.dump(out, open(P('data', 'pnl.json'), 'w', encoding='utf-8'), indent=1)

print('orders %d | lines %d | units %d (physical %d)'
      % (len(order_rows), len(line_rows), summary['units_total'], summary['units_physical']))
print('attribution:', summary['attribution_mix'])
print('gross %.2f - product discounts %.2f = net %.2f  (shipping discounts %.2f booked separately)'
      % (summary['gross_product_revenue'], summary['discounts'], net_rev_total,
         summary['shipping_discounts']))
print('net product revenue %.2f + shipping %.2f = %.2f'
      % (net_rev_total, ship_total, net_rev_total + ship_total))
print('  [assert] sum net_product_revenue == sum subtotalPriceSet == %.2f  OK' % sub_total_all)
print('  [assert] net + shipping + tax == sum totalPriceSet == %.2f  OK' % tot_charged)
print('tax passthrough %.2f | fees known %.2f (TBD on %d orders; %.2f known on TBD orders)'
      % (tax_total, fees_known, fees_tbd_n, fees_partial))
print('AOV (revenue orders, ex-tax) %.2f' % summary['aov_revenue_orders'])
print('meta spend %.2f | blended CAC /%d = %.2f  /%d = %.2f'
      % (total_meta_spend, len(order_rows), summary['blended_cac_all_orders'],
         len(paying), summary['blended_cac_revenue_orders']))
print('marketing attributed %.2f | unallocated %.2f'
      % (summary['marketing_cost_attributed_sum'], summary['marketing_spend_unallocated']))
print('COGS ladder resolved: %s | legging COGS %.2f across %d units %s'
      % (summary['cogs_ladder_resolved'], summary['legging_cogs'],
         summary['legging_units'], summary['legging_units_by_tier']))
print('total COGS known %.2f | COGS resolved on %d/%d orders; %d unsourced physical units '
      'on %d orders carrying %.2f of counted revenue'
      % (summary['total_cogs_known'], summary['cogs_resolved_orders'], len(order_rows),
         summary['unsourced_physical_units'], summary['cogs_tbd_orders'],
         summary['revenue_on_cogs_tbd_orders']))
print('processing fees USED %.2f = actual %.2f (%.2f known + %.2f on split/unsettled '
      'orders) + MODELED %.2f on %d legs (ESTIMATE, F-01)'
      % (fees_used_total, fees_actual_total, fees_known, fees_partial,
         fees_modeled_total, sum(1 for t in tx_rows if t['fee_basis'] == 'modeled')))
print('rate-era cutoff (derived): %s' % CUTOFF)
print('transactions array: %d SUCCESS captured legs (%d actual-priced, %d modeled)'
      % (len(tx_rows), sum(1 for t in tx_rows if t['fee_basis'] == 'actual'),
         sum(1 for t in tx_rows if t['fee_basis'] == 'modeled')))
print('WEEK PROFIT CEILING  %.2f (attributed marketing) | %.2f (full Meta spend)'
      % (summary['week_profit_ceiling'], summary['week_profit_ceiling_full_spend']))
print('  ceilings EXCLUDE outbound shipping (all 45) and %d unsourced units - the real'
      % summary['unsourced_physical_units'])
print('  week is WORSE than these. week_net_profit stays null.')
print('COGS resolved (all orders):', summary['cogs_resolved'],
      '| net profit computable:', summary['net_profit_computable'])
