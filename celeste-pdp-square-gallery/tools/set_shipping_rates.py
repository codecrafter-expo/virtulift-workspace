# -*- coding: utf-8 -*-
"""Make the General profile's US rates match what the V3 page promises.

    python tools/set_shipping_rates.py            # dry run + snapshot
    python tools/set_shipping_rates.py --write

Two changes, approved by the owner 2026-10-20:
  1. "Expedited (2 Business Days)"  $25.00 -> $9.99, so the page's Express option and the
     checkout agree. The page says $9.99 / 2 business days; this rate is already the only
     two-day one on the shop.
  2. Standard becomes free on every order, not only over $75. Today there are two Standard
     rates - $4.99 up to $74.99 and $0.00 from $75 - so the $75 condition is removed from
     the free one and the paid one is DEACTIVATED rather than deleted, which is reversible
     from the admin with one toggle.

This is the checkout, and it is store-wide: the General profile covers 500 variants, so
every product on it gets free standard shipping, not just the three test leggings. Scoping
it to the leggings instead would mean a separate delivery profile.

A snapshot of the zone goes to snapshots/ before anything is written.
"""
import argparse, io, json, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAPS = os.path.join(HERE, "snapshots")
PROFILE_NAME = "General profile"
ZONE_NAME = "Domestic"
EXPRESS_NAME = "Expedited (2 Business Days)"
NEW_EXPRESS = "9.99"

READ = """{ deliveryProfiles(first:10){ nodes{ id name default
  profileLocationGroups{ locationGroup{ id }
    locationGroupZones(first:20){ nodes{
      zone{ id name }
      methodDefinitions(first:25){ nodes{ id name active
        rateProvider{ ... on DeliveryRateDefinition { id price{ amount currencyCode } } }
        methodConditions{ id field operator
          conditionCriteria{ ... on MoneyV2 { amount currencyCode } } } } } } } } } } }"""

UPDATE = """mutation($id:ID!,$p:DeliveryProfileInput!){
  deliveryProfileUpdate(id:$id, profile:$p){
    profile{ id name } userErrors{ field message } } }"""


def find():
    for prof in gql(READ)["deliveryProfiles"]["nodes"]:
        if prof["name"] != PROFILE_NAME:
            continue
        for grp in prof["profileLocationGroups"]:
            for z in grp["locationGroupZones"]["nodes"]:
                if z["zone"]["name"] == ZONE_NAME:
                    return prof, grp, z
    raise SystemExit("could not find %r / %r" % (PROFILE_NAME, ZONE_NAME))


def money(m):
    p = (m.get("rateProvider") or {}).get("price")
    return p["amount"] if p else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    prof, grp, zone = find()
    methods = zone["methodDefinitions"]["nodes"]
    print("profile %s   zone %s   %d rates"
          % (prof["name"], zone["zone"]["name"], len(methods)))
    for m in methods:
        print("  %-30s %-8s active=%s  conditions=%d"
              % (m["name"][:30], money(m), m["active"], len(m["methodConditions"])))

    os.makedirs(SNAPS, exist_ok=True)
    snap = os.path.join(SNAPS, "shipping-general-domestic-before.json")
    io.open(snap, "w", encoding="utf-8").write(
        json.dumps({"profile": prof["id"], "zone": zone}, indent=1, ensure_ascii=False))
    print("snapshot -> %s" % os.path.relpath(snap, HERE))

    express = next((m for m in methods if m["name"] == EXPRESS_NAME), None)
    if not express:
        raise SystemExit("no rate named %r" % EXPRESS_NAME)

    standards = [m for m in methods if m["name"].lower().startswith("standard")]
    paid = [m for m in standards if (money(m) or "0") not in ("0.0", "0.00", "0")]
    free = [m for m in standards if (money(m) or "0") in ("0.0", "0.00", "0")]
    if len(free) != 1:
        raise SystemExit("expected exactly one free Standard rate, found %d" % len(free))
    free_rate = free[0]
    drop_conditions = [c["id"] for c in free_rate["methodConditions"]]

    print("\n-> %s  %s -> %s" % (EXPRESS_NAME, money(express), NEW_EXPRESS))
    print("-> free Standard: remove %d price condition(s), so it applies to every order"
          % len(drop_conditions))
    for m in paid:
        print("-> deactivate %r at %s (reversible from the admin)" % (m["name"], money(m)))
    print("\nNOTE: the General profile covers every variant on it, not just the leggings.")

    if not a.write:
        print("\nDRY RUN. nothing changed. re-run with --write")
        return

    updates = [{"id": express["id"],
                "rateDefinition": {"id": express["rateProvider"]["id"],
                                   "price": {"amount": NEW_EXPRESS, "currencyCode": "USD"}}}]
    for m in paid:
        updates.append({"id": m["id"], "active": False})

    payload = {
        "locationGroupsToUpdate": [{
            "id": grp["locationGroup"]["id"],
            "zonesToUpdate": [{"id": zone["zone"]["id"], "methodDefinitionsToUpdate": updates}],
        }],
        "conditionsToDelete": drop_conditions,
    }
    r = gql(UPDATE, {"id": prof["id"], "p": payload})["deliveryProfileUpdate"]
    if r["userErrors"]:
        raise SystemExit("deliveryProfileUpdate: %s" % r["userErrors"])

    prof2, _, zone2 = find()
    print("\nafter:")
    for m in zone2["methodDefinitions"]["nodes"]:
        conds = ["%s %s" % (c["operator"], (c["conditionCriteria"] or {}).get("amount"))
                 for c in m["methodConditions"]]
        print("  %-30s %-8s active=%-5s %s"
              % (m["name"][:30], money(m), m["active"], conds or "(every order)"))


if __name__ == "__main__":
    main()
