"""Find Amazon legging suppliers that clear a margin target across variants.

Two modes, cheap first.

  survey  Counts only. Reads Keepa's totalResults at a series of price bands to
          show where the market floor actually is, without pulling ASINs.
          ~10 tokens per band.
  hunt    Pulls candidate ASINs and rolls them up by brand, reporting distinct
          colours, XS-XL coverage, and the WORST-CASE per-unit price in the
          qualifying set -- because the brief requires every variant to clear
          the margin, not the average one.

Per-unit price is the listing price divided by its pack count, so multipacks
compete directly with singles.

Examples
  python analyze.py survey
  python analyze.py hunt --limit 400 --out-dir ../../../scratch
"""
import argparse
import collections
import csv
import os
import sys

from keepa_client import KeepaClient, KeepaError
from offers import (CORE_SIZES, binding_budget, margin, normalise_sizes,
                    offer_budgets, OFFERS, pack_count, size_coverage, unit_price)

# Women's Leggings and the Athletic Leggings nodes, resolved from Keepa's
# category search on 2026-10-12. Scoping by category rather than by root is
# essential: a rootCategory=Clothing sweep for "leggings pack" returns girls'
# character leggings (Star Wars, Wonder Woman) whose S/M/L labels are
# children's sizes, and they dominate the cheap end of the price band.
WOMENS_LEGGING_CATEGORIES = [20799022011, 2566819011, 2566803011, 2566836011,
                             2566789011]
MAX_OOS_PCT = 20.0

# Keepa stats arrays are indexed by price type; 1 is NEW.
NEW = 1

# Second guard against kidswear leaking in through a mis-categorised listing.
EXCLUDE_WORDS = ("girls", "girl", "kids", "kid", "toddler", "baby", "infant",
                 "boys", "juniors", "children", "child", "youth")

# With the category restricted, the title filter only has to separate packs
# from singles. Fewer keywords means fewer legitimate listings excluded.
SINGLE_SWEEPS = ("leggings",)
PACK_SWEEPS = ("pack", "pairs")

# A pack can cost this multiple of the per-unit ceiling and still qualify.
MAX_PACK_SIZE_CONSIDERED = 6


def _selection(keywords, avg_cap_cents, oos_max=MAX_OOS_PCT):
    # Keepa excludes a string filter's keyword with a leading U+271C marker.
    title = " ".join([keywords] + ["✜" + word for word in EXCLUDE_WORDS])
    return {
        "title": title,
        "categories_include": WOMENS_LEGGING_CATEGORIES,
        "avg90_NEW_lte": avg_cap_cents,
        "current_NEW_lte": avg_cap_cents,
        "current_NEW_gte": 150,
        "outOfStockPercentage90_NEW_lte": int(round(oos_max)),
        "sort": [["current_SALES", "asc"]],
        "page": 0,
        "perPage": 50,
    }


def cmd_survey(args):
    """Count matching listings at each margin target, without pulling ASINs."""
    client = KeepaClient(key=args.key, dry_run=args.dry_run)
    targets = [0.85, 0.80, 0.75, 0.70, 0.65]

    print("Market depth by margin target (durable 90-day prices, in stock)")
    print("Offers: B2G1F $%.2f/3 units, B3G2F $%.2f/5 units\n"
          % (OFFERS["b2g1"][0], OFFERS["b3g2"][0]))
    header = "%-7s %-11s %-11s %9s %9s" % (
        "target", "b2g1 $/unit", "b3g2 $/unit", "singles", "packs<=$")
    print(header)
    print("-" * len(header))

    rows = []
    for target in targets:
        budgets = offer_budgets(target)
        _, ceiling = binding_budget(target)
        single_cap = int(round(ceiling * 100))
        pack_cap = int(round(ceiling * MAX_PACK_SIZE_CONSIDERED * 100))

        singles = packs = 0
        for keywords in SINGLE_SWEEPS[:1]:
            _, total = client.find(_selection(keywords, single_cap))
            singles += total
        for keywords in PACK_SWEEPS[:1]:
            _, total = client.find(_selection(keywords, pack_cap))
            packs += total

        print("%-7.0f%% $%-10.2f $%-10.2f %9s %9s"
              % (target * 100, budgets["b2g1"], budgets["b3g2"],
                 singles if not args.dry_run else "-",
                 packs if not args.dry_run else "-"))
        rows.append({"target_pct": round(target * 100, 1),
                     "b2g1_unit_ceiling": budgets["b2g1"],
                     "b3g2_unit_ceiling": budgets["b3g2"],
                     "singles_matching": singles,
                     "packs_matching_gross": packs})

    if not args.dry_run:
        print("\nTokens left: %s (spent %d)"
              % (client.tokens_left, client.tokens_consumed_total))
        print("\n'packs<=$' counts listings under %dx the per-unit ceiling before"
              % MAX_PACK_SIZE_CONSIDERED)
        print("pack-count parsing, so it is an upper bound, not a qualified set.")
        path = os.path.join(args.out_dir, "market_survey.csv")
        _write(rows, ("target_pct", "b2g1_unit_ceiling", "b3g2_unit_ceiling",
                      "singles_matching", "packs_matching_gross"), path)
    return 0


