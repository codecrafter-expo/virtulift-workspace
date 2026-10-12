"""Amazon legging sourcing pipeline: discover candidates, qualify by durability.

Two stages, deliberately separate because they cost very different amounts.

  discover  Product Finder. Pushes the price-durability test into the query
            itself, so clearance listings are rejected before we pay to read
            them. 10 tokens plus 1 per 100 ASINs -- a 2,000-ASIN sweep costs
            about 30 tokens.
  qualify   Per-ASIN price history, 1 token each, scored by durability.py.
            Run it on the discover output, not on a raw search.

Bulk rows go to CSV on disk, never into an agent's context window.

Examples
  python sourcing.py discover --dry-run
  python sourcing.py discover --limit 2000 --out candidates_keepa.csv
  python sourcing.py qualify --seeds seeds.csv --out qualified.csv
  python sourcing.py qualify --asins B0F79VMRCJ,B0CBS1RSBD --days 90
"""
import argparse
import csv
import os
import sys

from durability import (DEFAULT_CAP, DEFAULT_OOS_MAX, DEFAULT_TARGET,
                        parse_pair_history, score_asin, write_rows)
from keepa_client import KeepaClient, KeepaError

# Keepa csv index 1 is NEW -- the lowest new-condition offer, which is what we
# would actually pay. Index 0 (AMAZON) misses third-party sellers entirely, and
# most of our candidates are third-party.
CSV_NEW = 1
CSV_AMAZON = 0

# Clothing, Shoes & Jewelry on amazon.com. Verify against /category before a
# large run; Amazon renumbers nodes and a wrong node silently returns nothing.
ROOT_CATEGORY_CLOTHING = 7141123011

DEFAULT_KEYWORDS = "leggings women high waisted"


def build_selection(args):
    """Translate sourcing gates into a Keepa Product Finder selection.

    The durability test lives here: avg90 inside the cap is what makes a price
    real, and a current price far below that average is the clearance signal.
    """
    cap_cents = int(round(args.cap * 100))
    selection = {
        "title": args.keywords,
        "rootCategory": args.category,
        # The 90-day average must itself be affordable. This single filter is
        # what excludes clearance listings whose current price looks cheap.
        "avg90_NEW_lte": cap_cents,
        # And it must still be buyable now.
        "current_NEW_lte": cap_cents,
        "current_NEW_gte": 100,          # drop $0/$1 data errors and accessories
        # Chronically out-of-stock sizes are not a supply chain.
        "outOfStockPercentage90_NEW_lte": int(round(args.oos_max)),
        "sort": [["current_SALES", "asc"]],
    }
    if args.max_discount is not None:
        # Reject anything currently more than N% below its own 90-day average:
        # that is a promotion we cannot count on repeating.
        selection["deltaPercent90_NEW_lte"] = int(round(args.max_discount))
    if args.min_reviews:
        selection["current_COUNT_REVIEWS_gte"] = args.min_reviews
    if args.exclude:
        # Keepa excludes a string filter's keywords with a leading marker.
        selection["title"] = "%s %s" % (
            selection["title"],
            " ".join("✜" + word for word in args.exclude.split(",")))
    return selection


def read_asins(path):
    """Read ASINs from a CSV with an `asin` column, or a plain one-per-line list."""
    asins, extra = [], {}
    with open(path, newline="", encoding="utf-8-sig") as handle:
        sample = handle.read(2048)
        handle.seek(0)
        if "," in sample or "asin" in sample.lower():
            reader = csv.DictReader(handle)
            field = None
            for name in reader.fieldnames or []:
                if name and name.strip().lower() == "asin":
                    field = name
                    break
            if field is None:
                raise KeepaError("%s has no 'asin' column" % path)
            for row in reader:
                asin = (row.get(field) or "").strip().upper()
                if asin:
                    asins.append(asin)
                    extra[asin] = {k: v for k, v in row.items()
                                   if k and k.strip().lower() != "asin"}
        else:
            for line in handle:
                asin = line.strip().upper()
                if asin and not asin.startswith("#"):
                    asins.append(asin)
    return asins, extra


def first_price_history(product):
    """NEW price history, falling back to Amazon's own offer when absent."""
    arrays = product.get("csv") or []

    def at(index):
        return arrays[index] if len(arrays) > index else None

    points = parse_pair_history(at(CSV_NEW))
    if not points:
        points = parse_pair_history(at(CSV_AMAZON))
    return points


def variation_attributes(product):
    """Pull size/colour out of a child ASIN's variation attributes, if present."""
    found = {}
    for attribute in product.get("attributes") or []:
        name = (attribute.get("dimension") or "").lower()
        if name in ("size", "color", "colour"):
            found["color" if name == "colour" else name] = attribute.get("value")
    return found


