"""Attach ALL images of a colour to every variant of that colour, in sequence order,
so the PDP gallery filters correctly when a swatch is clicked."""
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
            msg=json.dumps(d["errors"])
            if "THROTTLED" in msg.upper(): time.sleep(3+a*2); continue
            raise RuntimeError(msg[:400])
        return d["data"]
    raise RuntimeError("throttled")

state=json.loads(Path("SHOPIFY_UPLOAD_STATE.json").read_text(encoding="utf-8"))
by_colour={}
for v in state.values(): by_colour.setdefault(v["colour"],[]).append((v["seq"],v["media_id"]))
for c in by_colour: by_colour[c]=[m for _,m in sorted(by_colour[c])]
print("colours:",len(by_colour),"media total:",sum(len(v) for v in by_colour.values()))

Q="""query($id:ID!,$after:String){product(id:$id){variants(first:250,after:$after){
 nodes{id selectedOptions{name value} media(first:20){nodes{id}}} pageInfo{hasNextPage endCursor}}}}"""
def variants():
    out=[];after=None
    while True:
        d=gql(Q,{"id":P,"after":after})["product"]["variants"]
        out+=d["nodes"]
        if not d["pageInfo"]["hasNextPage"]: break
        after=d["pageInfo"]["endCursor"]
    return out
vs=variants(); print("variants:",len(vs))

DET="""mutation($id:ID!,$m:[ProductVariantDetachMediaInput!]!){
 productVariantDetachMedia(productId:$id,variantMedia:$m){userErrors{field message}}}"""
APP="""mutation($id:ID!,$m:[ProductVariantAppendMediaInput!]!){
 productVariantAppendMedia(productId:$id,variantMedia:$m){userErrors{field message}}}"""

det=[];app=[]
for v in vs:
    col=next((o["value"] for o in v["selectedOptions"] if o["name"].lower()=="color"),None)
    if col not in by_colour: continue
    want=by_colour[col]
    have=[m["id"] for m in v["media"]["nodes"]]
    if have==want: continue
    extra=[m for m in have if m not in want]
    if extra: det.append({"variantId":v["id"],"mediaIds":extra})
    add=[m for m in want if m not in have]
    if add: app.append({"variantId":v["id"],"mediaIds":add})
print(f"detach {len(det)} variants, append on {len(app)} variants")

for i in range(0,len(det),10):
    d=gql(DET,{"id":P,"m":det[i:i+10]})
    ue=d["productVariantDetachMedia"]["userErrors"]
    if ue: print("  detach err",ue[:2])
print("detach done")
time.sleep(2)
ok=0
for i in range(0,len(app),10):
    d=gql(APP,{"id":P,"m":app[i:i+10]})
    ue=d["productVariantAppendMedia"]["userErrors"]
    if ue: print("  append err",ue[:2])
    else: ok+=len(app[i:i+10])
    time.sleep(0.4)
print(f"appended on {ok}/{len(app)} variants")

vs2=variants()
good=bad=0; report={}
for v in vs2:
    col=next((o["value"] for o in v["selectedOptions"] if o["name"].lower()=="color"),None)
    have=[m["id"] for m in v["media"]["nodes"]]
    want=by_colour.get(col,[])
    if have==want: good+=1
    else:
        bad+=1; report.setdefault(col,0); report[col]+=1
print(f"\nVERIFY: {good}/{len(vs2)} variants have exactly their colour's full image set")
if report: print("  mismatched by colour:",report)
