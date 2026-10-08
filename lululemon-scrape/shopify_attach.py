"""Attach the first image of each colour to every variant of that colour, and
reorder product media so colours appear in option order with seq 1..N inside each."""
import json, time
from pathlib import Path
import requests

ENV = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env")
cfg = {}
for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1); cfg[k.strip()] = v.strip().strip('"').strip("'")
SHOP=cfg["SHOPIFY_SHOP"]; TOKEN=cfg["SHOPIFY_ADMIN_TOKEN"]; VER=cfg.get("SHOPIFY_API_VERSION","2024-10")
GQL=f"https://{SHOP}/admin/api/{VER}/graphql.json"
HDR={"X-Shopify-Access-Token":TOKEN,"Content-Type":"application/json"}
PRODUCT="gid://shopify/Product/7953126916147"

def gql(q,v=None):
    for a in range(6):
        r=requests.post(GQL,headers=HDR,json={"query":q,"variables":v or {}},timeout=90)
        if r.status_code==429: time.sleep(2+a*2); continue
        r.raise_for_status(); d=r.json()
        if "errors" in d: raise RuntimeError(json.dumps(d["errors"])[:500])
        return d["data"]
    raise RuntimeError("throttled")

# 1) wait for media to finish processing
Q_MEDIA="""query($id:ID!,$after:String){product(id:$id){media(first:250,after:$after){
 nodes{id status ... on MediaImage{alt}} pageInfo{hasNextPage endCursor}}}}"""
def all_media():
    out=[];after=None
    while True:
        d=gql(Q_MEDIA,{"id":PRODUCT,"after":after})["product"]["media"]
        out+=d["nodes"]
        if not d["pageInfo"]["hasNextPage"]: break
        after=d["pageInfo"]["endCursor"]
    return out
for i in range(30):
    m=all_media()
    pending=[x for x in m if x.get("status") not in ("READY", None)]
    print(f"  media {len(m)}, pending {len(pending)}", flush=True)
    if not pending: break
    time.sleep(10)

state=json.loads(Path("SHOPIFY_UPLOAD_STATE.json").read_text(encoding="utf-8"))
mine={v["media_id"]:(v["colour"],v["seq"]) for v in state.values()}

# 2) variants by colour
Q_VAR="""query($id:ID!,$after:String){product(id:$id){variants(first:250,after:$after){
 nodes{id title selectedOptions{name value}} pageInfo{hasNextPage endCursor}}}}"""
vars_by_colour={}
after=None
while True:
    d=gql(Q_VAR,{"id":PRODUCT,"after":after})["product"]["variants"]
    for n in d["nodes"]:
        col=next((o["value"] for o in n["selectedOptions"] if o["name"].lower()=="color"),None)
        if col: vars_by_colour.setdefault(col,[]).append(n["id"])
    if not d["pageInfo"]["hasNextPage"]: break
    after=d["pageInfo"]["endCursor"]
print("variant colours:",len(vars_by_colour))

# 3) first image per colour -> all variants of that colour
first={}
for mid,(col,seq) in mine.items():
    if col not in first or seq<first[col][1]: first[col]=(mid,seq)

M_APPEND="""mutation($id:ID!,$m:[ProductVariantAppendMediaInput!]!){
 productVariantAppendMedia(productId:$id,variantMedia:$m){
  productVariants{id} userErrors{field message}}}"""
ok=fail=0
for col,(mid,_) in first.items():
    vids=vars_by_colour.get(col,[])
    if not vids: print("  no variants for",col); continue
    for i in range(0,len(vids),25):
        chunk=vids[i:i+25]
        try:
            d=gql(M_APPEND,{"id":PRODUCT,"m":[{"variantId":v,"mediaIds":[mid]} for v in chunk]})
            ue=d["productVariantAppendMedia"]["userErrors"]
            if ue: fail+=1; print(f"  {col}: {ue[:1]}")
            else: ok+=len(chunk)
        except Exception as e:
            fail+=1; print(f"  {col} ERR {str(e)[:160]}")
    print(f"  attached {col:22} -> {len(vids)} variants", flush=True)
print(f"variant-media links ok={ok} failures={fail}")

# 4) reorder: my images in colour order, old media pushed to the end
ORDER=["Black","Carbon","Mood Indigo","Deep Woodland Green","Hot Fudge","Volcanic Ash",
       "Vallarta Blue","Aura Orange","Evening Red","Night's Purple","Blue Flower Gray",
       "Blackberry Cordial","Red Plum","Pink Power","Silent Blue","Grass Grey Green",
       "Woodsmoke","Dawn Brown"]
desired=[mid for col in ORDER for mid,_ in
         sorted(((m,s) for m,(c,s) in mine.items() if c==col), key=lambda t:t[1])]
current=[x["id"] for x in all_media()]
desired+= [m for m in current if m not in set(desired)]
M_REORDER="""mutation($id:ID!,$moves:[MoveInput!]!){productReorderMedia(id:$id,moves:$moves){
 job{id} userErrors{field message}}}"""
moves=[{"id":m,"newPosition":str(i)} for i,m in enumerate(desired)]
for i in range(0,len(moves),100):
    d=gql(M_REORDER,{"id":PRODUCT,"moves":moves[i:i+100]})
    ue=d["productReorderMedia"]["userErrors"]
    print("  reorder batch",i//100+1,"errors:",ue if ue else "none",flush=True)
print("DONE")
