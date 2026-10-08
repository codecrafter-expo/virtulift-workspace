"""Rewrite media alt text so the LAST ' - ' segment is exactly the colour option value.
That is what snippets/pdp-gallery-vuori.liquid keys on to filter the gallery per swatch."""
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

# exact option values straight from the product (apostrophes etc must match byte for byte)
opts=gql("""query($id:ID!){product(id:$id){options{name values}}}""",{"id":P})["product"]["options"]
colours=next(o["values"] for o in opts if o["name"].lower()=="color")
print("option values:",len(colours))

state=json.loads(Path("SHOPIFY_UPLOAD_STATE.json").read_text(encoding="utf-8"))
UPD="""mutation($id:ID!,$media:[UpdateMediaInput!]!){productUpdateMedia(productId:$id,media:$media){
 media{id ... on MediaImage{alt}} mediaUserErrors{field message}}}"""

updates=[]
for v in state.values():
    col=v["colour"]
    if col not in colours:
        print("  !! colour not an option value:",repr(col)); continue
    alt=f"Celeste L'Amour UltraSculpt Leggings {v['seq']:02d} - {col}"
    updates.append({"id":v["media_id"],"alt":alt})
print("alt updates queued:",len(updates))

for i in range(0,len(updates),20):
    d=gql(UPD,{"id":P,"media":updates[i:i+20]})
    ue=d["productUpdateMedia"]["mediaUserErrors"]
    print(f"  batch {i//20+1}: {len(d['productUpdateMedia']['media'])} updated, errors: {ue if ue else 'none'}")
    time.sleep(0.4)

# verify: every media alt's last segment must be a real colour value
d=gql("""query($id:ID!){product(id:$id){media(first:250){nodes{id ... on MediaImage{alt}}}}}""",{"id":P})
nodes=d["product"]["media"]["nodes"]
mine={v["media_id"] for v in state.values()}
ok=bad=0; badlist=[]
for n in nodes:
    if n["id"] not in mine: continue
    tail=(n.get("alt") or "").split(" - ")[-1].strip()
    if tail in colours: ok+=1
    else: bad+=1; badlist.append((n.get("alt") or "")[:60])
print(f"\nVERIFY: {ok} media resolve to a colour, {bad} do not")
if badlist: print("  examples:",badlist[:5])
from collections import Counter
c=Counter((n.get("alt") or "").split(" - ")[-1].strip() for n in nodes if n["id"] in mine)
print("  per colour:",dict(c))
