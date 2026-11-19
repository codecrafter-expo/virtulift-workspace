"""Supplier catalogue for the Celeste V10 basket optimiser.

Every ASIN here was read from a supplier capture or from AutoDS's own live variant
list; none is guessed. Prices are the recorded observations, not fresh checkout quotes.

Celeste colours -> supplier colours (owner crosswalk, 2026-11-16):
    Black -> Black, Volcanic Ash -> Grey, Hot Fudge -> Brown,
    Evening Red -> Red/Wine/Burgundy, Grass Grey Green -> Green/Army Green, Carbon -> Blue/Navy
All items are the FULL LENGTH / Regular (ankle) style. Capri is never substituted.
"""
BK, HF, VA, CB, ER, GG = ("Black", "Hot Fudge", "Volcanic Ash",
                          "Carbon", "Evening Red", "Grass Grey Green")
COLOURS = [BK, HF, VA, CB, ER, GG]
SIZES = ["XS", "S", "M", "L", "XL", "2XL", "3XL", "4XL"]

# Banded suppliers (Walifrey singles, Leafigure 2-packs) use grouped sizes.
BAND = {"XS": "Small-Medium", "S": "Small-Medium", "M": "Small-Medium",
        "L": "Large-X-Large", "XL": "Large-X-Large", "2XL": "XX-Large",
        "3XL": "3X-Large", "4XL": "4X-Large"}
# Discrete suppliers (CHRLEISURE 4-packs, LZYVOO 6-packs) have per-size children.
DISCRETE = {"XS": "Small", "S": "Small", "M": "Medium", "L": "Large",
            "XL": "X-Large", "2XL": "XX-Large", "3XL": "3X-Large", "4XL": None}

# ---- Walifrey singles (B0CBS1RSBD family) -----------------------------------
# Read from AutoDS's live variant list, 2026-11-17. This is the guaranteed floor.
SINGLES = {
 BK: {"Small-Medium": ("B0CBS1RSBD", 7.99), "Large-X-Large": ("B0CBS423LL", 7.99),
      "XX-Large": ("B0CBS17C2D", 8.99), "3X-Large": ("B0FVSMZC4W", 9.99),
      "4X-Large": ("B0FVSLB3MT", 9.99)},
 VA: {"Small-Medium": ("B0CBS6N1SF", 9.99), "Large-X-Large": ("B0CBS1WKKB", 9.99),
      "XX-Large": ("B0CBS4LKXJ", 9.99), "4X-Large": ("B0FVSK4JJW", 9.99)},
 HF: {"Small-Medium": ("B0D97R33WW", 7.99), "Large-X-Large": ("B0D97Q17WR", 8.99),
      "XX-Large": ("B0D97RL3FM", 9.99), "3X-Large": ("B0FVSL6RXW", 9.99),
      "4X-Large": ("B0FVSNPY34", 9.99)},
 ER: {"Small-Medium": ("B0D97Z5ZT4", 9.99), "Large-X-Large": ("B0D97Z21S9", 9.99),
      "XX-Large": ("B0D97ZP6T9", 9.99)},
 GG: {"Small-Medium": ("B0D97RX9YZ", 9.99), "Large-X-Large": ("B0D97PM81C", 9.99),
      "XX-Large": ("B0D97Q34M6", 9.99)},
 CB: {"Small-Medium": ("B0CBT8GD3M", 9.99), "Large-X-Large": ("B0CBT8V717", 9.99),
      "XX-Large": ("B0CBT9R4FM", 9.99), "4X-Large": ("B0FVSL7S5H", 9.99)},
}
# Treated as not purchasable. AutoDS is holding these three, which reflects the
# supplier not having that size, so by owner decision (2026-11-17) the size cascade
# substitutes around them NOW rather than flagging an order for review.
#   B0FVSL6RXW  Brown 3X-Large
#   B0FVSNPY34  Brown 4X-Large
#   B0FVSL7S5H  Blue  4X-Large
# Clear an entry here the moment AutoDS releases it and rebuild the book; the
# cascade will go straight back to using the true size.
UNAVAILABLE = {"B0FVSL6RXW", "B0FVSNPY34", "B0FVSL7S5H"}
ON_HOLD = set(UNAVAILABLE)   # kept for reporting; routing uses UNAVAILABLE

