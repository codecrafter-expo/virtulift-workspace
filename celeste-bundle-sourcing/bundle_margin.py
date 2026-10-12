"""Read-only B3G2 planning calculator; no assumed merchant processing rate.

Example: python bundle_margin.py --scheme unrestricted
Add actual merchant inputs with --payment-pct and --fixed-fee.
"""
import argparse
import itertools
import json

CATEGORIES = ("legging", "jacket", "bra", "short", "top")
PRICES = {
    "one-each": (69.95, 64.95, 59.95, 29.95, 27.95),
    "unrestricted": (89.95, 84.95, 79.95, 74.95, 69.95),
}
OBSERVED_MIX = (7.99, 9.99, 9.99, 5.99, 9.98)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scheme", choices=PRICES, default="unrestricted")
    parser.add_argument("--cost-basis", choices=("cap", "observed-mix"), default="cap")
    parser.add_argument("--payment-pct", type=float, help="Actual percentage, e.g. enter 2 for 2%%; no default")
    parser.add_argument("--fixed-fee", type=float, help="Actual fixed fee per bundle; no default")
    parser.add_argument("--returns-pct", type=float, default=5, help="Planning assumption: refunded revenue %% with no inventory recovery")
    parser.add_argument("--extra-cost", type=float, default=0, help="Unincluded delivery, tax, return handling, etc. per bundle")
    args = parser.parse_args()
    if (args.payment_pct is None) != (args.fixed_fee is None):
        parser.error("Supply both actual payment inputs or neither.")
    if not 0 <= args.returns_pct < 100 or args.extra_cost < 0:
        parser.error("Returns must be in [0, 100); extra cost must be nonnegative.")
    if args.payment_pct is not None and (not 0 <= args.payment_pct < 100 or args.fixed_fee < 0):
        parser.error("Payment percentage must be in [0, 100); fixed fee must be nonnegative.")
    prices = PRICES[args.scheme]
    costs = (10,) * 5 if args.cost_basis == "cap" else OBSERVED_MIX

    def calculate(combo):
        revenue = sum(sorted((prices[i] for i in combo), reverse=True)[:3])
        cogs = sum(costs[i] for i in combo)
        reserve = revenue * args.returns_pct / 100
        profit_before_payment = revenue - cogs - reserve - args.extra_cost
        result = {
            "items": [CATEGORIES[i] for i in combo],
            "revenue": round(revenue, 2),
            "cogs": round(cogs, 2),
            "returns_reserve": round(reserve, 4),
            "extra_cost": args.extra_cost,
            "margin_before_payment_pct": round(100 * profit_before_payment / revenue, 4),
            "max_total_payment_fee_for_65pct": round(profit_before_payment - .65 * revenue, 4),
        }
        if args.payment_pct is not None:
            fee = revenue * args.payment_pct / 100 + args.fixed_fee
            result["payment_fee"] = round(fee, 4)
            result["margin_after_payment_pct"] = round(100 * (profit_before_payment - fee) / revenue, 4)
        return result

    all_bundles = [calculate(c) for c in itertools.combinations_with_replacement(range(5), 5)]
    metric = "margin_after_payment_pct" if args.payment_pct is not None else "margin_before_payment_pct"
    print(json.dumps({
        "scheme": args.scheme,
        "cost_basis": args.cost_basis,
        "assumptions": "5% refunded-revenue reserve by default; zero extra cost is conditional, not a shipping quote; actual processing inputs required for final margin",
        "one_each": calculate(range(5)),
        "unrestricted_combinations_checked": len(all_bundles),
        "unrestricted_worst": min(all_bundles, key=lambda x: x[metric]),
    }, indent=2))


if __name__ == "__main__":
    main()
