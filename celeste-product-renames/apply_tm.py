# Adds the TM mark to the line name at the start of each product title.
# DEFAULT IS DRY-RUN. Nothing is written unless you pass --live (and --yes to skip the prompt).
# Titles only -- handles are NOT touched, so no URL changes and no redirects needed.
import csv, io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_CSV = os.path.join(HERE, "tm_map.csv")
ENV_PATH = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
TM = "\u2122"
LINES = ["UltraSculpt", "Cloud", "Breeze", "Riviera", "Atelier", "Motion", "Flex", "Seamless"]

def load_env(path):
    creds = {}
    if os.path.exists(path):
        for line in io.open(path, encoding="utf-8"):
            m = re.match(r"\s*([A-Z0-9_]+)\s*=\s*(.+?)\s*$", line)
            if m:
                creds[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return creds

env = load_env(ENV_PATH)
TOKEN = os.environ.get("SHOPIFY_ADMIN_TOKEN") or env.get("SHOPIFY_ADMIN_TOKEN")
SHOP = os.environ.get("SHOPIFY_SHOP") or env.get("SHOPIFY_SHOP")
API_VERSION = env.get("SHOPIFY_API_VERSION") or "2024-10"

def gql(query, variables={}):
    req = urllib.request.Request(
        f"https://{SHOP}/admin/api/{API_VERSION}/graphql.json",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN},
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

Q_ALL = "query($c:String){products(first:250,after:$c){edges{node{id title status}} pageInfo{hasNextPage endCursor}}}"
Q_TITLE = "query($id: ID!) { product(id: $id) { title } }"
M_UPDATE = """mutation($input: ProductInput!) {
  productUpdate(input: $input) { product { id title } userErrors { field message } }
}"""

def marked(title):
    """Return the title with TM on its leading line name, or None if no change is needed."""
    first = title.split(" ")[0]
    if TM in first:
        return None                      # already marked
    if first not in LINES:
        return None                      # not a line-named product
    return title.replace(first, first + TM, 1)

def main():
    live = "--live" in sys.argv
    if not TOKEN or not SHOP:
        sys.exit(f"Missing SHOPIFY_ADMIN_TOKEN / SHOPIFY_SHOP (looked in env and {ENV_PATH})")

    cur, plan = None, []
    while True:
        p = gql(Q_ALL, {"c": cur})["data"]["products"]
        for e in p["edges"]:
            n = e["node"]
            if n["status"] != "ACTIVE":
                continue
            new = marked(n["title"])
            if new:
                plan.append({"product_id": n["id"].split("/")[-1], "old_title": n["title"],
                             "new_title": new, "line": n["title"].split(" ")[0]})
        if not p["pageInfo"]["hasNextPage"]:
            break
        cur = p["pageInfo"]["endCursor"]

    with io.open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["product_id", "line", "old_title", "new_title"])
        for r in plan:
            w.writerow([r["product_id"], r["line"], r["old_title"], r["new_title"]])

    print(f"{len(plan)} titles need the mark ({'LIVE' if live else 'DRY-RUN'}) -> {OUT_CSV}")
    from collections import Counter
    for k, v in Counter(r["line"] for r in plan).most_common():
        print(f"   {v:3d}  {k} -> {k}{TM}")
    if not plan:
        return
    if not live:
        print("\nsample:")
        for r in plan[:8]:
            print(f"   {r['old_title']}  ->  {r['new_title']}")
        return
    if "--yes" not in sys.argv and input("Type YES to update live product titles: ").strip() != "YES":
        sys.exit("aborted")

    ok = skipped = failed = 0
    for i, r in enumerate(plan, 1):
        gid = f"gid://shopify/Product/{r['product_id']}"
        cur_t = gql(Q_TITLE, {"id": gid})["data"]["product"]
        if cur_t is None:
            print(f"  [{i:3}] MISSING {gid}"); failed += 1; continue
        if cur_t["title"] != r["old_title"]:
            print(f"  [{i:3}] SKIP drifted: {cur_t['title'][:50]!r}"); skipped += 1; continue
        res = gql(M_UPDATE, {"input": {"id": gid, "title": r["new_title"]}})
        errs = res.get("data", {}).get("productUpdate", {}).get("userErrors") or res.get("errors")
        if errs:
            print(f"  [{i:3}] FAIL {r['new_title']}: {errs}"); failed += 1
        else:
            print(f"  [{i:3}] OK   {r['new_title']}"); ok += 1
        time.sleep(0.6)
    print(f"done: {ok} marked, {skipped} skipped (drifted), {failed} failed")

if __name__ == "__main__":
    main()