def _collect(client, sweeps, cap_cents, limit, label):
    found = {}
    for keywords in sweeps:
        if len(found) >= limit:
            break
        print("  sweep [%s] '%s' cap $%.2f" % (label, keywords, cap_cents / 100))
        asins = client.find_all(_selection(keywords, cap_cents),
                                limit=limit - len(found), per_page=100)
        for asin in asins:
            found.setdefault(asin, label)
    return found


def cmd_hunt(args):
    client = KeepaClient(key=args.key, dry_run=args.dry_run)
    offer, ceiling = binding_budget(args.target)
    single_cap = int(round(ceiling * 100))
    pack_cap = int(round(ceiling * MAX_PACK_SIZE_CONSIDERED * 100))

    print("Target %.0f%% margin -> binding offer %s, ceiling $%.4f per unit"
          % (args.target * 100, offer, ceiling))
    print("Discovering candidates (singles <= $%.2f, packs <= $%.2f gross)\n"
          % (ceiling, pack_cap / 100))

    candidates = {}
    candidates.update(_collect(client, SINGLE_SWEEPS, single_cap,
                               args.limit // 2, "single"))
    candidates.update(_collect(client, PACK_SWEEPS, pack_cap,
                               args.limit - len(candidates), "pack"))

    if args.dry_run:
        print("\nDry run: no tokens spent.")
        return 0

    print("\n%d unique candidate ASINs. Tokens left: %s"
          % (len(candidates), client.tokens_left))
    if not candidates:
        print("Nothing matched. Check the category node before concluding.")
        return 0

    print("Reading price history for %d ASINs (1 token each)..." % len(candidates))
    variants = []
    for product in client.products(list(candidates), stats_days=90, history=False):
        row = _variant_row(product, ceiling)
        if row:
            variants.append(row)

    print("Decoded %d variants. Tokens left: %s (spent %d)\n"
          % (len(variants), client.tokens_left, client.tokens_consumed_total))

    _write(variants, VARIANT_FIELDS,
           os.path.join(args.out_dir, "variants.csv"))
    brands = _rollup(variants, ceiling, args.min_colors)
    _write(brands, BRAND_FIELDS, os.path.join(args.out_dir, "brands.csv"))
    _report(brands, variants, ceiling, offer, args)
    return 0


VARIANT_FIELDS = ("asin", "brand", "parent_asin", "pack", "price_usd",
                  "avg90_usd", "unit_price_usd", "unit_avg90_usd", "oos90_pct",
                  "sizes", "color", "qualifies", "title")


def _variant_row(product, ceiling):
    stats = product.get("stats") or {}

    def stat(name):
        values = stats.get(name) or []
        value = values[NEW] if len(values) > NEW else None
        return None if value is None or value < 0 else value / 100.0

    price = stat("current")
    avg90 = stat("avg90")
    if price is None and avg90 is None:
        return None

    oos_values = stats.get("outOfStockPercentage90") or []
    oos = oos_values[NEW] if len(oos_values) > NEW else None
    if oos is not None and oos < 0:
        oos = None

    pack = pack_count(product)
    sizes = normalise_sizes(product.get("size"))
    unit_now = unit_price(price, pack)
    unit_avg = unit_price(avg90, pack)

    # Qualify on the DURABLE per-unit price, not today's, and require stock.
    qualifies = bool(
        unit_avg is not None and unit_avg <= ceiling
        and (unit_now is None or unit_now <= ceiling)
        and (oos is None or oos <= MAX_OOS_PCT)
        and sizes)

    return {
        "asin": product.get("asin"),
        "brand": (product.get("brand") or "unknown").strip(),
        "parent_asin": product.get("parentAsin") or "",
        "pack": pack,
        "price_usd": price,
        "avg90_usd": avg90,
        "unit_price_usd": unit_now,
        "unit_avg90_usd": unit_avg,
        "oos90_pct": oos,
        "sizes": "|".join(sorted(sizes)),
        "color": (product.get("color") or "").strip(),
        "qualifies": int(qualifies),
        "title": (product.get("title") or "")[:110],
    }


BRAND_FIELDS = ("brand", "qualifying_variants", "distinct_colors",
                "sizes_covered", "full_xs_xl", "worst_unit_usd",
                "best_unit_usd", "median_pack", "meets_brief",
                "b2g1_margin_worst_pct", "b3g2_margin_worst_pct")


def _rollup(variants, ceiling, min_colors):
    by_brand = collections.defaultdict(list)
    for row in variants:
        if row["qualifies"]:
            by_brand[row["brand"]].append(row)

    out = []
    for brand, rows in by_brand.items():
        colors = {r["color"].lower() for r in rows if r["color"]}
        sizes = set()
        for row in rows:
            sizes |= set(row["sizes"].split("|")) if row["sizes"] else set()
        covered, full = size_coverage(sizes)
        units = [r["unit_avg90_usd"] for r in rows if r["unit_avg90_usd"] is not None]
        if not units:
            continue
        worst = max(units)
        packs = sorted(r["pack"] for r in rows)

        out.append({
            "brand": brand,
            "qualifying_variants": len(rows),
            "distinct_colors": len(colors),
            "sizes_covered": "|".join(s for s in CORE_SIZES if s in covered),
            "full_xs_xl": int(full),
            "worst_unit_usd": round(worst, 4),
            "best_unit_usd": round(min(units), 4),
            "median_pack": packs[len(packs) // 2],
            # The brief: more than 10 colours, XS-XL, every variant clearing.
            "meets_brief": int(len(colors) >= min_colors and full
                               and worst <= ceiling),
            "b2g1_margin_worst_pct": round(
                100 * margin(*OFFERS["b2g1"], worst), 2),
            "b3g2_margin_worst_pct": round(
                100 * margin(*OFFERS["b3g2"], worst), 2),
        })

    out.sort(key=lambda r: (-r["meets_brief"], -r["distinct_colors"],
                            r["worst_unit_usd"]))
    return out


def _report(brands, variants, ceiling, offer, args):
    qualifying = [v for v in variants if v["qualifies"]]
    print("%d of %d variants clear $%.4f per unit on their 90-day average."
          % (len(qualifying), len(variants), ceiling))
    winners = [b for b in brands if b["meets_brief"]]

    if not winners:
        print("\nNo supplier meets the brief (>=%d colours, XS-XL, every variant"
              " clearing $%.4f per unit)." % (args.min_colors, ceiling))
        if brands:
            print("\nClosest suppliers by colour count:")
            _print_brands(brands[:8])
        return

    print("\n%d supplier(s) meet the brief:" % len(winners))
    _print_brands(winners)


def _print_brands(brands):
    header = ("%-22s %5s %7s %-11s %9s %9s %8s"
              % ("brand", "vars", "colors", "sizes", "worst/u", "best/u", "b3g2%"))
    print(header)
    print("-" * len(header))
    for row in brands:
        print("%-22s %5d %7d %-11s %9.2f %9.2f %8.1f"
              % (row["brand"][:22], row["qualifying_variants"],
                 row["distinct_colors"], row["sizes_covered"] or "-",
                 row["worst_unit_usd"], row["best_unit_usd"],
                 row["b3g2_margin_worst_pct"]))


def _write(rows, fields, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print("Wrote %s (%d rows)" % (path, len(rows)))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--key", help="Keepa API key (default: $KEEPA_API_KEY)")
    common.add_argument("--dry-run", action="store_true")
    common.add_argument("--target", type=float, default=0.85,
                        help="margin target as a decimal (default 0.85)")
    common.add_argument("--out-dir", default=".")

    survey = sub.add_parser("survey", parents=[common],
                            help="count market depth per margin target (cheap)")
    survey.set_defaults(func=cmd_survey)

    hunt = sub.add_parser("hunt", parents=[common],
                          help="pull candidates and roll up by brand")
    hunt.add_argument("--limit", type=int, default=400)
    hunt.add_argument("--min-colors", type=int, default=10)
    hunt.set_defaults(func=cmd_hunt)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except KeepaError as error:
        print("Error: %s" % error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
