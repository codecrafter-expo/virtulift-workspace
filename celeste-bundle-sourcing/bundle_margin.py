"""Read-only B3G2 and B2G1 calculator; no assumed merchant processing rate.

Example: python bundle_margin.py --scheme unrestricted
Example: python bundle_margin.py --offer b2g1 --scheme unrestricted
Add actual merchant inputs with --payment-pct and --fixed-fee.
"""
import argparse
import itertools
import json
from pathlib import Path

CATEGORIES = ("legging", "jacket", "bra", "short", "top")
PRICES = {
    "b3g2": {
        "one-each": (69.95, 64.95, 59.95, 29.95, 27.95),
        "unrestricted": (89.95, 84.95, 79.95, 74.95, 69.95),
    },
    "b2g1": {
        "preset": (69.95, 64.95, 59.95, 29.95, 27.95),
        "unrestricted": (79.95, 74.95, 69.95, 64.95, 59.95),
    },
}
OFFER_COUNTS = {"b3g2": (5, 3), "b2g1": (3, 2)}
OBSERVED_MIX = (7.99, 9.99, 9.99, 5.99, 9.98)


def calculate_bundle(combo, prices, costs, paid_count, returns_pct=5,
                     extra_cost=0, payment_pct=None, fixed_fee=None):
    combo = tuple(combo)
    revenue = sum(sorted((prices[i] for i in combo), reverse=True)[:paid_count])
    cogs = sum(costs[i] for i in combo)
    reserve = revenue * returns_pct / 100
    profit_before_payment = revenue - cogs - reserve - extra_cost
    result = {
        "items": [CATEGORIES[i] for i in combo],
        "revenue": round(revenue, 2),
        "cogs": round(cogs, 2),
        "returns_reserve": round(reserve, 4),
        "extra_cost": extra_cost,
        "margin_before_payment_pct": round(100 * profit_before_payment / revenue, 4),
        "max_total_payment_fee_for_65pct": round(profit_before_payment - .65 * revenue, 4),
    }
    if payment_pct is not None:
        fee = revenue * payment_pct / 100 + fixed_fee
        result["payment_fee"] = round(fee, 4)
        result["margin_after_payment_pct"] = round(100 * (profit_before_payment - fee) / revenue, 4)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offer", choices=PRICES, default="b3g2")
    parser.add_argument("--scheme", choices=("one-each", "preset", "unrestricted"), default="unrestricted")
    parser.add_argument("--cost-basis", choices=("cap", "observed-mix"), default="cap")
    parser.add_argument("--payment-pct", type=float, help="Actual percentage, e.g. enter 2 for 2%%; no default")
    parser.add_argument("--fixed-fee", type=float, help="Actual fixed fee per bundle; no default")
    parser.add_argument("--returns-pct", type=float, default=5, help="Planning assumption: refunded revenue %% with no inventory recovery")
    parser.add_argument("--extra-cost", type=float, default=0, help="Unincluded delivery, tax, return handling, etc. per bundle")
    args = parser.parse_args()
    if args.scheme not in PRICES[args.offer]:
        parser.error(f"{args.offer} supports schemes: {', '.join(PRICES[args.offer])}")
    if (args.payment_pct is None) != (args.fixed_fee is None):
        parser.error("Supply both actual payment inputs or neither.")
    if not 0 <= args.returns_pct < 100 or args.extra_cost < 0:
        parser.error("Returns must be in [0, 100); extra cost must be nonnegative.")
    if args.payment_pct is not None and (not 0 <= args.payment_pct < 100 or args.fixed_fee < 0):
        parser.error("Payment percentage must be in [0, 100); fixed fee must be nonnegative.")
    prices = PRICES[args.offer][args.scheme]
    item_count, paid_count = OFFER_COUNTS[args.offer]
    costs = (10,) * 5 if args.cost_basis == "cap" else OBSERVED_MIX

    def calculate(combo):
        return calculate_bundle(combo, prices, costs, paid_count, args.returns_pct,
                                args.extra_cost, args.payment_pct, args.fixed_fee)

    all_bundles = [calculate(c) for c in itertools.combinations_with_replacement(range(5), item_count)]
    metric = "margin_after_payment_pct" if args.payment_pct is not None else "margin_before_payment_pct"
    summary = {
        "result_type": "planning_only_not_verified_sourcing_margin",
        "offer": args.offer,
        "item_count": item_count,
        "paid_count": paid_count,
        "scheme": args.scheme,
        "cost_basis": args.cost_basis,
        "assumptions": "5% refunded-revenue reserve by default; zero extra cost is conditional, not a shipping quote; actual processing inputs required for final margin",
        "unrestricted_combinations_checked": len(all_bundles),
        "unrestricted_worst": min(all_bundles, key=lambda x: x[metric]),
    }
    audit_path = Path(__file__).with_name("variant-price-screening.json")
    if audit_path.exists():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        summary["sourcing_qualification"] = {
            "audit_complete": audit["audit_complete"],
            "approved_product_ids": audit["approved_product_ids"],
            "applies_to_offers": audit["applies_to_offers"],
            "warning": "Do not treat selected-variant cost examples as all-size/all-color qualified costs. See VARIANT-AUDIT.md.",
        }
    else:
        summary["sourcing_qualification"] = {"audit_complete": False, "approved_product_ids": [], "warning": "No qualification audit file found."}
    if args.offer == "b3g2":
        summary["one_each"] = calculate(range(5))
    else:
        summary["illustrative_preset"] = calculate((0, 2, 3))
        summary["distinct_categories_worst"] = min(
            (calculate(c) for c in itertools.combinations(range(5), item_count)),
            key=lambda x: x[metric],
        )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
