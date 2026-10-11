import os,sys,json
sys.path.insert(0, os.path.join(os.path.expanduser("~"),"OneDrive","Desktop","celeste-pdp-rebuild","tools"))
from shopify_api import gql
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
OUT=os.path.join(os.path.expanduser("~"),"OneDrive","Desktop","celeste-qty-break","audit","data","defects")
Q="""query($cursor:String){ products(first:150, after:$cursor){ pageInfo{hasNextPage endCursor}
 nodes{ legacyResourceId handle title status
   collections(first:50){ nodes{ handle } }
   metafields(first:150){ nodes{ namespace key value } } } } }"""
KEYS=["offer_family","offer_type","offer_collection","offer_primary_label","offer_secondary_label",
      "offer_quantity_primary","offer_quantity_secondary","promo_text","pdp_promo_text",
      "promo_text_short","pdp_promo_collection"]
OFFER_COLS={"buy-2-get-1-free":"b2g1f","offer-volume-break":"volume","tc-ladder-leggings-core":"pack",
            "offer-2for59-3495":"pack59","offer-2for59-3995":"pack59",
            "offer-2for69-3995":"pack69","offer-2for69-4495":"pack69"}
cur=None; rows=[]
while True:
    d=gql(Q,{"cursor":cur})["products"]
    for p in d["nodes"]:
        mf={n["key"]:n["value"] for n in p["metafields"]["nodes"] if n["namespace"]=="custom"}
        cols=[c["handle"] for c in p["collections"]["nodes"]]
        truth=[OFFER_COLS[c] for c in cols if c in OFFER_COLS]
        rows.append({"id":int(p["legacyResourceId"]),"handle":p["handle"],"title":p["title"],
                     "status":p["status"],"offer_collections":[c for c in cols if c in OFFER_COLS],
                     "dead_buy3for99": "buy-3-for-99" in cols,
                     "truth_family": truth[0] if len(truth)==1 else (truth or None),
                     **{k:mf.get(k) for k in KEYS}})
    if not d["pageInfo"]["hasNextPage"]: break
    cur=d["pageInfo"]["endCursor"]

bp=[r for r in rows if r["offer_type"]=='["bundle_price"]']
print("bundle_price cohort:",len(bp))
from collections import Counter
print("  families:",Counter(r["offer_family"] for r in bp))
print("  truth:",Counter(str(r["truth_family"]) for r in bp))
print("  sample:",[(r["handle"][:40],r["offer_family"],r["truth_family"],r["offer_primary_label"]) for r in bp[:4]])

# the volume cohort whose labels still say B2G1F
volwrong=[r for r in rows if r["truth_family"]=="volume" and r["offer_primary_label"]=='["Buy 2 Get 1 free"]']
print("\nproducts in offer-volume-break whose offer_primary_label still says B2G1F:",len(volwrong),
      "| ACTIVE:",sum(1 for r in volwrong if r["status"]=="ACTIVE"))
dead=[r for r in rows if r["dead_buy3for99"]]
print("members of the DEAD buy-3-for-99 collection:",len(dead))
for r in dead: print("   ",r["id"],r["status"],r["handle"][:62],"| family",r["offer_family"],"| promo",r["promo_text"])
mix=[r for r in rows if (r["promo_text"] or "").find("3 For $99")>=0 or (r["pdp_promo_text"] or "").find("3 For $99")>=0]
print("\nproducts whose promo_text/pdp_promo_text says '3 For $99':",len(mix))
for r in mix: print("   ",r["id"],r["status"],r["handle"][:60])
json.dump(rows, open(os.path.join(OUT,"probe_offer_cohorts.json"),"w",encoding="utf-8"),indent=1,ensure_ascii=False)
print("WROTE probe_offer_cohorts.json")
