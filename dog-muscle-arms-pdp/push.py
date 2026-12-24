"""Push theme/ to the Dog Muscle Arms draft theme, or copy the finished pages to the live theme.

  python push.py                       everything except templates, to the draft
  python push.py page.gym-dog.json     also this template (they are skipped so theme editor changes survive)
  python push.py --live                to the live theme, only with the owner's OK for that change
  python push.py --live --only sections/gd-main.liquid     just the named files, when the rest is not approved yet

--live only sends what the draft already holds, adds or updates only this project's own files,
never publishes a theme, and reads every file back afterwards."""
import base64, hashlib, json, pathlib, re, sys, urllib.request
DRAFT = "gid://shopify/OnlineStoreTheme/148418756659"
OURS = re.compile(r"(snippets|sections|assets)/(gd|fd)-[\w-]+\.\w+|assets/(gym|flex)-dog\.(css|js)|layout/theme\.gym-dog\.liquid|templates/(page|product)\.(gym-dog|flex-dog|flex-dog-addon)\.json")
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

root = pathlib.Path(__file__).parent / "theme"
files = {p.relative_to(root).as_posix(): p for d in ("snippets", "assets", "layout", "sections", "templates") for p in sorted((root / d).iterdir())}
bad = [n for n in files if not OURS.fullmatch(n)]
if bad: raise SystemExit(f"Not this project's files: {bad}")

def body(f):
    """Images and clips go up as base64, everything else as text."""
    if f.suffix in (".webp", ".png", ".jpg", ".gif"): return {"type": "BASE64", "value": base64.b64encode(f.read_bytes()).decode()}
    return {"type": "TEXT", "value": f.read_text(encoding="utf8")}

def held(theme):
    """What the theme holds now: {name: matches our copy}. Shopify reformats templates, so those compare as data."""
    q = "query($id:ID!,$n:[String!]!){theme(id:$id){role files(first:100,filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}"
    t = gql(q, {"id": theme, "n": list(files)})["theme"]
    def same(n):
        f = files[n["filename"]]
        if f.suffix != ".json": return n["checksumMd5"] == hashlib.md5(f.read_bytes()).hexdigest()
        return json.loads(re.sub(r"^\s*/\*.*?\*/", "", n["body"]["content"], flags=re.S)) == json.loads(f.read_text(encoding="utf8"))
    return t["role"], {n["filename"]: same(n) for n in t["files"]["nodes"]}

def send(theme, names):
    for part in ([n for n in names if not n.startswith("templates/")], [n for n in names if n.startswith("templates/")]):
        if not part: continue
        res = gql("mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{filename message}}}",
            {"t": theme, "f": [{"filename": n, "body": body(files[n])} for n in part]})["themeFilesUpsert"]
        done = [x["filename"] for x in res["upsertedThemeFiles"]]
        print(done, res["userErrors"])
        if res["userErrors"] or len(done) != len(part): raise SystemExit(1)

role, draft = held(DRAFT)
if role != "UNPUBLISHED": raise SystemExit(f"The draft theme is now {role}; stopping")
if "--live" not in sys.argv:
    send(DRAFT, [n for n in files if not draft.get(n) and (not n.startswith("templates/") or files[n].name in sys.argv)])
    left = [n for n, ok in held(DRAFT)[1].items() if not ok]
    if left: print("The draft holds different copies of:", left)
else:
    waiting = [n for n in files if not draft.get(n)]
    if waiting: raise SystemExit(f"Push and check these on the draft first: {waiting}")
    live = gql("{themes(first:2,roles:[MAIN]){nodes{id name}}}", {})["themes"]["nodes"]
    if len(live) != 1: raise SystemExit(live)
    theme = live[0]["id"]; before = held(theme)[1]
    print("Live theme:", theme, live[0]["name"], "| already there:", len(before), "| to send:", len(files) - sum(before.values()))
    only = sys.argv[sys.argv.index("--only") + 1:] if "--only" in sys.argv else list(files)
    if not only or set(only) - set(files): raise SystemExit(f"Unknown files: {only}")
    print("Sending:", [n for n in only if not before.get(n)])
    if "--dry-run" in sys.argv: raise SystemExit(0)
    send(theme, [n for n in only if not before.get(n)])
    after = held(theme)[1]; print("On the live theme and matching:", sum(after.values()), "of", len(files), [n for n in files if not after.get(n)])
