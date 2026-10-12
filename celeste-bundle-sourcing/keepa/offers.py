"""Bundle margin maths and Amazon pack parsing for the Celeste legging offers.

The arithmetic that governs everything here: a Buy-N-Get-M-Free offer bills for
the paid units but *ships* all of them, so the cost base is the shipped count.

  Buy 2 Get 1 Free   pay 2 of 3 at $49.95  ->  $99.90 revenue, 3 units shipped
  Buy 3 Get 2 Free   pay 3 of 5 at $49.95  -> $149.85 revenue, 5 units shipped

At an 85% margin target that leaves $14.985 of COGS across three units, or
$22.4775 across five -- $5.00 and $4.50 per legging landed. Single retail
leggings on Amazon do not reach that, so pack listings (where the per-unit price
is the pack price divided by its item count) are the only candidates that can.
"""
import re

UNIT_PRICE = 49.95

# name -> (revenue, units shipped)
OFFERS = {
    "b2g1": (round(2 * UNIT_PRICE, 2), 3),
    "b3g2": (round(3 * UNIT_PRICE, 2), 5),
}

# Shopify Payments standard US card rate, used only when fees are requested.
# Confirm actual rates per leg from transactions.fees[] before quoting net margin.
SHOPIFY_PCT = 0.029
SHOPIFY_FIXED = 0.30


def max_unit_cost(revenue, units, target_margin, payment_pct=0.0, fixed_fee=0.0,
                  returns_pct=0.0, extra_cost=0.0):
    """Highest per-unit landed cost that still clears `target_margin`.

    contribution = R - units*c - payment_pct*R - fixed_fee - returns_pct*R - extra
    Solving contribution >= target_margin * R for c.
    """
    if units <= 0:
        raise ValueError("units must be positive")
    budget = (revenue * (1.0 - target_margin - payment_pct - returns_pct)
              - fixed_fee - extra_cost)
    return budget / units


def margin(revenue, units, unit_cost, payment_pct=0.0, fixed_fee=0.0,
           returns_pct=0.0, extra_cost=0.0):
    """Margin on booked revenue at a given per-unit landed cost."""
    if revenue <= 0:
        raise ValueError("revenue must be positive")
    contribution = (revenue - units * unit_cost - payment_pct * revenue
                    - fixed_fee - returns_pct * revenue - extra_cost)
    return contribution / revenue


def offer_budgets(target_margin=0.85, with_fees=False, returns_pct=0.0):
    """Per-unit cost ceiling for each offer, as {offer: ceiling}."""
    pct = SHOPIFY_PCT if with_fees else 0.0
    fixed = SHOPIFY_FIXED if with_fees else 0.0
    return {name: round(max_unit_cost(revenue, units, target_margin, pct, fixed,
                                      returns_pct), 4)
            for name, (revenue, units) in OFFERS.items()}


def binding_budget(target_margin=0.85, with_fees=False, returns_pct=0.0):
    """The tighter of the two offer ceilings -- what a SKU must actually clear.

    A SKU eligible for both promotions has to survive the harsher one, which is
    always Buy 3 Get 2 because it ships five units against three paid.
    """
    budgets = offer_budgets(target_margin, with_fees, returns_pct)
    offer = min(budgets, key=lambda name: budgets[name])
    return offer, budgets[offer]


# -- pack parsing ------------------------------------------------------------
# Amazon titles state pack counts inconsistently: "4 Pack", "Pack of 3",
# "3-Pack", "2 Pairs". Keepa's numberOfItems/packageQuantity are often 1 even on
# a genuine multipack, so the title is parsed and the larger count wins.
_PACK_PATTERNS = (
    re.compile(r"\bpack\s+of\s+(\d{1,2})\b", re.I),
    re.compile(r"\b(\d{1,2})\s*[-‐‑‒– ]?\s*pack\b", re.I),
    re.compile(r"\b(\d{1,2})\s*[-‐‑‒– ]?\s*(?:pairs?|pcs|pieces|count|ct)\b", re.I),
    re.compile(r"\bset\s+of\s+(\d{1,2})\b", re.I),
)
MAX_PLAUSIBLE_PACK = 12


def pack_count_from_title(title):
    """Pack size stated in a title, or None. Ignores implausible counts."""
    if not title:
        return None
    best = None
    for pattern in _PACK_PATTERNS:
        for match in pattern.finditer(title):
            try:
                value = int(match.group(1))
            except (TypeError, ValueError):
                continue
            if 1 <= value <= MAX_PLAUSIBLE_PACK:
                best = value if best is None else max(best, value)
    return best


def pack_count(product):
    """Best available pack size for a Keepa product object.

    Takes the largest credible signal among the title, numberOfItems and
    packageQuantity. Amazon under-reports far more often than it over-reports,
    and under-reporting is the dangerous direction: it inflates per-unit cost
    and would wrongly reject a viable pack.
    """
    candidates = [pack_count_from_title(product.get("title"))]
    for field in ("numberOfItems", "packageQuantity"):
        value = product.get(field)
        if isinstance(value, int) and 1 <= value <= MAX_PLAUSIBLE_PACK:
            candidates.append(value)
    credible = [c for c in candidates if c]
    return max(credible) if credible else 1


def unit_price(total_price, pack):
    """Per-legging price for a pack listing."""
    if total_price is None:
        return None
    if not pack or pack < 1:
        pack = 1
    return round(total_price / pack, 4)


# -- size normalisation ------------------------------------------------------
CORE_SIZES = ("XS", "S", "M", "L", "XL")

_SIZE_ALIASES = {
    "X-SMALL": "XS", "XSMALL": "XS", "EXTRA SMALL": "XS", "XS": "XS",
    "SMALL": "S", "S": "S",
    "MEDIUM": "M", "M": "M",
    "LARGE": "L", "L": "L",
    "X-LARGE": "XL", "XLARGE": "XL", "EXTRA LARGE": "XL", "XL": "XL", "1X": "XL",
}


def normalise_sizes(raw):
    """Size label to the core sizes it covers.

    Grouped labels are the norm in this price band: "Small-Medium" genuinely
    covers S and M, so it counts for both. Plus sizes beyond XL are dropped,
    since the brief asks for XS-XL.
    """
    if not raw:
        return set()
    text = str(raw).upper().replace("_", " ").strip()

    # Whole-label match first. "X-LARGE" is one size, not a range: splitting it
    # on the hyphen would yield "LARGE" and silently record it as L.
    if text in _SIZE_ALIASES:
        return {_SIZE_ALIASES[text]}

    # Only then treat separators as a range, for labels like "Small-Medium"
    # or "L/XL", which genuinely cover both sizes.
    found = set()
    for part in re.split(r"[/,&]|\s+TO\s+|\s*-\s*", text):
        part = part.strip()
        if part in _SIZE_ALIASES:
            found.add(_SIZE_ALIASES[part])
    return found


def size_coverage(sizes):
    """Which of XS-XL a set of normalised sizes covers, and whether it is full."""
    covered = {s for s in sizes if s in CORE_SIZES}
    return covered, len(covered) == len(CORE_SIZES)
