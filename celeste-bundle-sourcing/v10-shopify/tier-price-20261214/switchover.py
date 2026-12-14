import sys, io, json, time, subprocess, mr_lib as M
sys.stdout.reconfigure(encoding="utf-8")
THEME=146022301747; PID="gid://shopify/Product/8057659490355"
TAG="v10-tiers-3495-6495-9995-20261214"
FILES=["snippets/clx-v10-source-part-2.liquid","assets/clx-v10-offers.js","assets/clx-v10-cart.js"]
EDITS={
 "snippets/clx-v10-source-part-2.liquid":[("var amount = [6495,9995,12995][v10Count-1];",
                                           "var amount = [3495,6495,9995][v10Count-1];")],
 "assets/clx-v10-offers.js":[("const prices=[6495,9995,12995];","const prices=[3495,6495,9995];")],
 "assets/clx-v10-cart.js":[("const totals = [6495, 9995, 12995];","const totals = [3495, 6495, 9995];")],
}
# ---------- prepare everything OFFLINE first ----------
got=M.read_files(THEME, FILES)["files"]
bodies={}
import os
bk="backup-v10-%s" % time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()); os.makedirs(bk, exist_ok=True)
for f in FILES:
    b=got[f]["content"]
    io.open(os.path.join(bk, f.replace("/","__")),"w",encoding="utf-8",newline="").write(b)
    nb=b
    for o,n in EDITS[f]:
        assert nb.count(o)==1, "anchor x%d in %s: %s" % (nb.count(o), f, o)
        nb=nb.replace(o,n)
    assert nb!=b
    bodies[f]=nb
for f in FILES:
    if f.endswith(".js"):
        io.open("chk.js","w",encoding="utf-8",newline="").write(bodies[f])
        r=subprocess.run(["node","--check","chk.js"],capture_output=True,text=True)
        assert r.returncode==0, f+" failed node --check: "+r.stderr[:300]
print("prepared; backup ->", bk)

vq="""query($id:ID!,$c:String){product(id:$id){variants(first:100,after:$c){
 pageInfo{hasNextPage endCursor} nodes{id}}}}"""
ids=[]; cur=None
while True:
    d=M.gql(vq,{"id":PID,"c":cur})["product"]["variants"]; ids+=[n["id"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]: break
    cur=d["pageInfo"]["endCursor"]
assert len(ids)==96, len(ids)
print("variants to reprice:", len(ids))

# ---------- the window starts here ----------
t0=time.time()
print("\n[%.1fs] releasing %s ..." % (0, TAG))
r=subprocess.run(["npx","--no-install","shopify","app","release","--config","delivery-dates",
                  "--version",TAG,"--allow-updates"], cwd=r"C:\Users\keita\OneDrive\Desktop\celeste-checkout-functions",
                 capture_output=True,text=True,shell=True,timeout=540)
out=(r.stdout or "")+(r.returncode and (r.stderr or "") or "")
print("[%.1fs] release exit=%s" % (time.time()-t0, r.returncode))
print("\n".join(l for l in out.splitlines() if l.strip())[-900:])
if r.returncode!=0:
    print("\n!! RELEASE FAILED - nothing else changed, store still on the old ladder"); sys.exit(1)

mu="""mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){
 userErrors{field message} productVariants{id}}}"""
done=0
for i in range(0,len(ids),50):
    batch=[{"id":v,"price":"34.95","compareAtPrice":"64.95"} for v in ids[i:i+50]]
    res=M.gql(mu,{"p":PID,"v":batch})["productVariantsBulkUpdate"]
    assert not res["userErrors"], res["userErrors"]
    done+=len(res["productVariants"])
print("[%.1fs] repriced %d variants -> 34.95 / compare 64.95" % (time.time()-t0, done))

for f in FILES:
    res=M.upsert_text(THEME,f,bodies[f])
    ue=res.get("userErrors") or []
    assert not ue, (f, ue)
    up=res.get("upsertedThemeFiles") or []
    assert any(x["filename"]==f for x in up), (f, "not in upsertedThemeFiles", res)
print("[%.1fs] theme files written: %s" % (time.time()-t0, ", ".join(FILES)))
print("\nWINDOW CLOSED in %.1fs" % (time.time()-t0))