# Stated fabric composition per supplier. Walifrey and Leafigure are the same blend,
# so a basket drawn from both is one fabric; CHRLEISURE and LZYVOO are a different one.
# Routing policy (owner, 2026-11-17) is CHEAPEST - mixing is allowed across families.
# This map only labels the result so cross-fabric parcels can be spotted.
# GYMGUN states 92% polyester / 8% spandex on its listing. Spandex and elastane are
# the same fibre under different names, so it joins the Walifrey/Leafigure family and
# adds no new blend - a GYMGUN + Walifrey parcel is one fabric, not two.
FABRIC = {"Walifrey": "92/8 poly-elastane", "Leafigure": "92/8 poly-elastane",
          "GYMGUN": "92/8 poly-elastane",
          "CHRLEISURE": "78/22 poly-spandex", "LZYVOO": "78/22 poly-spandex"}

# Size tiers, so "a band lower than ordered" is comparable across suppliers.
TIER = {"Small": 0, "Medium": 0, "Small-Medium": 0,
        "Large": 1, "X-Large": 1, "Large-X-Large": 1,
        "XX-Large": 2, "3X-Large": 3, "4X-Large": 4}
NOMINAL_TIER = {"XS": 0, "S": 0, "M": 0, "L": 1, "XL": 1, "2XL": 2, "3XL": 3, "4XL": 4}


def cascade(available, size):
    """Owner's size cascade, 2026-11-17, applied to ANY supplier.

    Use the ordered size when the supplier has it. Otherwise step down:
    4XL -> 3X-Large -> XX-Large, and 3XL -> XX-Large. Returns None only if the
    supplier has nothing at or below the ordered size.
    """
    want = NOMINAL_TIER[size]
    exact = {0: ["Small-Medium", "Small", "Medium"], 1: ["Large-X-Large", "Large", "X-Large"],
             2: ["XX-Large"], 3: ["3X-Large"], 4: ["4X-Large"]}
    # the ordered tier first, then each lower tier down to XX-Large
    for tier in [want] + [t for t in (3, 2) if t < want]:
        for name in exact[tier]:
            if name in available:
                # discrete suppliers split tier 0 and 1 into two sizes; pick the right one
                if tier == 0 and size in ("XS", "S") and "Small" in available:
                    return "Small" if "Small-Medium" not in available else "Small-Medium"
                if tier == 0 and size == "M" and "Medium" in available:
                    return "Medium" if "Small-Medium" not in available else "Small-Medium"
                if tier == 1 and size == "L" and "Large" in available:
                    return "Large" if "Large-X-Large" not in available else "Large-X-Large"
                if tier == 1 and size == "XL" and "X-Large" in available:
                    return "X-Large" if "Large-X-Large" not in available else "Large-X-Large"
                return name
    return None


def single_band(colour, size):
    """The cascade applied to Walifrey singles - the guaranteed floor.

    Bands whose ASIN is UNAVAILABLE are skipped, so the cascade steps past a size
    the supplier cannot actually deliver instead of routing an order into it.
    """
    usable = {band for band, (asin, _) in SINGLES[colour].items() if asin not in UNAVAILABLE}
    return cascade(usable, size)

