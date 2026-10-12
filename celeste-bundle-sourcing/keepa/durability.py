"""Price-durability scoring for Amazon child ASINs; pure functions, no network.

The gap this closes: a single price reading cannot tell a durable $7.99 from a
clearance spike. RESEARCH.md recorded one sports bra at $3.99 in XS and $18.90 in
M and could not prove which was the real sourcing cost. A 90-day average does.

Keepa encodes prices as integers in cents and uses -1 for "no offer in this
interval". History arrays append only when a value changes, so a naive mean over
data points overweights volatile days. Averages here are time-weighted.
"""
import csv as _csv
from datetime import datetime, timezone

KEEPA_EPOCH_MINUTES = 21564000
MINUTES_PER_DAY = 1440
NOT_AVAILABLE = -1

# Sourcing gates, from Desktop/celeste-fulfillment-queue: $10 target, $12 hard cap.
DEFAULT_TARGET = 10.00
DEFAULT_CAP = 12.00
DEFAULT_OOS_MAX = 20.0

VERDICTS = (
    "DURABLE",          # 90-day average and current price both inside the cap
    "MARGINAL",         # durable, but current price sits between target and cap
    "PRICED_UP",        # 90-day average is fine, current offer is above the cap
    "CLEARANCE_SPIKE",  # cheap right now, normally above the cap -- do not source
    "OVER_CAP",         # durable price is simply too high
    "UNSTABLE_STOCK",   # out of stock too often to source reliably
    "UNKNOWN",          # insufficient data to judge
)


def decode_price(cents):
    """Keepa cents to dollars. -1 and None both mean no offer existed."""
    if cents is None or cents == NOT_AVAILABLE:
        return None
    return cents / 100.0


def keepa_minutes_to_datetime(minutes):
    """Keepa time is minutes since 2011-01-01 UTC, offset 21564000."""
    return datetime.fromtimestamp((minutes + KEEPA_EPOCH_MINUTES) * 60, tz=timezone.utc)


def datetime_to_keepa_minutes(moment):
    return int(moment.timestamp() // 60) - KEEPA_EPOCH_MINUTES


def parse_pair_history(flat):
    """[t, v, t, v, ...] to [(t, v), ...]. A null history yields []."""
    if not flat:
        return []
    return [(flat[i], flat[i + 1]) for i in range(0, len(flat) - 1, 2)]


def time_weighted_average(points, window_start, window_end):
    """Average value over [window_start, window_end), weighted by duration held.

    Each point's value holds until the next point. Intervals whose value is -1
    (no offer) are excluded from both the total and the weight, so the result is
    the average price *while purchasable* rather than a figure dragged down by
    out-of-stock gaps. Returns (average_or_None, in_stock_fraction).
    """
    if window_end <= window_start:
        raise ValueError("window_end must be after window_start")
    if not points:
        return None, 0.0

    points = sorted(points)
    span = window_end - window_start
    weighted = 0.0
    in_stock_minutes = 0

    for index, (start, value) in enumerate(points):
        stop = points[index + 1][0] if index + 1 < len(points) else window_end
        # Clamp the interval this value covers to the requested window.
        low = max(start, window_start)
        high = min(stop, window_end)
        if high <= low or value == NOT_AVAILABLE:
            continue
        held = high - low
        weighted += value * held
        in_stock_minutes += held

    if in_stock_minutes == 0:
        return None, 0.0
    return weighted / in_stock_minutes, in_stock_minutes / span


def current_value(points):
    """Latest value, or None when the latest reading is 'no offer'."""
    if not points:
        return None
    latest = max(points)[1]
    return None if latest == NOT_AVAILABLE else latest


def classify(current, avg90, oos90_pct, target=DEFAULT_TARGET, cap=DEFAULT_CAP,
             oos_max=DEFAULT_OOS_MAX):
    """Verdict for one child ASIN. Prices in dollars, oos90_pct in percent.

    Precedence is deliberate: stock reliability is checked before price, because
    a size we cannot buy has no sourcing cost at any price.
    """
    if current is None and avg90 is None:
        return "UNKNOWN"
    if oos90_pct is not None and oos90_pct >= oos_max:
        return "UNSTABLE_STOCK"
    if avg90 is None or current is None:
        return "UNKNOWN"
    if avg90 > cap:
        # Cheap today but dear on average is exactly the trap worth naming.
        return "CLEARANCE_SPIKE" if current <= target else "OVER_CAP"
    if current > cap:
        return "PRICED_UP"
    if current <= target:
        return "DURABLE"
    return "MARGINAL"


def discount_vs_average(current, avg90):
    """Percent the current price sits below its 90-day average. None if unknown."""
    if current is None or not avg90:
        return None
    return round((avg90 - current) / avg90 * 100.0, 2)


def score_asin(asin, points_new, oos90_pct=None, now_minutes=None, days=90,
               target=DEFAULT_TARGET, cap=DEFAULT_CAP, oos_max=DEFAULT_OOS_MAX,
               **extra):
    """Decode one ASIN's price history into a ranked, explainable row."""
    if now_minutes is None:
        now_minutes = datetime_to_keepa_minutes(datetime.now(timezone.utc))
    window_start = now_minutes - days * MINUTES_PER_DAY

    avg_cents, in_stock_fraction = time_weighted_average(
        points_new, window_start, now_minutes)
    current = decode_price(current_value(points_new))
    avg90 = None if avg_cents is None else round(avg_cents / 100.0, 2)

    # Prefer Keepa's own out-of-stock percentage; fall back to observed coverage.
    if oos90_pct is None and points_new:
        oos90_pct = round((1.0 - in_stock_fraction) * 100.0, 2)

    row = {
        "asin": asin,
        "current_usd": current,
        "avg90_usd": avg90,
        "oos90_pct": oos90_pct,
        "discount_vs_avg90_pct": discount_vs_average(current, avg90),
        "verdict": classify(current, avg90, oos90_pct, target, cap, oos_max),
        "observations": len(points_new),
    }
    row.update(extra)
    return row


# Ranking: sourceable rows first, cheapest durable average first within a verdict.
VERDICT_RANK = {name: index for index, name in enumerate(VERDICTS)}


def rank_rows(rows):
    def key(row):
        avg = row.get("avg90_usd")
        return (VERDICT_RANK.get(row.get("verdict"), 99),
                avg if avg is not None else float("inf"))
    return sorted(rows, key=key)


FIELDNAMES = ("asin", "verdict", "current_usd", "avg90_usd",
              "discount_vs_avg90_pct", "oos90_pct", "observations",
              "title", "brand", "parent_asin", "size", "color")


def write_rows(rows, path):
    """Write ranked rows to CSV; unknown extra keys are dropped, not crashed on."""
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = _csv.DictWriter(handle, fieldnames=FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        for row in rank_rows(rows):
            writer.writerow(row)
    return len(rows)