def cmd_discover(args):
    client = KeepaClient(key=args.key, dry_run=args.dry_run)
    selection = build_selection(args)
    print("Selection: price cap $%.2f, out-of-stock <= %.0f%%, category %s"
          % (args.cap, args.oos_max, args.category))
    print("Keywords: %s" % selection["title"])
    asins = client.find_all(selection, limit=args.limit, per_page=args.per_page)

    if args.dry_run:
        print("\nDry run: no request sent, no tokens spent.")
        print("Would collect up to %d ASINs, costing roughly %d tokens."
              % (args.limit, 10 + args.limit // 100))
        return 0

    print("\nCollected %d unique ASINs. Tokens left: %s (spent %d)"
          % (len(asins), client.tokens_left, client.tokens_consumed_total))
    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["asin", "source"])
        for asin in asins:
            writer.writerow([asin, "keepa_product_finder"])
    print("Wrote %s" % args.out)
    return 0


def cmd_qualify(args):
    client = KeepaClient(key=args.key, dry_run=args.dry_run)

    extra = {}
    if args.asins:
        asins = [a.strip().upper() for a in args.asins.split(",") if a.strip()]
    elif args.seeds:
        asins, extra = read_asins(args.seeds)
    else:
        raise KeepaError("Pass --seeds FILE or --asins A,B,C")

    print("Qualifying %d ASINs over %d days (target $%.2f, cap $%.2f)"
          % (len(asins), args.days, args.target, args.cap))
    if args.dry_run:
        list(client.products(asins, stats_days=args.days,
                             with_variations=args.with_variations))
        cost = len(asins) + (len(asins) * 6 if args.with_variations else 0)
        print("\nDry run: no tokens spent. Would cost about %d tokens." % cost)
        return 0

    rows, missing = [], []
    for product in client.products(asins, stats_days=args.days,
                                   with_variations=args.with_variations):
        asin = product.get("asin")
        points = first_price_history(product)
        if not points:
            missing.append(asin)
        stats = product.get("stats") or {}
        oos = stats.get("outOfStockPercentage90")
        if isinstance(oos, list):        # Keepa returns per-type arrays
            oos = oos[CSV_NEW] if len(oos) > CSV_NEW else None
        if oos is not None and oos < 0:
            oos = None

        details = dict(extra.get(asin or "", {}))
        details.update(variation_attributes(product))
        rows.append(score_asin(
            asin, points, oos90_pct=oos, days=args.days,
            target=args.target, cap=args.cap, oos_max=args.oos_max,
            title=(product.get("title") or "")[:90],
            brand=product.get("brand") or details.get("brand") or "",
            parent_asin=product.get("parentAsin") or "",
            size=details.get("size", ""), color=details.get("color", "")))

    write_rows(rows, args.out)
    print("\nTokens left: %s (spent %d)"
          % (client.tokens_left, client.tokens_consumed_total))
    if missing:
        print("No price history for %d ASIN(s): %s"
              % (len(missing), ", ".join(filter(None, missing))[:200]))

    counts = {}
    for row in rows:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    print("\nVerdicts:")
    for verdict, count in sorted(counts.items(), key=lambda kv: -kv[1]):
        print("  %-16s %d" % (verdict, count))
    print("\nWrote %s (%d rows, ranked sourceable-first)" % (args.out, len(rows)))

    durable = [r for r in rows if r["verdict"] in ("DURABLE", "MARGINAL")]
    print("%d of %d ASINs are durably at or under the $%.2f cap."
          % (len(durable), len(rows), args.cap))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    # Shared flags live on the subcommands so they can be typed after the verb,
    # as in `sourcing.py discover --dry-run`.
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--key", help="Keepa API key (default: $KEEPA_API_KEY)")
    common.add_argument("--dry-run", action="store_true",
                        help="print the request and token estimate, spend nothing")
    common.add_argument("--cap", type=float, default=DEFAULT_CAP,
                        help="hard per-unit ceiling, USD (default %.2f)" % DEFAULT_CAP)
    common.add_argument("--target", type=float, default=DEFAULT_TARGET,
                        help="target per-unit cost, USD (default %.2f)" % DEFAULT_TARGET)
    common.add_argument("--oos-max", type=float, default=DEFAULT_OOS_MAX,
                        help="max 90-day out-of-stock percent (default %.0f)"
                             % DEFAULT_OOS_MAX)

    discover = sub.add_parser("discover", parents=[common],
                              help="find candidate ASINs (cheap)")
    discover.add_argument("--keywords", default=DEFAULT_KEYWORDS)
    discover.add_argument("--exclude", help="comma-separated title words to exclude")
    discover.add_argument("--category", type=int, default=ROOT_CATEGORY_CLOTHING)
    discover.add_argument("--limit", type=int, default=2000)
    discover.add_argument("--per-page", type=int, default=100)
    discover.add_argument("--min-reviews", type=int, default=0)
    discover.add_argument("--max-discount", type=float, default=35.0,
                          help="reject listings this %% below their 90-day average")
    discover.add_argument("--out", default="candidates_keepa.csv")
    discover.set_defaults(func=cmd_discover)

    qualify = sub.add_parser("qualify", parents=[common],
                             help="score ASINs on price durability")
    qualify.add_argument("--seeds", help="CSV with an 'asin' column, or a flat list")
    qualify.add_argument("--asins", help="comma-separated ASINs")
    qualify.add_argument("--days", type=int, default=90)
    qualify.add_argument("--with-variations", action="store_true",
                         help="also request offers to expose child ASINs (+6 tokens each)")
    qualify.add_argument("--out", default="qualified.csv")
    qualify.set_defaults(func=cmd_qualify)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except KeepaError as error:
        print("Error: %s" % error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
