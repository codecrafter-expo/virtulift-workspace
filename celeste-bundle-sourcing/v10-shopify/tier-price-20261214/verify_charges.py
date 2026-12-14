import sys, json, time, uuid, urllib.request, http.cookiejar, mr_lib as M
sys.stdout.reconfigure(encoding="utf-8")

# 1) what the live theme actually serves
want={"assets/clx-v10-cart.js":"const totals = [3495, 6495, 9995];",
      "assets/clx-v10-offers.js":"const prices=[3495,6495,9995];",
      "snippets/clx-v10-source-part-2.liquid":"var amount = [3495,6495,9995][v10Count-1];"}
got=M.read_files(146022301747, list(want))["files"]
print("=== served theme files ===")
for f,needle in want.items():
    body=got[f]["content"]
    stale = "6495,9995,12995" in body.replace(" ","") and f!="snippets/clx-v10-source-part-2.liquid"
    print("  %-42s new constant: %s" % (f, "YES" if needle in body else "NO  <-- PROBLEM"))

# 2) what Shopify actually charges for a real bundle cart
ORIGIN="https://celestelamour.com"
UA=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/140.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
q="""{product(id:"gid://shopify/Product/8057659490355"){variants(first:1){nodes{id title price}}}}"""
v=M.gql(q)["product"]["variants"]["nodes"][0]
vid=int(v["id"].split("/")[-1])
print("\n=== live cart test ===")
print("variant %s (%s) at $%s" % (vid, v["title"], v["price"]))

def opener():
    cj=http.cookiejar.CookieJar()
    o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    o.addheaders=[("User-Agent",UA),("Accept","application/json")]
    return o
def post(o,path,data):
    req=urllib.request.Request(ORIGIN+path, data=json.dumps(data).encode(),
        headers={"Content-Type":"application/json"})
    return json.loads(o.open(req, timeout=60).read().decode())
def get(o,path):
    return json.loads(o.open(ORIGIN+path, timeout=60).read().decode())

EXPECT={1:(3495,1,2),2:(6495,2,4),3:(9995,3,6)}
allok=True
for tier in (1,2,3):
    o=opener(); bid="v10-"+uuid.uuid4().hex
    items=[{"id":vid,"quantity":1,"properties":{
        "_clx_v10_bundle":bid,"_clx_v10_tier":str(tier),"_clx_v10_slot":str(slot),
        "_sb_set":bid,"_sb_pair":str(slot+1),"_sb_name":"UltraSculpt Leggings","_sb_cmp":"6495"}}
        for slot in range(tier*2)]
    try:
        post(o,"/cart/add.js",{"items":items})
        time.sleep(2.0)
        c=get(o,"/cart.js")
    except Exception as e:
        print("  tier %d: request failed (%s) - rate limit, not a price fault" % (tier, str(e)[:60])); allok=False; continue
    lines=[i for i in c["items"] if str(i["product_id"])=="8057659490355"]
    s=sum(i["final_line_price"] for i in lines); fr=sum(1 for i in lines if i["final_line_price"]==0)
    et,ef,el=EXPECT[tier]
    ok = s==et and fr==ef and len(lines)==el
    allok = allok and ok
    print("  Buy %d Get %d Free: lines=%d/%d  charged $%.2f (want $%.2f)  free=%d/%d  each=%s  %s"
          % (tier,tier,len(lines),el,s/100,et/100,fr,ef,[i["final_line_price"] for i in lines],
             "PASS" if ok else "FAIL"))
    titles=set()
    for i in lines:
        for d in (i.get("discounts") or []):
            if isinstance(d,dict) and d.get("title"): titles.add(d["title"])
    if titles: print("        discount applied:", titles)
    try: post(o,"/cart/clear.js",{})
    except Exception: pass
    time.sleep(6)
print("\nALL TIERS CHARGE CORRECTLY:", allok)
