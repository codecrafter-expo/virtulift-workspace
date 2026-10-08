# Applies rename_map.csv to Shopify via Admin GraphQL.
# DEFAULT IS DRY-RUN. Nothing is written unless you pass --live.
#   python apply_renames.py            -> prints the plan, writes nothing
#   python apply_renames.py --live     -> renames for real (asks for a typed YES first)
# rename_map.csv doubles as the rollback map (old_title column) — do not delete it.
import csv, io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MAP_CSV = os.path.join(HERE, "rename_map.csv")
ENV_PATH = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
API_VERSION = "2024-10"

def load_env(path):
    creds = {}
    if os.path.exists(path):
        for line in io.open(path, encoding="utf-8"):
            m = re.match(r"\s*([A-Z0-9_]+)\s*=\s*(.+?)\s*$", line)
            if m:
                creds[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return creds

env = load_env(ENV_PATH)
TOKEN = os.environ.get("SHOPIFY_ADMIN_TOKEN") or env.get("SHOPIFY_ADMIN_TOKEN") or env.get("SHOPIFY_ACCESS_TOKEN")
SHOP = os.environ.get("SHOPIFY_SHOP") or env.get("SHOPIFY_SHOP") or env.get("SHOP_DOMAIN") or env.get("SHOPIFY_STORE")
API_VERSION = env.get("SHOPIFY_API_VERSION") or API_VERSION

def gql(query, variables):
    req = urllib.request.Request(
        f"https://{SHOP}/admin/api/{API_VERSION}/graphql.json",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN},
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

QUERY_TITLE = "query($id: ID!) { product(id: $id) { title } }"
MUTATION = """mutation($input: ProductInput!) {
  productUpdate(input: $input) { product { id title } userErrors { field message } }
}"""

def main():
    live = "--live" in sys.argv
    if "--smoke" in sys.argv:
        if not TOKEN or not SHOP:
            sys.exit(f"Missing SHOPIFY_ADMIN_TOKEN / SHOPIFY_SHOP (looked in env and {ENV_PATH})")
        res = gql("query { shop { name } product(id: \"gid://shopify/Product/7925808660531\") { title } }", {})
        d = res.get("data") or {}
        print("shop:", (d.get("shop") or {}).get("name"), "| hero:", (d.get("product") or {}).get("title"), "| api:", API_VERSION)
        return
    rows = [r for r in csv.DictReader(io.open(MAP_CSV, encoding="utf-8-sig")) if r["action"] == "RENAME"]
    print(f"{len(rows)} products to rename ({'LIVE' if live else 'DRY-RUN'})")
    if live:
        if not TOKEN or not SHOP:
            sys.exit(f"Missing SHOPIFY_ADMIN_TOKEN / SHOPIFY_SHOP (looked in env and {ENV_PATH})")
        if "--yes" not in sys.argv and input("Type YES to rename live product titles: ").strip() != "YES":
            sys.exit("aborted")
    ok = skipped = failed = 0
    for i, r in enumerate(rows, 1):
        gid = f"gid://shopify/Product/{r['product_id']}"
        if not live:
            print(f"  [{i:3}] {r['old_title'][:60]}  ->  {r['new_title']}")
            continue
        cur = gql(QUERY_TITLE, {"id": gid})["data"]["product"]
        if cur is None:
            print(f"  [{i:3}] MISSING {gid}"); failed += 1; continue
        if cur["title"] != r["old_title"]:
            print(f"  [{i:3}] SKIP drifted title: {cur['title'][:60]!r}"); skipped += 1; continue
        res = gql(MUTATION, {"input": {"id": gid, "title": r["new_title"]}})
        errs = res.get("data", {}).get("productUpdate", {}).get("userErrors") or res.get("errors")
        if errs:
            print(f"  [{i:3}] FAIL {r['new_title']}: {errs}"); failed += 1
        else:
            print(f"  [{i:3}] OK   {r['new_title']}"); ok += 1
        time.sleep(0.6)  # stay under Admin API throttle
    if live:
        print(f"done: {ok} renamed, {skipped} skipped (drifted), {failed} failed")

if __name__ == "__main__":
    main()
