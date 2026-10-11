import os,sys,json,re
sys.path.insert(0, os.path.join(os.path.expanduser("~"),"OneDrive","Desktop","celeste-pdp-rebuild","tools"))
from shopify_api import gql
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
OUT=os.path.join(os.path.expanduser("~"),"OneDrive","Desktop","celeste-qty-break","audit","data","defects")
TQ="""query($id:ID!,$n:[String!]){ theme(id:$id){ role files(filenames:$n,first:5){ nodes{ filename
 body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
FILES=["templates/product.tc-pack.json","templates/product.tc-pack-plus.json","templates/product.buy-2-get-1-free.json"]
res={}
for tid in ("146164154419","146022301747"):
    d=gql(TQ,{"id":"gid://shopify/OnlineStoreTheme/%s"%tid,"n":FILES})["theme"]
    res[tid]={}
    for n in d["files"]["nodes"]:
        tpl=json.loads(re.sub(r"/\*.*?\*/","",(n["body"] or {}).get("content") or "",flags=re.S))
        rows=[]
        for sid,sec in (tpl.get("sections") or {}).items():
            for bid,blk in (sec.get("blocks") or {}).items():
                if blk.get("type") in ("rating","product_rating") or "rating" in bid:
                    rows.append({"section":sid,"section_type":sec.get("type"),"block":bid,
                                 "type":blk.get("type"),"settings":blk.get("settings")})
            if sec.get("type") and ("rating" in json.dumps(sec.get("settings") or {})):
                rows.append({"section":sid,"section_type":sec.get("type"),
                             "section_settings_rating":(sec.get("settings") or {}).get("rating"),
                             "section_settings_review_count":(sec.get("settings") or {}).get("review_count")})
        res[tid][n["filename"]]=rows
        print("== theme",tid,d["role"],n["filename"])
        for r in rows: print("   ",json.dumps(r,ensure_ascii=False)[:300])
json.dump(res,open(os.path.join(OUT,"probe_rating_blocks.json"),"w",encoding="utf-8"),indent=1,ensure_ascii=False)
