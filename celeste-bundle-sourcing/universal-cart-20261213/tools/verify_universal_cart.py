"""Prove sb-cart is the only reachable cart on a theme (static check)."""
import argparse, json, os, sys, re
sys.path.insert(0, os.environ.get("SB_LIB", r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad"))
import mr_lib as M

RIVALS = ["cart-drawer", "gs-cart-drawer", "quick-view-drawer", "tc-cart-drawer",
          "pp-cart-drawer-v1-0-0", "hl-drawer", "hl-bag", "main-cart"]

ap = argparse.ArgumentParser(); ap.add_argument("--theme", required=True)
a = ap.parse_args()
tid = a.theme
fails = []

Q = """query($id:ID!,$cur:String){ theme(id:$id){ files(first:250, after:$cur){
      pageInfo{hasNextPage endCursor} nodes{ filename } } } }"""
cur, names = None, []
while True:
    d = M.gql(Q, {"id": "gid://shopify/OnlineStoreTheme/%s" % tid, "cur": cur})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]: break
    cur = d["pageInfo"]["endCursor"]

lay = M.read_files(tid, ["layout/theme.liquid"])["files"]["layout/theme.liquid"]["content"]
print("== layout/theme.liquid")
for must in ["{%- render 'sb-cart-router' -%}", "{%- section 'sb-cart' -%}"]:
    ok = must in lay
    print("   %-42s %s" % ("renders " + must.strip("{%- }"), "OK" if ok else "MISSING"))
    if not ok: fails.append("layout missing " + must)
for never in ["render 'hl-bag-router'", "section 'hl-drawer'"]:
    ok = never not in lay
    print("   %-42s %s" % ("no longer " + never, "OK" if ok else "STILL PRESENT"))
    if not ok: fails.append("layout still has " + never)
ok = "{%- assign sb_bag_cart = true -%}" in lay
print("   %-42s %s" % ("/cart unconditionally sb-cart", "OK" if ok else "NOT WIDENED"))
if not ok: fails.append("sb_bag_cart not widened")

print("\n== rival cart sections still rendered by a json template/group")
jsons = [n for n in names if n.endswith(".json") and (n.startswith("sections/") or n.startswith("templates/"))]
live_use = {}
for i in range(0, len(jsons), 45):
    for n, f in M.read_files(tid, jsons[i:i+45])["files"].items():
        c = f["content"]
        try: d = json.loads(c[c.index("{"):])
        except Exception: continue
        for k, v in (d.get("sections") or {}).items():
            t = v.get("type")
            if t in RIVALS and not v.get("disabled"):
                live_use.setdefault(t, []).append(n)
for t in RIVALS:
    hit = live_use.get(t, [])
    print("   %-24s %s" % (t, "OK (none enabled)" if not hit else "ENABLED IN " + ", ".join(hit)))
    if hit: fails.append("%s enabled in %s" % (t, hit))

print("\nRESULT:", "PASS - sb-cart is the only cart" if not fails else "FAIL")
for f in fails: print("   !", f)
sys.exit(1 if fails else 0)
