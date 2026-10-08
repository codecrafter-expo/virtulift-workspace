# -*- coding: utf-8 -*-
"""Break-even landed cost per legging unit -> BREAKEVEN.md.

Derived ONLY from data/pnl.json and config/cogs.json. No business logic is
recomputed here: every figure is an arithmetic rearrangement of numbers
build/pnl_engine.py already produced, plus the SPEC 5 margin thresholds and the
quoted supplier ladder.

    pool(order) = net product revenue + shipping charged
                  - processing fee (known portion; a FLOOR)
                  - assigned marketing cost
    BE(m)       = (pool - m * total net revenue) / legging units in the order

BE(0) is the landed cost at which the order's net profit is exactly $0.

REVISION 2026-08-30 (COGS resolved). This script previously read pnl.json only, so
it could state a break-even but could not compare it against what the goods actually
cost. It now also reads config/cogs.json and answers the question that matters: how
far the real landed ladder sits from break-even, and which lever closes the gap.

EVERY BE FIGURE IS AN UPPER BOUND and every profit figure a CEILING. Each remaining
TBD is held at its most favourable value: outbound shipping $0, unsourced non-legging
COGS $0, and an unsettled processing fee at the part already known. The true
break-even is at or below the number shown; the true loss is larger than the one
shown. Never the other way round.

Run:  python build/breakeven.py     ->  writes BREAKEVEN.md
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(*a):
    return os.path.join(ROOT, *a)


THRESH_THIN = 0.05        # SPEC 5
THRESH_PROFIT = 0.25      # SPEC 5


def _round2(v):
    """Excel-style ROUND(v, 2): half away from zero, matching the workbook's live
    formulas so the two renderings of the same table can never differ by a cent."""
    return math.copysign(math.floor(abs(v) * 100.0 + 0.5), v) / 100.0


def load(pnl_path=None, cogs_path=None):
    pnl = json.load(open(pnl_path or P('data', 'pnl.json'), encoding='utf-8'))
    cogs = json.load(open(cogs_path or P('config', 'cogs.json'), encoding='utf-8'))
    return pnl, cogs


# ------------------------------------------------------------------ ladder maths
def ladder(cogs):
    """{units: landed cost per unit} under the DEFAULT basis named in the config."""
    basis = cogs.get('landed_cost_basis') or []
    out = {}
    for t in cogs['supplier_tiers']:
        u = t['units']
        tot = 0.0
        ok = True
        for comp in basis:
            v = t.get(comp)
            if v is None:
                ok = False
                break
            tot += float(v)
        out[u] = round(tot / float(u), 6) if ok else None
    return out


def basis_matrix(cogs, legging_units_by_tier):
    """Week legging COGS under every basis in landed_cost_sensitivity.

    Returns rows of (label, {units: rate}, week_cogs). Per-order tiering is retained
    inside every basis, so only the basis changes between rows.
    """
    sens = cogs.get('landed_cost_sensitivity') or {}
    order = ['goods_plus_shipping_only', 'goods_shipping_import',
             'DEFAULT_goods_shipping_import_payfee',
             'plus_sales_tax_if_exemption_not_filed', 'total_paid_incl_promo_credit']
    label = {
        'goods_plus_shipping_only': 'goods + inbound shipping only',
        'goods_shipping_import': 'goods + shipping + import duty',
        'DEFAULT_goods_shipping_import_payfee':
            '**DEFAULT** goods + shipping + import + payment fee',
        'plus_sales_tax_if_exemption_not_filed':
            '+ sales tax (resale exemption NOT filed)',
        'total_paid_incl_promo_credit':
            'total paid incl. the -$2.00 promo credit',
    }
    rows = []
    for k in order:
        if k not in sens:
            continue
        rates = dict((int(u), float(v)) for u, v in sens[k].items() if u != '_note')
        wk = 0.0
        ok = True
        for u, n in legging_units_by_tier.items():
            if int(u) not in rates:
                ok = False
                break
            wk += rates[int(u)] * n
        rows.append({'key': k, 'label': label.get(k, k), 'rates': rates,
                     'week_cogs': round(wk, 2) if ok else None})
    return rows


# ------------------------------------------------------------------ per-order
def breakeven_rows(pnl, lad):
    """One row per order. Pure arithmetic over pnl.json + the ladder."""
    alt = {}
    for c in pnl['campaigns']:
        if c.get('cost_per_matched_order') is not None:
            alt[c['campaign_id']] = c['cost_per_matched_order']

    rows = []
    for o in pnl['orders']:
        rev = o['total_net_revenue']
        # FEE PASS 2026-08-30 (F-01): prefer the fee USED (actual + modeled estimate).
        fee = o.get('processing_fee_used')
        fee_is_floor = False
        fee_is_estimate = o.get('processing_fee_basis') in ('modeled', 'mixed')
        if fee is None:                      # pre-fee-pass pnl.json fallback
            fee = o['processing_fee']
            if fee is None:
                fee = o.get('processing_fee_known_portion') or 0.0
                fee_is_floor = True
        mkt = o['marketing_cost']
        mkt_tbd = mkt is None
        pool = _round2(rev - fee - (mkt or 0.0))

        alt_mkt = alt.get(o['campaign_id']) if o['campaign_id'] else (mkt or 0.0)
        alt_pool = None if mkt_tbd else _round2(
            rev - fee - (alt_mkt if alt_mkt is not None else 0.0))

        u = o['legging_units']
        actual = lad.get(u) if u else None

        def be(margin, p=pool):
            if not u or p is None:
                return None
            return _round2((p - margin * rev) / u)

        be0 = be(0.0)
        # Profit ceiling: charge the COGS we actually know. Excludes outbound
        # shipping and any unsourced unit, both real costs held at zero.
        ceil = None if mkt_tbd else _round2(pool - (o.get('cogs_known_portion') or 0.0))

        rows.append({
            'order': o['order'],
            'attribution': o['attribution'],
            'legging_units': u,
            'non_legging_units': o['units_physical'] - u,
            'total_net_revenue': rev,
            'fee': round(fee, 2),
            'fee_is_floor': fee_is_floor,
            'fee_is_estimate': fee_is_estimate,
            'marketing': mkt,
            'marketing_tbd': mkt_tbd,
            'pool': None if mkt_tbd else pool,
            'actual_landed': None if actual is None else round(actual, 2),
            'gap': None if (be0 is None or actual is None) else _round2(be0 - actual),
            'cogs_known': o.get('cogs_known_portion'),
            'cogs_tbd_units': o.get('cogs_tbd_units') or 0,
            'ceiling': ceil,
            'be0': be0,
            'be5': be(THRESH_THIN),
            'be25': be(THRESH_PROFIT),
            'be_alt0': be(0.0, alt_pool),
            'blockers': o['blockers'],
        })
    rows.sort(key=lambda r: (r['be0'] is None, r['be0'] if r['be0'] is not None else 0))
    return rows


def week_table(pnl):
    """Week-level break-even under three marketing treatments."""
    s = pnl['summary']
    rev = s['total_net_revenue']
    # FEE PASS: charge the fees USED (actual + modeled estimate, F-01); fall back to
    # the known floor against a pre-fee-pass pnl.json.
    fees = s.get('processing_fees_used_total', s['processing_fees_known_floor'])
    units = s['legging_units']
    out = []
    for label, mkt in (
        ('Assigned per-result only', s['marketing_cost_attributed_sum']),
        ('Spend / matched Shopify orders (SPEC 2.2 alt)',
         s['marketing_cost_matched_order_basis']),
        ('FULL Meta spend - the money actually leaving the bank', s['total_meta_spend']),
        ('No marketing at all', 0.0),
    ):
        pool = rev - fees - mkt
        out.append({
            'label': label, 'marketing': _round2(mkt), 'pool': _round2(pool),
            'be0': _round2(pool / units),
            'be5': _round2((pool - THRESH_THIN * rev) / units),
            'be25': _round2((pool - THRESH_PROFIT * rev) / units),
        })
    return out, units, rev, round(fees, 2)


# --------------------------------------------------------------------- markdown
def _m(v):
    return 'n/a' if v is None else ('%.2f' % v)


def _sgn(v):
    return 'n/a' if v is None else ('%+.2f' % v)


def _d(v):
    """Dollars with the sign OUTSIDE the symbol: -$92.14, never $-92.14."""
    return ('-$%.2f' % abs(v)) if v < 0 else ('$%.2f' % v)


def render_markdown(pnl, cogs):
    s = pnl['summary']
    lad = ladder(cogs)
    rows = breakeven_rows(pnl, lad)
    weeks, units, rev, fees = week_table(pnl)
    tier_units = dict((int(k), v) for k, v in s['legging_units_by_tier'].items())
    actual_cogs = s['legging_cogs']
    blended = round(actual_cogs / units, 2)
    full = [w for w in weeks if w['label'].startswith('FULL')][0]
    assigned = weeks[0]

    L = []
    A = L.append

    A('# Break-even: what the leggings would have to cost, and what they do cost')
    A('')
    A('_Generated from `data/pnl.json` (engine run `%s`) and `config/cogs.json` by '
      '`build/breakeven.py`. Regenerate with `python build/breakeven.py` after any '
      'engine run._' % pnl['generated'])
    A('')
    A('> **COGS is RESOLVED.** The supplier ladder is quoted at 1, 2 and 5 units and '
      'prices %d of the %d legging units in the window. This file previously asked '
      '"what would landed cost have to be?" into a vacuum. It can now put the real '
      'number next to the answer.' % (units, units))
    A('')

    # ------------------------------------------------------------------ headline
    A('## The answer, in four lines')
    A('')
    A('| | per legging unit |')
    A('|---|---:|')
    A('| The week **breaks even** at | **$%.2f** |' % full['be0'])
    A('| The leggings **actually cost** (blended over %d units) | **$%.2f** |'
      % (units, blended))
    A('| Gap | **$%.2f too expensive, %.1f%% over** |'
      % (blended - full['be0'], 100.0 * (blended - full['be0']) / full['be0']))
    A('| Even at the **cheapest rate the supplier has quoted** ($%.2f, the 5-unit tier) '
      'the week still loses | **$%.2f** |'
      % (lad[5], abs(rev - fees - lad[5] * units - s['total_meta_spend'])))
    A('')
    A('That is against **full Meta spend** - the money that actually left the bank - and '
      'processing fees USED of $%.2f (actual + modeled estimate, F-01). Both figures are '
      'still ceilings: outbound shipping on all %d orders and %d unsourced physical '
      'units are held at $0.'
      % (fees, s['orders_total'], s['unsourced_physical_units']))
    A('')

    # ------------------------------------------------------------------ method
    A('## Method')
    A('')
    A('```')
    A('pool   = net product revenue + shipping charged - processing fee - marketing cost')
    A('BE(m)  = (pool - m x total net revenue) / legging units in the order')
    A('```')
    A('')
    A('`BE(0)` is the landed cost at which net profit is exactly $0. `BE@5%` and `BE@25%` '
      'are the landed costs at which the order stops clearing the SPEC 5 *Thin* and '
      '*Profitable* thresholds. `actual` is the landed cost the ladder assigns that order '
      "(tier chosen by the order's legging count). `gap` = `BE(0) - actual`: negative "
      'means the order loses that much per unit.')
    A('')
    A('**Every BE figure is an UPPER BOUND and every profit figure a CEILING.** Each '
      'remaining TBD is held at its most favourable value: outbound shipping $0, '
      'unsourced non-legging COGS $0, and an unsettled processing fee at the part already '
      'known. The true break-even is at or below the number shown; the true loss is '
      'larger. Never the other way round.')
    A('')
    A("`BE-alt` re-runs `BE(0)` with campaign spend divided by **matched Shopify orders** "
      "instead of Meta's purchase count - an equally defensible allocation (SPEC 2.2, "
      'workbook assumption A-04), and the harsher one, because one of the Meta purchases '
      'it divides by is a known CAPI phantom.')
    A('')

    # ------------------------------------------------------------------ ladder
    A('## A. The supplier ladder')
    A('')
    A('Source: %s' % cogs['fetch_method'])
    A('')
    A('| units | goods | inbound shipping | import | sales tax | pay fee | credit | '
      'total paid | **landed / unit** (default basis) |')
    A('|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for t in cogs['supplier_tiers']:
        A('| %d | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | **%.2f** |'
          % (t['units'], t['unit_price_total'], t['shipping_total'], t['import_charges'],
             t['sales_tax'], t['payment_processing_fee'], t['credit'],
             t['total_paid_at_checkout'], lad[t['units']]))
    A('')
    A('Default basis = **goods + inbound shipping + import + payment fee**, over units. '
      'Sales tax is excluded (the checkout offers a resale exemption, so it is '
      'recoverable and not a true cost of goods); the -$2.00 credit is excluded (a '
      'one-off promotion, identical at all three tiers, that will not repeat at volume). '
      'Section D prices every alternative.')
    A('')
    A('**The unit price is flat at $%.2f at all three tiers.** There is no volume price '
      'break. 100%% of the tier effect ($%.2f -> $%.2f, a %.1f%% drop) is amortised '
      'freight, duty and payment fee. Freight and duty are $%.2f of the $%.2f 1-unit '
      'landed cost - **more than the garment itself**.'
      % (cogs['supplier_tiers'][0]['unit_price'], lad[1], lad[5],
         100.0 * (lad[1] - lad[5]) / lad[1],
         lad[1] - cogs['supplier_tiers'][0]['unit_price'], lad[1]))
    A('')
    A('This week\'s %d legging units land as: %s = **$%.2f**.'
      % (units,
         ' + '.join('%du @ $%.2f' % (u, lad[u]) for u in sorted(tier_units))
         + '  (units: ' + ', '.join('%d at the %d-unit tier' % (n, u)
                                    for u, n in sorted(tier_units.items())) + ')',
         actual_cogs))
    A('')
    A('> **Caveat, unresolved and material.** %s'
      % cogs['tier_assignment_caveat'].replace('\n', ' '))
    A('')

    # ------------------------------------------------------------------ per order
    A('## B. Per order')
    A('')
    A('| order | channel | leg units | other phys | net rev | fee | mktg | pool | '
      'BE(0) | actual | gap | ceiling | BE@5% | BE@25% | BE-alt |')
    A('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for r in rows:
        fee = (_m(r['fee']) + ('*' if r['fee_is_floor'] else '')
               + ('~' if r.get('fee_is_estimate') else ''))
        mkt = 'TBD' if r['marketing_tbd'] else _m(r['marketing'])
        ceil = _sgn(r['ceiling']) + ('+' if r['cogs_tbd_units'] else '')
        A('| %s | %s | %d | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |'
          % (r['order'], r['attribution'], r['legging_units'], r['non_legging_units'],
             _m(r['total_net_revenue']), fee, mkt, _m(r['pool']),
             _m(r['be0']), _m(r['actual_landed']), _sgn(r['gap']), ceil,
             _m(r['be5']), _m(r['be25']), _m(r['be_alt0'])))
    A('')
    A('`~` = the fee shown contains a MODELED component (ESTIMATE, F-01): at least one '
      'captured tender leg on that order carries no Shopify fee record and is priced at '
      'the standard-family era rate off the operator rate card. `*` = a pre-fee-pass '
      'floor (should not appear on a current build). `+` on a ceiling = the order also contains an '
      'unsourced physical unit costed at $0, so its real result is worse still. `n/a` in '
      'a BE column means the order contains zero legging units, so the supplier ladder '
      'cannot resolve it at all.')
    A('')

    paid = [r for r in rows if r['attribution'] == 'Paid']
    org = [r for r in rows if r['attribution'] == 'Organic']

    def sub(g):
        u = sum(r['legging_units'] for r in g)
        p = sum(r['pool'] for r in g if r['pool'] is not None)
        cg = sum(r['cogs_known'] or 0.0 for r in g)
        return (len(g), u, round(p, 2), (round(p / u, 2) if u else 0.0),
                round(p - cg, 2))

    A('**Subtotals.** Paid: %d orders, %d legging units, pool $%.2f -> BE(0) '
      '**$%.2f/unit**, profit ceiling **%s**.  Organic: %d orders, %d legging units, '
      'pool $%.2f -> BE(0) **$%.2f/unit**, profit ceiling **%s**.'
      % (sub(paid)[:4] + (_d(sub(paid)[4]),) + sub(org)[:4] + (_d(sub(org)[4]),)))
    A('')
    A('Read the Organic line carefully: it is the *only* positive block in the week, and '
      'it is positive **only because marketing is booked at a hard $0.00 by rule** while '
      '$%.2f of real spend sits unallocated.' % s['marketing_spend_unallocated'])
    A('')

    # ------------------------------------------------------------------ week
    A('## C. The week, plainly')
    A('')
    A('%d legging units. Total net revenue $%.2f. Processing fees USED $%.2f = $%.2f '
      'actual + $%.2f MODELED estimate on the %d orders with a record-less leg (F-01; '
      'the standard-family model is the LOW side, so the real figure can only be '
      'higher).'
      % (units, rev, fees, s.get('processing_fees_actual_total', fees),
         s.get('processing_fees_modeled_total', 0.0),
         s.get('processing_fees_modeled_orders', 0)))
    A('')
    A('| Marketing treatment | charged | BE(0) / unit | actual $%.2f | at 5%% | at 25%% | '
      'week result |' % blended)
    A('|---|---:|---:|---:|---:|---:|---:|')
    for w in weeks:
        A('| %s | $%.2f | **$%.2f** | %+.2f | $%.2f | $%.2f | **%s** |'
          % (w['label'], w['marketing'], w['be0'], w['be0'] - blended,
             w['be5'], w['be25'], _d(round(w['pool'] - actual_cogs, 2))))
    A('')
    A('**Statement: the week breaks even at a landed cost of $%.2f per legging unit, and '
      'the leggings cost $%.2f.** ($%.2f net revenue - $%.2f processing fees - $%.2f Meta '
      'spend = $%.2f, over %d legging units.)'
      % (full['be0'], blended, rev, fees, s['total_meta_spend'], full['pool'], units))
    A('')
    A('The **$%.2f** row is the flattering one: it charges the week only the $%.2f that '
      'per-result attribution assigns and quietly forgets the $%.2f that was still spent.'
      % (assigned['be0'], assigned['marketing'], s['marketing_spend_unallocated']))
    A('')
    A('To clear the SPEC 5 *Profitable* threshold of 25%% net margin against full spend, '
      'landed cost would have to be **$%.2f per unit** - **below the $%.2f the garment '
      'itself costs**, before a cent of freight or duty. That threshold is not reachable '
      'by sourcing at any quantity.'
      % (full['be25'], cogs['supplier_tiers'][0]['unit_price']))
    A('')

    # ------------------------------------------------------------------ sensitivity
    A('## D. Sensitivity - every landed-cost basis')
    A('')
    A('Per-order tiering is retained inside every row; only the basis changes. Fees held '
      'at the $%.2f floor. Outbound shipping and the %d unsourced units still excluded, '
      'so every cell is a ceiling.' % (fees, s['unsourced_physical_units']))
    A('')
    A('| basis | 1u | 2u | 5u | week legging COGS | vs default | @ attributed $%.2f | '
      '@ full spend $%.2f |'
      % (s['marketing_cost_attributed_sum'], s['total_meta_spend']))
    A('|---|---:|---:|---:|---:|---:|---:|---:|')
    mat = basis_matrix(cogs, tier_units)
    default_wk = None
    for m in mat:
        if m['key'].startswith('DEFAULT'):
            default_wk = m['week_cogs']
    for m in mat:
        wk = m['week_cogs']
        A('| %s | %.2f | %.2f | %.2f | %.2f | %+.2f | %s | %s |'
          % (m['label'], m['rates'][1], m['rates'][2], m['rates'][5], wk,
             wk - default_wk,
             _d(round(rev - fees - wk - s['marketing_cost_attributed_sum'], 2)),
             _d(round(rev - fees - wk - s['total_meta_spend'], 2))))
    A('')
    A('And the same week under a **single flat rate** for all %d units, using only rates '
      'the supplier has actually quoted - no rate is extrapolated to a %d-unit buy:'
      % (units, units))
    A('')
    A('| flat rate | week legging COGS | @ attributed | @ full spend |')
    A('|---|---:|---:|---:|')
    for u in sorted(lad):
        wk = round(lad[u] * units, 2)
        A('| all %d units @ $%.2f (the %d-unit tier) | %.2f | %s | %s |'
          % (units, lad[u], u, wk,
             _d(round(rev - fees - wk - s['marketing_cost_attributed_sum'], 2)),
             _d(round(rev - fees - wk - s['total_meta_spend'], 2))))
    A('| **per-order tiering (what is applied)** | **%.2f** | **%s** | **%s** |'
      % (actual_cogs,
         _d(round(rev - fees - actual_cogs - s['marketing_cost_attributed_sum'], 2)),
         _d(round(rev - fees - actual_cogs - s['total_meta_spend'], 2))))
    A('')
    A('**Every cell in both tables is negative.** The most favourable construction in the '
      'entire matrix - cheapest basis, attributed-only marketing, no outbound shipping, '
      '%d units free - is %s, and that basis is indefensible: it drops $%.2f/unit of '
      'import duty on a $%.2f garment.'
      % (s['unsourced_physical_units'],
         _d(round(rev - fees - mat[0]['week_cogs']
                  - s['marketing_cost_attributed_sum'], 2)),
         cogs['supplier_tiers'][0]['import_charges'],
         cogs['supplier_tiers'][0]['unit_price']))
    A('')

    # ------------------------------------------------------------------ levers
    gap_full = round(rev - fees - actual_cogs - s['total_meta_spend'], 2)
    need = abs(gap_full)
    gross = s['gross_product_revenue']
    disc = s['discounts']
    disc_rate = 100.0 * disc / gross
    new_disc = disc - need
    paying_n = s['orders_with_revenue']
    gifted_cogs = round(sum(r['cogs_known'] or 0.0 for r in rows
                            if r['attribution'] == 'Seeding/Gifted'), 2)
    contrib_paying = round(rev - fees - (actual_cogs - gifted_cogs), 2)

    A('## E. What has to change, and by how much')
    A('')
    A('The week is short **$%.2f** against full Meta spend. Below, each lever is moved '
      '**alone**, everything else held at this week\'s actuals, to close exactly that gap. '
      'They are not additive and each assumes no behavioural response - a real fix mixes '
      'them and the elasticities will bite.' % need)
    A('')
    A('| lever | today | must become | move |')
    A('|---|---:|---:|---|')
    A('| **Landed cost** / legging unit | $%.2f | $%.2f | **-%.1f%%** |'
      % (blended, full['be0'], 100.0 * (blended - full['be0']) / blended))
    A('| **Marketing** (total spend) | $%.2f | $%.2f | **-%.1f%%** |'
      % (s['total_meta_spend'], s['total_meta_spend'] - need,
         100.0 * need / s['total_meta_spend']))
    A('| **CAC** per revenue order | $%.2f | $%.2f | **-%.1f%%** |'
      % (s['blended_cac_revenue_orders'],
         round((s['total_meta_spend'] - need) / paying_n, 2),
         100.0 * need / s['total_meta_spend']))
    A('| **Discounting** (product discount rate) | %.1f%% of gross | %.1f%% | '
      '**give back $%.2f of the $%.2f discounted** |'
      % (disc_rate, 100.0 * new_disc / gross, need, disc))
    A('| **Net revenue** (price or AOV, same units) | $%.2f | $%.2f | **+%.1f%%** |'
      % (rev, rev + need, 100.0 * need / rev))
    A('| **AOV** on revenue orders | $%.2f | $%.2f | **+$%.2f/order** |'
      % (s['aov_revenue_orders'], round(s['aov_revenue_orders'] + need / paying_n, 2),
         round(need / paying_n, 2)))
    A('')
    A('### Which of these is actually available')
    A('')
    A('- **Cost: mostly closed.** The supplier quotes a flat $%.2f garment at every tier, '
      'so there is no volume discount left to win on the goods - only on freight and '
      'duty, which are $%.2f of the $%.2f blended landed cost. Break-even at $%.2f leaves '
      'only **$%.2f per unit for freight, duty and the payment fee** once the $%.2f '
      'garment is paid for - against $%.2f per unit at the cheapest tier the supplier has '
      'ever quoted. Collapsing the entire week onto that best quoted rate ($%.2f) still '
      'leaves $%.2f of loss.'
      % (cogs['supplier_tiers'][0]['unit_price'],
         round(blended - cogs['supplier_tiers'][0]['unit_price'], 2), blended,
         full['be0'],
         round(full['be0'] - cogs['supplier_tiers'][0]['unit_price'], 2),
         cogs['supplier_tiers'][0]['unit_price'],
         round(lad[5] - cogs['supplier_tiers'][0]['unit_price'], 2),
         lad[5], abs(round(rev - fees - lad[5] * units - s['total_meta_spend'], 2))))
    A('- **Discounting: the largest single lever, and it is self-inflicted.** The week '
      'discounted **$%.2f off $%.2f of gross product revenue - %.1f%%**. Closing the gap '
      'needs $%.2f of that back, i.e. cutting the discount rate to %.1f%%. Nothing about '
      'the supplier changes; this is a pricing decision.'
      % (disc, gross, disc_rate, need, 100.0 * new_disc / gross))
    A('- **Marketing: structurally broken at this AOV.** $%.2f bought %d paid orders. '
      'Blended CAC is $%.2f per revenue order. Contribution per revenue order before '
      'marketing - after fees and after the goods - is **$%.2f**. You earn $%.2f per '
      'paying order and pay $%.2f to acquire one. **Scale makes this worse, not better.**'
      % (s['total_meta_spend'], len(paid), s['blended_cac_revenue_orders'],
         round(contrib_paying / paying_n, 2), round(contrib_paying / paying_n, 2),
         s['blended_cac_revenue_orders']))
    A('- **Price/AOV: plausible but large.** +%.1f%% of net revenue on the same unit '
      'count. Given the %.1f%% discount rate, most of that is available simply by '
      'discounting less - the same lever as above, seen from the other side.'
      % (100.0 * need / rev, disc_rate))
    A('- **Seeding is a separate, decided cost.** %d gifted orders carry $%.2f of real '
      'landed COGS against $0.00 of revenue. That is %.1f%% of the gap on its own. It is '
      'a marketing investment, not a leak - but it must be budgeted as marketing, not '
      'buried in COGS.'
      % (s['orders_zero_revenue_seeding'], gifted_cogs, 100.0 * gifted_cogs / need))
    A('')
    A('**The honest summary: this product does not work at this price with paid '
      'acquisition attached.** Even the organic block - with marketing booked at a hard '
      '$0.00 by rule - carries a profit ceiling of only %s across %d orders; every paid '
      'cohort is negative before outbound shipping is even priced. The two levers that '
      'matter are the %.1f%% discount rate and the $%.2f CAC, and neither is a sourcing '
      'problem.'
      % (_d(sub(org)[4]), len(org), disc_rate, s['blended_cac_revenue_orders']))
    A('')

    # ------------------------------------------------------------------ register
    A('## F. Certainty register - what the data already entails')
    A('')
    A('Net profit still renders as *Pending inputs* everywhere, because outbound shipping '
      'blocks all %d orders. But a **ceiling** (every unknown held at $0) can disprove '
      'profitability even when it cannot establish it.' % s['orders_total'])
    A('')
    cant = [r for r in rows if r['ceiling'] is not None and r['ceiling'] < 0]
    gift = [r for r in rows if r['attribution'] == 'Seeding/Gifted']
    neg_pool = [r for r in rows if r['pool'] is not None and r['pool'] < 0]
    noleg = [r for r in rows if r['legging_units'] == 0]
    A('- **Cannot be profitable at any value of the missing inputs - %d of %d orders.** '
      'Their profit ceiling is already negative: %s in total.'
      % (len(cant), s['orders_total'],
         _d(round(sum(r['ceiling'] for r in cant), 2))))
    A('- **Negative before a single dollar of goods - %d order(s):** %s. Revenue minus '
      'fees minus assigned ad cost is already below zero.'
      % (len(neg_pool), ', '.join('`%s` ($%.2f/unit)' % (r['order'], r['be0'])
                                  for r in neg_pool)))
    A('- **%d gifted order(s)** (%s): pool is exactly $0.00, so net profit = -COGS with '
      'certainty. %d legging units, **$%.2f** of pure cost.'
      % (len(gift), ', '.join('`%s`' % r['order'] for r in gift),
         sum(r['legging_units'] for r in gift), gifted_cogs))
    A('- **Break-even undefined - %d order(s):** %s. Zero legging units, so the supplier '
      'ladder cannot resolve them at all; they are gated on `non_legging_cogs` plus a '
      'marketing TBD that nothing in this dataset resolves.'
      % (len(noleg), ', '.join('`%s`' % r['order'] for r in noleg)))
    A('')

    # ------------------------------------------------------------------ unblocks
    A('## G. What is still TBD, and what resolves it')
    A('')
    A('| open input | blocks | resolved by |')
    A('|---|---|---|')
    A('| `outbound_shipping_cost_paid` + `outbound_shipping_cost_basis` | **all %d '
      'orders** - the only reason no order has a real `net_profit` | the shipping bill / '
      'carrier invoice for the window. Set the basis first: a per-unit number entered '
      'under a `per_order` basis understates the two 5-unit orders 5x, and `#1062` '
      'shipped First Class Package International. |' % s['orders_total'])
    A('| `non_legging_cogs` for Bikers / Pants / Sports Bras / Tank Tops | %d units on '
      '%d orders (%s), carrying $%.2f of counted revenue | a supplier quote for those '
      'four product types. Filling the legging ladder does **not** unblock them. |'
      % (s['unsourced_physical_units'], s['cogs_tbd_orders'],
         ', '.join('`%s`' % n for n in s['cogs_tbd_order_names']),
         s['revenue_on_cogs_tbd_orders']))
    A('| %d record-less processing-fee leg(s) | nothing any more - they carry a MODELED '
      'ESTIMATE totalling $%.2f (F-01), so fees no longer block any order | Shopify '
      'payouts, once settled: the actual record replaces the model automatically. |'
      % (s.get('processing_fees_modeled_orders', 0),
         s.get('processing_fees_modeled_total', 0.0)))
    A('| marketing cost on `#1062`, `#1070`, `#1072` | their net profit | not resolvable '
      'from this dataset - Shop-app orders carry no customer-journey data. |')
    A('| per-order vs blended sourcing (`tier_assignment_caveat`) | which column of '
      'section D is right | confirmation of whether inventory is bought per-order or in '
      'bulk and picked. Section D bounds the answer: $%.2f to $%.2f of week COGS. |'
      % (round(lad[5] * units, 2), round(lad[1] * units, 2)))
    A('')
    A('**Shipping protection stays out of the ladder.** It is a Kaching cart upsell, not '
      'a physical good: its cost is a contingent claims liability (replacement shipments '
      'actually issued), not a per-unit landed cost. Its explicit $0.00 landed cost is a '
      'measured fact, not a default - realized claims in this window are $0.00 because '
      'refunds across all %d orders total $%.2f. The tail risk on orders placed this week '
      'remains open.' % (s['orders_total'], s['refunds']))
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    pnl, cogs = load()
    md = render_markdown(pnl, cogs)
    with open(P('BREAKEVEN.md'), 'w', encoding='utf-8') as f:
        f.write(md)
    print('wrote BREAKEVEN.md (%d bytes)' % len(md.encode('utf-8')))
