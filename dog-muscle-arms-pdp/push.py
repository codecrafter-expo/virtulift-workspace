"""Push theme/ to the unpublished Dog Muscle Arms draft theme. Refuses the live theme.

Templates are skipped so theme editor changes are not overwritten; name one to push it,
e.g. python push.py page.gym-dog.json"""
import json, pathlib, sys, urllib.request
THEME = "gid://shopify/OnlineStoreTheme/148418756659"
ENV = pathlib.Path(r"C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env")
env = dict(l.split("=", 1) for l in ENV.read_text(encoding="utf8").splitlines() if "=" in l and not l.startswith("#"))
env = {k.strip(): v.strip().strip("\"'") for k, v in env.items()}

def gql(q, v):
    r = urllib.request.Request(f"https://{env['SHOPIFY_SHOP']}/admin/api/{env['SHOPIFY_API_VERSION']}/graphql.json",
        json.dumps({"query": q, "variables": v}).encode(),
        {"Content-Type": "application/json", "X-Shopify-Access-Token": env["SHOPIFY_ADMIN_TOKEN"]})
    d = json.load(urllib.request.urlopen(r, timeout=60))
    if d.get("errors"): raise SystemExit(d["errors"])
    return d["data"]

role = gql("query($id:ID!){theme(id:$id){role}}", {"id": THEME})["theme"]["role"]
if role != "UNPUBLISHED": raise SystemExit(f"Refusing to write to a {role} theme")
root = pathlib.Path(__file__).parent / "theme"
files = [p for d in ("snippets", "assets", "layout", "sections", "templates") for p in sorted((root / d).iterdir())]
for batch in ([f for f in files if f.parent.name != "templates"], [f for f in files if f.parent.name == "templates"]):
    if batch and batch[0].parent.name == "templates": batch = [f for f in batch if f.name in sys.argv]
    if not batch: continue
    res = gql("mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{filename message}}}",
        {"t": THEME, "f": [{"filename": f.relative_to(root).as_posix(), "body": {"type": "TEXT", "value": f.read_text(encoding="utf8")}} for f in batch]})["themeFilesUpsert"]
    print([x["filename"] for x in res["upsertedThemeFiles"]], res["userErrors"])
    if res["userErrors"]: raise SystemExit(1)
