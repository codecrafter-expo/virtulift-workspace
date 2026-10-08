"""Delete the pre-existing untagged media from the DRAFT product.
Untagged media render for EVERY colour in pdp-gallery-vuori.liquid, so they must go
for per-swatch filtering to work. Only touches media not in SHOPIFY_UPLOAD_STATE.json."""
import json, time
from pathlib import Path
import requests
ENV=Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env")
cfg={}
for line in ENV.read_text(encoding="utf-8",errors="replace").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k,v=line.split("=",1); cfg[k.strip()]=v.strip().strip('"').strip("'")
SHOP=cfg["SHOPIFY_SHOP"];TOKEN=cfg["SHOPIFY_ADMIN_TOKEN"];VER=cfg.get("SHOPIFY_API_VERSION","2024-10")
GQL=f"https://{SHOP}/admin/api/{VER}/graphql.json"
HDR={"X-Shopify-Access-Token":TOKEN,"Content-Type":"application/json"}
P="gid://shopify/Product/7953126916147"
def gql(q,v=None):
    for a in range(8):
        r=requests.post(GQL,headers=HDR,json={"query":q,"variables":v or {}},timeout=120)
        if r.status_code==429: time.sleep(2+a*2); continue
        r.raise_for_status(); d=r.json()
        if "errors" in d:
            m=json.dumps(d["errors"])
            if "THROTTLED" in m.upper(): time.sleep(3+a*2); continue
            raise RuntimeError(m[:400])
        return d["data"]
    raise RuntimeError("throttled")

state=json.loads(Path("SHOPIFY_UPLOAD_STATE.json").read_text(encoding="utf-8"))
mine={v["media_id"] for v in state.values()}
d=gql("""query($id:ID!){product(id:$id){status media(first:250){nodes{id ... on MediaImage{alt image{url}}}}}}""",{"id":P})
print("product status:",d["product"]["status"])
nodes=d["product"]["media"]["nodes"]
old=[n for n in nodes if n["id"] not in mine]
print(f"total media {len(nodes)} | mine {len(nodes)-len(old)} | pre-existing to remove {len(old)}")
# archive the URLs so nothing is lost silently
Path("REMOVED_MEDIA_ARCHIVE.json").write_text(json.dumps(
    [{"id":n["id"],"alt":n.get("alt"),"url":(n.get("image") or {}).get("url")} for n in old],
    indent=1), encoding="utf-8")
print("archived their ids/urls -> REMOVED_MEDIA_ARCHIVE.json")
DEL="""mutation($id:ID!,$ids:[ID!]!){productDeleteMedia(productId:$id,mediaIds:$ids){
 deletedMediaIds mediaUserErrors{field message}}}"""
ids=[n["id"] for n in old]; removed=0
for i in range(0,len(ids),20):
    r=gql(DEL,{"id":P,"ids":ids[i:i+20]})["productDeleteMedia"]
    removed+=len(r["deletedMediaIds"])
    if r["mediaUserErrors"]: print("  errors",r["mediaUserErrors"][:2])
    time.sleep(0.4)
print("removed",removed)
d=gql("""query($id:ID!){product(id:$id){status media(first:250){nodes{id ... on MediaImage{alt}}}}}""",{"id":P})
n2=d["product"]["media"]["nodes"]
print(f"\nFINAL: status={d['product']['status']}  media={len(n2)}")
opts=gql("""query($id:ID!){product(id:$id){options{name values}}}""",{"id":P})["product"]["options"]
colours=next(o["values"] for o in opts if o["name"].lower()=="color")
untag=[n for n in n2 if (n.get("alt") or "").split(" - ")[-1].strip() not in colours]
print("media that would show for EVERY colour (untagged):",len(untag))
