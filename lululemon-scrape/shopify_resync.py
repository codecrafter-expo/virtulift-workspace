"""Replace the Shopify media for given colours with the corrected local files."""
import json, sys, time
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
    for a in range(6):
        r=requests.post(GQL,headers=HDR,json={"query":q,"variables":v or {}},timeout=120)
        if r.status_code==429: time.sleep(2+a*2); continue
        r.raise_for_status(); d=r.json()
        if "errors" in d: raise RuntimeError(json.dumps(d["errors"])[:400])
        return d["data"]
    raise RuntimeError("throttled")

COLOURS=sys.argv[1:]
state=json.loads(Path("SHOPIFY_UPLOAD_STATE.json").read_text(encoding="utf-8"))
plan=json.loads(Path("SHOPIFY_UPLOAD_PLAN.json").read_text(encoding="utf-8"))

old=[(p,v) for p,v in state.items() if v["colour"] in COLOURS]
print("removing",len(old),"old media for",COLOURS)
DEL="""mutation($id:ID!,$ids:[ID!]!){productDeleteMedia(productId:$id,mediaIds:$ids){
 deletedMediaIds userErrors{field message}}}"""
ids=[v["media_id"] for _,v in old]
for i in range(0,len(ids),20):
    d=gql(DEL,{"id":P,"ids":ids[i:i+20]})
    ue=d["productDeleteMedia"]["userErrors"]
    print("  deleted",len(d["productDeleteMedia"]["deletedMediaIds"]),"errors:",ue if ue else "none")
for p,_ in old: state.pop(p,None)

STAGE="""mutation S($input:[StagedUploadInput!]!){stagedUploadsCreate(input:$input){
 stagedTargets{url resourceUrl parameters{name value}} userErrors{field message}}}"""
CREATE="""mutation M($id:ID!,$media:[CreateMediaInput!]!){productCreateMedia(productId:$id,media:$media){
 media{id ... on MediaImage{id alt}} mediaUserErrors{field message}}}"""
items=[p for p in plan if p["colour"] in COLOURS]
items.sort(key=lambda p:(COLOURS.index(p["colour"]),p["seq"]))
print("re-uploading",len(items))
for i in range(0,len(items),5):
    b=items[i:i+5]
    t=gql(STAGE,{"input":[{"resource":"IMAGE","filename":x["filename"],"mimeType":"image/png","httpMethod":"POST"} for x in b]})["stagedUploadsCreate"]["stagedTargets"]
    srcs=[]
    for x,tt in zip(b,t):
        form=[(pp["name"],(None,pp["value"])) for pp in tt["parameters"]]
        with open(x["path"],"rb") as fh:
            form.append(("file",(x["filename"],fh,"image/png")))
            r=requests.post(tt["url"],files=form,timeout=180)
        r.raise_for_status(); srcs.append(tt["resourceUrl"])
    d=gql(CREATE,{"id":P,"media":[{"mediaContentType":"IMAGE","originalSource":s,"alt":x["alt"]} for s,x in zip(srcs,b)]})
    me=d["productCreateMedia"]["mediaUserErrors"]
    if me: print("  media errors",me); continue
    for x,m in zip(b,d["productCreateMedia"]["media"]):
        state[x["path"]]={"media_id":m["id"],"colour":x["colour"],"seq":x["seq"]}
    print(f"  +{len(b)} {b[0]['colour']}")
Path("SHOPIFY_UPLOAD_STATE.json").write_text(json.dumps(state,indent=1),encoding="utf-8")
print("state now",len(state))
