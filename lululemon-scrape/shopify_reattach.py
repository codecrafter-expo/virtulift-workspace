"""Detach old media from every variant, then attach the correct Celeste image per colour."""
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
PRODUCT="gid://shopify/Product/7953126916147"
def gql(q,v=None):
    for a in range(6):
        r=requests.post(GQL,headers=HDR,json={"query":q,"variables":v or {}},timeout=90)
        if r.status_code==429: time.sleep(2+a*2); continue
        r.raise_for_status(); d=r.json()
        if "errors" in d: raise RuntimeError(json.dumps(d["errors"])[:400])
        return d["data"]
    raise RuntimeError("throttled")

Q="""query($id:ID!,$after:String){product(id:$id){variants(first:250,after:$after){
 nodes{id selectedOptions{name value} media(first:10){nodes{id}}} pageInfo{hasNextPage endCursor}}}}"""
vs=[];after=None
while True:
    d=gql(Q,{"id":PRODUCT,"after":after})["product"]["variants"]
    vs+=d["nodes"]
    if not d["pageInfo"]["hasNextPage"]: break
    after=d["pageInfo"]["endCursor"]
print("variants:",len(vs))

state=json.loads(Path("SHOPIFY_UPLOAD_STATE.json").read_text(encoding="utf-8"))
mine={}
for v in state.values(): mine.setdefault(v["colour"],[]).append((v["seq"],v["media_id"]))
first={c:sorted(l)[0][1] for c,l in mine.items()}

DET="""mutation($id:ID!,$m:[ProductVariantDetachMediaInput!]!){
 productVariantDetachMedia(productId:$id,variantMedia:$m){userErrors{field message}}}"""
APP="""mutation($id:ID!,$m:[ProductVariantAppendMediaInput!]!){
 productVariantAppendMedia(productId:$id,variantMedia:$m){userErrors{field message}}}"""

det=[]; app=[]
for v in vs:
    col=next((o["value"] for o in v["selectedOptions"] if o["name"].lower()=="color"),None)
    if not col or col not in first: continue
    want=first[col]
    have=[m["id"] for m in v["media"]["nodes"]]
    if have==[want]: continue
    if have: det.append({"variantId":v["id"],"mediaIds":have})
    app.append({"variantId":v["id"],"mediaIds":[want]})

print(f"to detach {len(det)}, to attach {len(app)}")
for i in range(0,len(det),20):
    d=gql(DET,{"id":PRODUCT,"m":det[i:i+20]})
    ue=d["productVariantDetachMedia"]["userErrors"]
    if ue: print("  detach err",ue[:2])
print("detach done")
time.sleep(3)
ok=0
for i in range(0,len(app),20):
    d=gql(APP,{"id":PRODUCT,"m":app[i:i+20]})
    ue=d["productVariantAppendMedia"]["userErrors"]
    if ue: print("  attach err",ue[:2])
    else: ok+=len(app[i:i+20])
print(f"attached {ok}/{len(app)}")

# verify
vs2=[];after=None
while True:
    d=gql(Q,{"id":PRODUCT,"after":after})["product"]["variants"]
    vs2+=d["nodes"]
    if not d["pageInfo"]["hasNextPage"]: break
    after=d["pageInfo"]["endCursor"]
good=bad=0
for v in vs2:
    col=next((o["value"] for o in v["selectedOptions"] if o["name"].lower()=="color"),None)
    have=[m["id"] for m in v["media"]["nodes"]]
    if col in first and have==[first[col]]: good+=1
    else: bad+=1
print(f"VERIFY: {good} variants correctly linked, {bad} not")