# ---- Leafigure 2-packs (Regular/ankle), bands only --------------------------
TWO_PACKS = [
 ("2x Black",              [BK, BK], {"Small-Medium": ("B0D6B1RTF4", 12.99), "Large-X-Large": ("B0D6B1PGNH", 13.99), "XX-Large": ("B0D69X35QQ", 14.99)}),
 ("2x Volcanic Ash",       [VA, VA], {"Small-Medium": ("B0GYX6BKYC", 14.99), "Large-X-Large": ("B0GYWV17Y1", 14.99), "XX-Large": ("B0GYYJQ5KC", 14.99)}),
 ("2x Carbon",             [CB, CB], {"Small-Medium": ("B0GYX2NGRC", 14.99), "Large-X-Large": ("B0GYX3BZXT", 14.99), "XX-Large": ("B0GYX635G9", 14.99)}),
 ("2x Hot Fudge",          [HF, HF], {"Small-Medium": ("B0GYX2KG16", 14.99), "Large-X-Large": ("B0GYYLJ8C6", 14.99), "XX-Large": ("B0GYX8RC76", 14.99)}),
 ("2x Grass Grey Green",   [GG, GG], {"Small-Medium": ("B0GYYRTSTB", 14.99), "Large-X-Large": ("B0GYYFBN1L", 14.99), "XX-Large": ("B0GYX2KSLB", 14.99)}),
 ("Black + Volcanic Ash",  [BK, VA], {"Small-Medium": ("B0DG28932G", 14.99), "Large-X-Large": ("B0DG24M3VB", 14.99), "XX-Large": ("B0DG2DSY4Z", 14.99)}),
 ("Black + Carbon",        [BK, CB], {"Small-Medium": ("B0DG27B6M6", 14.99), "Large-X-Large": ("B0DG28C7C2", 14.99), "XX-Large": ("B0DG2NGFBJ", 14.99)}),
 ("Black + Hot Fudge",     [BK, HF], {"Small-Medium": ("B0DG22GYB6", 14.99), "Large-X-Large": ("B0DG29X95G", 14.99), "XX-Large": ("B0DG22WRXG", 14.99)}),
 ("Black + Grass Grey Green",[BK, GG],{"Small-Medium": ("B0F1CN2GWF", 14.99), "Large-X-Large": ("B0F1CQM3Z4", 14.99), "XX-Large": ("B0F1CNYQW6", 14.99)}),
 ("Black + Evening Red",   [BK, ER], {"Small-Medium": ("B0GYWPTSC7", 14.99), "Large-X-Large": ("B0GYWXSGB4", 14.99), "XX-Large": ("B0GYWZT7N6", 14.99)}),
]
# ---- CHRLEISURE 4-packs, discrete sizes -------------------------------------
FOUR_PACKS = [
 ("4x Black",      [BK, BK, BK, BK], 24.99, {"Small":"B0H98GLJXT","Medium":"B0H98L6DFS","Large":"B0H98NXG6R","X-Large":"B0H98D4XTV","XX-Large":"B0H98LQG7S"}),
 ("BK+VA+CB+ER",   [BK, VA, CB, ER], 19.99, {"Small":"B0H98D5V24","Medium":"B0H98L3S1Y","Large":"B0H98PL5LQ","X-Large":"B0H98MK7XL","XX-Large":"B0H989RV3T"}),
 ("BK+VA+CB+GG",   [BK, VA, CB, GG], 24.99, {"Small":"B0H98GF9P9","Medium":"B0H991JPW6","Large":"B0H98NVNVP","X-Large":"B0H991W461","XX-Large":"B0H98NYC46"}),
 ("BK+CB+HF+ER",   [BK, CB, HF, ER], 24.99, {"Small":"B0HKMSCNDW","Medium":"B0HKMV5WMV","Large":"B0HKMVL47L","X-Large":"B0HKMQPJZF","XX-Large":"B0HKN417G8"}),
]
# ---- GYMGUN 3-packs (Full Length only), bands ------------------------------
# Prices read from AutoDS 2026-11-18, not modelled. The listing also carries a
# "Capri with Pockets" fit type - 30 of its 103 children - which is NEVER usable.
# Only these seven colour triples map onto the Celeste six; the other 18 contain a
# colour Celeste does not sell, and a fixed pack is useless unless every colour maps.
# Mix 18's "a Green" was ambiguous on the listing and the owner confirmed it as
# Grass Grey Green (2026-11-18).
THREE_PACKS = [
 # No 4X-Large. The listing stops at 3X-Large: checked on Amazon 2026-11-19, its
 # size picker offers Small-Medium, Large-X-Large, XX-Large, 3X-Large and nothing
 # more. The "4X-Large": B0F1XLG8YR entry that used to sit here was a phantom -
 # that ASIN redirects to the parent B0GF7KHPX9 rather than naming a 4X-Large
 # child, which is why AutoDS resolved it to B0GF7KHPX9 and then held the row.
 # 62 baskets were routing 4XL here and could never have been bought. Removing
 # the band lets cascade() do its job: 4XL steps down to 3X-Large, which IS in
 # stock and buyable (B0F1XLKBXN, verified with an Add to Cart button).
 ("3x Black",                 [BK,BK,BK], {"Small-Medium": ("B0DL9W32B5", 19.99), "Large-X-Large": ("B0DHPSN5M7", 19.99), "XX-Large": ("B0F1MQWY9K", 19.99), "3X-Large": ("B0F1XLKBXN", 21.59)}),
 ("2x Black + Volcanic Ash",  [BK,BK,VA], {"Small-Medium": ("B0DKY6MFWX", 19.99), "Large-X-Large": ("B0D5CWNQTF", 19.99), "XX-Large": ("B0F1XJ78SY", 19.99)}),
 ("BK+VA+CB",                 [BK,VA,CB], {"Small-Medium": ("B0DK2LS46L", 19.99), "Large-X-Large": ("B0D5D1PL4R", 19.99), "XX-Large": ("B0DJXSLH22", 19.99)}),
 ("BK+VA+ER",                 [BK,VA,ER], {"Small-Medium": ("B0F1XLQT5X", 19.99), "Large-X-Large": ("B0D5CXBVKR", 19.99), "XX-Large": ("B0F23N42HY", 19.99)}),
 ("BK+VA+GG",                 [BK,VA,GG], {"Small-Medium": ("B0DKY7G61D", 19.99), "Large-X-Large": ("B0D93X97DC", 19.99), "XX-Large": ("B0F1XL8LST", 19.99)}),
 ("BK+VA+HF",                 [BK,VA,HF], {"Small-Medium": ("B0F59649H1", 19.99), "Large-X-Large": ("B0F59HVZB4", 19.99), "XX-Large": ("B0F59FH8N1", 19.99)}),
 ("BK+ER+GG",                 [BK,ER,GG], {"Small-Medium": ("B0F9P28GV1", 19.99), "Large-X-Large": ("B0F9NYZ5S3", 19.99), "XX-Large": ("B0F9P1PGLD", 17.99)}),
]
# ---- LZYVOO 6-packs, discrete sizes -----------------------------------------
# Prices re-read from AutoDS 2026-11-18. They had RISEN since this file was written:
# 41.39 -> 45.99 and 35.99 -> 39.99, between $4.00 and $4.60 a pack. The old figures
# made six-packs look cheaper than they are, so anything costed before this date on
# a six-pack basket understated what it would actually have cost to buy.
SIX_PACKS = [
 ("6x Black",      [BK]*6,              45.99, {"Small":"B0DHG8LHF3","Medium":"B0DHG8RQ78","Large":"B0DHGCB4H6","X-Large":"B0DHG8X7K4","XX-Large":"B0DHG8HX91","3X-Large":"B0DHG9M1X3"}),
 ("3BK+VA+CB+HF",  [BK,BK,BK,VA,CB,HF], 45.99, {"Small":"B0F1CXRZ6T","Medium":"B0F1D3Q73B","Large":"B0F1D3QGTF","X-Large":"B0F1D3MWZM","XX-Large":"B0F1D44P1T","3X-Large":"B0F1D3XHPL"}),
 ("2BK+2VA+2CB",   [BK,BK,VA,VA,CB,CB], 45.99, {"Small":"B0F1CZB297","Medium":"B0F1D3K8GD","Large":"B0F1D1BK6X","X-Large":"B0F1CXR8RN","XX-Large":"B0F1D5L8YM","3X-Large":"B0F1D4C4VY"}),
 ("All Colours",   [BK,VA,CB,ER,GG,HF], 39.99, {"Small":"B0DHG8SR94","Medium":"B0DHG6WYJY","Large":"B0DHG8THCB","X-Large":"B0DHGBBJSZ","XX-Large":"B0DHGCKBWN","3X-Large":"B0DHG6XY6C"}),
]
