"""Rewrite a sports-bra order into the ONE three-pack the supplier actually sells.

    python -I bra_rewrite.py <order.json>

The leggings need an optimiser because a bundle of N garments can be filled
many ways. The bras need none: the offer IS a fixed trio. The customer picks
one of 13 colour combinations in one of 4 sizes, and Amazon sells exactly that
trio as one item. So the whole job is to replace the three customer bra lines
with the single pack line - and never, ever with three singles, which would buy
nine bras.

That is not a style preference. The fulfilment product is tagged
`fixed-supplier-pack` and `pack-quantity-3`, and its SKU is the supplier ASIN,
so one line of it is one Amazon order.

Refusals, and why each is a stop rather than a guess
----------------------------------------------------
* a group that does not hold exactly 3 bras - a pack-quantity-3 offer that
  arrived with 2 or 4 is not a pack, and buying a trio for it would be wrong in
  both directions
* a colour trio and size with no pack variant - nothing to buy
* `_pack_asin` on the line disagreeing with the trio+size lookup - one of them
  describes a different pack, and committing either would be a coin toss
* a negative net

Each refusal leaves the order untouched and raises the six-hour alert, which is
the same contract the leggings rewrite keeps.
"""
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
INDEX = os.path.join(HERE, "BRA-INDEX.json")

PACK_SIZE = 3           # the offer is a trio; the product tag says so too

_doc = json.load(open(INDEX, encoding="utf-8"))
CUSTOMER_VARIANTS = {int(k): v for k, v in _doc["customerVariants"].items()}
PACKS = _doc["packs"]
BY_PACK_AND_SIZE = _doc["byPackAndSize"]
PACK_PRODUCT = _doc["packProduct"]


def _props(line):
    p = line.get("properties") or []
    if isinstance(p, dict):
        return {str(k): str(v) for k, v in p.items()}
    return {str(e.get("name")): str(e.get("value")) for e in p if isinstance(e, dict)}


def bra_lines(order):
    """Customer bra lines, with their net after discounts."""
    out = []
    for ln in order.get("line_items", []):
        vid = int(ln.get("variant_id") or 0)
        if vid not in CUSTOMER_VARIANTS:
            continue
        qty = int(ln.get("quantity") or 1)
        gross = float(ln.get("price") or 0) * qty
        disc = sum(float(d.get("amount") or 0)
                   for d in (ln.get("discount_allocations") or []))
        out.append({"id": ln.get("id"), "variantId": vid, "quantity": qty,
                    "net": round(gross - disc, 2), "props": _props(ln)})
    return out


def groups(order):
    """Bra lines grouped by the pack they were bought as."""
    g = collections.OrderedDict()
    for ln in bra_lines(order):
        p = ln["props"]
        key = (p.get("_pack_group") or p.get("_clx_bra_attempt")
               or p.get("_sb_set") or "unbundled")
        g.setdefault(key, []).append(ln)
    return g


def plan(order):
    gs = groups(order)
    if not gs:
        return {"ok": False, "why": "no sports-bra lines on this order"}

    removes, adds, packs = [], [], []
    for key, lines in gs.items():
        count = sum(l["quantity"] for l in lines)
        if count != PACK_SIZE:
            return {"ok": False,
                    "why": "bra group %s holds %d bra(s); the offer is a fixed "
                           "pack of %d" % (key, count, PACK_SIZE)}

        trio = {l["props"].get("_clx_bra_pack") for l in lines}
        size = {l["props"].get("_clx_bra_size") for l in lines}
        if len(trio) != 1 or len(size) != 1:
            return {"ok": False,
                    "why": "bra group %s disagrees about pack/size: %s %s"
                           % (key, sorted(trio), sorted(size))}
        trio, size = trio.pop(), size.pop()
        if not trio or not size:
            return {"ok": False,
                    "why": "bra group %s carries no _clx_bra_pack/_clx_bra_size" % key}

        asin = BY_PACK_AND_SIZE.get("%s|%s" % (trio, size))
        if not asin:
            return {"ok": False,
                    "why": "no bra pack for %s in size %s" % (trio, size)}

        # The storefront writes _pack_asin on newer orders. Where it is present
        # it must agree; where it is absent (orders before 2026-12-01) the
        # trio+size lookup stands alone.
        claimed = {l["props"].get("_pack_asin") for l in lines if l["props"].get("_pack_asin")}
        if claimed and claimed != {asin}:
            return {"ok": False,
                    "why": "PACK ASIN DISAGREES - line says %s, %s/%s resolves to %s"
                           % (sorted(claimed), trio, size, asin)}

        p = PACKS[asin]
        removes.extend(lines)
        adds.append({"asin": asin, "item": "%s (3-pack)" % p["trio"],
                     "quantity": 1,
                     "variantId": "gid://shopify/ProductVariant/%s" % p["variantId"],
                     "sku": asin, "substituted": False, "shipped": p["size"]})
        packs.append({"trio": p["trio"], "size": p["size"], "asin": asin})

    target = round(sum(r["net"] for r in removes), 2)
    if target < 0:
        return {"ok": False, "why": "bra lines net a negative total (%.2f)" % target}

    n = len(adds)
    base = int(round(target * 100)) // n
    rem = int(round(target * 100)) - base * n
    for i, a in enumerate(adds):
        cents = base + (rem if i == n - 1 else 0)
        a["chargeUSD"] = round(cents / 100.0, 2)
    assert abs(sum(a["chargeUSD"] for a in adds) - target) < 0.005

    return {"ok": True, "kind": "bra", "orderName": order.get("name"),
            "tier": "BRA3", "size": "/".join(sorted({p["size"] for p in packs})),
            "colourSet": " | ".join(p["trio"] for p in packs),
            "bundleCount": len(packs), "packs": packs,
            "removes": [{"id": r["id"], "variantId": r["variantId"],
                         "quantity": r["quantity"], "net": r["net"]} for r in removes],
            "adds": adds, "targetTotalUSD": target}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    p = plan(json.load(open(sys.argv[1], encoding="utf-8")))
    if not p["ok"]:
        print("REFUSED: %s" % p["why"])
        return 1
    print("order     : %s" % p["orderName"])
    print("packs     : %s" % p["colourSet"])
    print("customer paid for the bra lines: $%.2f" % p["targetTotalUSD"])
    for r in p["removes"]:
        print("   REMOVE variant %-16s qty %d  net $%.2f"
              % (r["variantId"], r["quantity"], r["net"]))
    for a in p["adds"]:
        print("   ADD    %-34s %-12s charge $%.2f"
              % (a["item"], a["asin"], a["chargeUSD"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
