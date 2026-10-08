# Applies handle_map.csv: changes product handles and creates 301 redirects old -> new.
# DEFAULT IS DRY-RUN. Nothing is written unless you pass --live (and --yes to skip the prompt).
# handle_map.csv doubles as the rollback reference (old_handle column) — do not delete it.
import csv, io, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MAP_CSV = os.path.join(HERE, "handle_map.csv")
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
TOKEN = os.environ.get("SHOPIFY_ADMIN_TOKEN") or env.get("SHOPIFY_ADMIN_TOKEN")
SHOP = os.environ.get("SHOPIFY_SHOP") or env.get("SHOPIFY_SHOP")
API_VERSION = env.get("SHOPIFY_API_VERSION") or API_VERSION

def gql(query, variables):
    req = urllib.request.Request(
        f"https://{SHOP}/admin/api/{API_VERSION}/graphql.json",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN},
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

Q_HANDLE = "query($id: ID!) { product(id: $id) { handle } }"
M_UPDATE = """mutation($input: ProductInput!) {
  productUpdate(input: $input) { product { id handle } userErrors { field message } }
}"""
M_REDIRECT = """mutation($urlRedirect: UrlRedirectInput!) {
  urlRedirectCreate(urlRedirect: $urlRedirect) { urlRedirect { id path target } userErrors { field message } }
}"""

def main():
    live = "--live" in sys.argv
    rows = list(csv.DictReader(io.open(MAP_CSV, encoding="utf-8-sig")))
    print(f"{len(rows)} handle changes ({'LIVE' if live else 'DRY-RUN'})")
    if live:
        if not TOKEN or not SHOP:
            sys.exit(f"Missing SHOPIFY_ADMIN_TOKEN / SHOPIFY_SHOP (looked in env and {ENV_PATH})")
        if "--yes" not in sys.argv and input("Type YES to change live product URLs: ").strip() != "YES":
            sys.exit("aborted")
    ok = skipped = failed = redirect_fail = 0
    for i, r in enumerate(rows, 1):
        gid = f"gid://shopify/Product/{r['product_id']}"
        old, new = r["old_handle"], r["new_handle"]
        if not live:
            print(f"  [{i:2}] /products/{old[:52]}  ->  /products/{new}")
            continue
        cur = gql(Q_HANDLE, {"id": gid})["data"]["product"]
        if cur is None:
            print(f"  [{i:2}] MISSING {gid}"); failed += 1; continue
        if cur["handle"] != old:
            print(f"  [{i:2}] SKIP drifted handle: {cur['handle'][:60]!r}"); skipped += 1; continue
        res = gql(M_UPDATE, {"input": {"id": gid, "handle": new}})
        errs = res.get("data", {}).get("productUpdate", {}).get("userErrors") or res.get("errors")
        if errs:
            print(f"  [{i:2}] FAIL handle {new}: {errs}"); failed += 1; time.sleep(0.6); continue
        red = gql(M_REDIRECT, {"urlRedirect": {"path": f"/products/{old}", "target": f"/products/{new}"}})
        rerrs = red.get("data", {}).get("urlRedirectCreate", {}).get("userErrors") or red.get("errors")
        if rerrs:
            print(f"  [{i:2}] OK handle {new} — REDIRECT FAILED (fix manually): {rerrs}"); redirect_fail += 1
        else:
            print(f"  [{i:2}] OK   /products/{new}  (+301 from old)")
        ok += 1
        time.sleep(0.8)  # two mutations per product; stay under throttle
    if live:
        print(f"done: {ok} handles changed, {skipped} skipped (drifted), {failed} failed, {redirect_fail} redirects need manual fix")

if __name__ == "__main__":
    main()
