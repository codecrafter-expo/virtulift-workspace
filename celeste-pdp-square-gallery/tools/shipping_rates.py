# -*- coding: utf-8 -*-
"""Read-only: what the shop's delivery profiles and rates actually say right now."""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql

Q = """{ deliveryProfiles(first:10){ nodes{
  id name default productVariantsCount{ count }
  profileLocationGroups{
    locationGroupZones(first:20){ nodes{
      zone{ id name countries{ code{ countryCode } name } }
      methodDefinitions(first:25){ nodes{
        id name active description
        rateProvider{
          ... on DeliveryRateDefinition { id price{ amount currencyCode } }
          ... on DeliveryParticipant { id carrierService{ formattedName } } }
        methodConditions{ field operator conditionCriteria{
          ... on MoneyV2 { amount currencyCode }
          ... on Weight { value unit } } } } } } } } } } }"""

d = gql(Q)["deliveryProfiles"]["nodes"]
for prof in d:
    print("=" * 74)
    print("PROFILE  %s   default=%s   variants=%s"
          % (prof["name"], prof["default"], prof["productVariantsCount"]["count"]))
    for grp in prof["profileLocationGroups"]:
        for z in grp["locationGroupZones"]["nodes"]:
            cc = [((c.get("code") or {}).get("countryCode")
                   or c.get("name") or "?") for c in z["zone"]["countries"]]
            print("\n  ZONE %s  (%d countries: %s%s)"
                  % (z["zone"]["name"], len(cc), ", ".join(cc[:8]),
                     " ..." if len(cc) > 8 else ""))
            for m in z["methodDefinitions"]["nodes"]:
                rp = m["rateProvider"] or {}
                price = rp.get("price")
                cost = ("%s %s" % (price["amount"], price["currencyCode"])) if price else \
                       ("carrier: %s" % (rp.get("carrierService") or {}).get("formattedName"))
                conds = []
                for c in m["methodConditions"]:
                    crit = c["conditionCriteria"] or {}
                    val = crit.get("amount") or crit.get("value")
                    unit = crit.get("currencyCode") or crit.get("unit") or ""
                    conds.append("%s %s %s %s" % (c["field"], c["operator"], val, unit))
                print("    %-28s %-18s active=%s" % (m["name"][:28], cost, m["active"]))
                if m["description"]:
                    print("        desc: %s" % m["description"][:70])
                for c in conds:
                    print("        when: %s" % c)
