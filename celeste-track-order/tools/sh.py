import json, os, sys, urllib.request, urllib.error
ENVPATH = os.environ.get("CL_ENV", "C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env")
def load(p):
    d = {}
    for ln in open(p, encoding="utf-8"):
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            d[k] = v.strip().strip('"').strip("'")
    return d
E = load(ENVPATH)
SHOP = E["SHOPIFY_SHOP"]; TOK = E["SHOPIFY_ADMIN_TOKEN"]; VER = E.get("SHOPIFY_API_VERSION", "2024-10")
LIVE_THEME_ID = "146022301747"
def gql(q, v=None):
    body = json.dumps({"query": q, "variables": v or {}}).encode()
    r = urllib.request.Request(f"https://{SHOP}/admin/api/{VER}/graphql.json", data=body,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(r).read())
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:2000]); raise
def rest(path, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(f"https://{SHOP}/admin/api/{VER}/{path}", data=data, method=method,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(r).read() or b"{}")
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:2000]); raise
def theme_files(theme_id):
    q = """query($id:ID!,$after:String){ theme(id:$id){ name role files(first:250, after:$after){
        pageInfo{hasNextPage endCursor} nodes{ filename size } } } }"""
    gid = f"gid://shopify/OnlineStoreTheme/{theme_id}"; after = None; out = []
    while True:
        d = gql(q, {"id": gid, "after": after}); t = d["data"]["theme"]; f = t["files"]
        out += [(n["filename"], n["size"]) for n in f["nodes"]]
        if not f["pageInfo"]["hasNextPage"]: break
        after = f["pageInfo"]["endCursor"]
    return t["name"], t["role"], out
def read_files(theme_id, filenames):
    q = """query($id:ID!,$fn:[String!]){ theme(id:$id){ files(filenames:$fn, first:50){ nodes{
        filename body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
    gid = f"gid://shopify/OnlineStoreTheme/{theme_id}"; out = {}
    for i in range(0, len(filenames), 20):
        d = gql(q, {"id": gid, "fn": filenames[i:i+20]})
        for n in d["data"]["theme"]["files"]["nodes"]:
            out[n["filename"]] = (n["body"] or {}).get("content", "")
    return out
