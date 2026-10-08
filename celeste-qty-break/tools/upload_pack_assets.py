"""Upload the pack-tile photos (celeste-pack-hero-kit/outputs/tiles/clx-pack-*.jpg) to a theme as assets/<name>,
then read every one back (size + MD5). Refuses the published theme unless --i-know-this-is-live is passed.
    python tools/upload_pack_assets.py <theme_id> [--write] [--i-know-this-is-live] [--gallery]
--gallery uploads the gallery photos instead (outputs/gallery/clx-pack-us-*.jpg: the pack photos from tools/make_heroes.py
and single photos the gallery shows from theme files, e.g. clx-pack-us-black-front.jpg)."""
import sys, os, glob, base64, hashlib, json
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402
TILES = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pack-hero-kit", "outputs", "tiles")
def main():
    theme = sys.argv[1]; write = "--write" in sys.argv; live_ok = "--i-know-this-is-live" in sys.argv
    gid = "gid://shopify/OnlineStoreTheme/%s" % theme
    t = gql("query($id:ID!){ theme(id:$id){ name role } }", {"id": gid})["theme"]
    print("theme", theme, t["role"], t["name"])
    if t["role"] == "MAIN" and not live_ok:
        raise SystemExit("REFUSED: published theme; pass --i-know-this-is-live once the owner has said to ship.")
    if "--gallery" in sys.argv:
        files = sorted(glob.glob(os.path.join(os.path.dirname(TILES), "gallery", "clx-pack-us-*.jpg")))
    else:
        files = sorted(glob.glob(os.path.join(TILES, "clx-pack-*.jpg")))
    local = {"assets/" + os.path.basename(f): (open(f, "rb").read()) for f in files}
    print(len(local), "local files")
    if not write:
        print("DRY RUN"); return
    names = list(local)
    for i in range(0, len(names), 10):
        batch = [{"filename": n, "body": {"type": "BASE64", "value": base64.b64encode(local[n]).decode()}} for n in names[i:i + 10]]
        r = gql("""mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){ themeFilesUpsert(themeId:$id, files:$f){
                   upsertedThemeFiles { filename } userErrors { filename message } } }""", {"id": gid, "f": batch})["themeFilesUpsert"]
        if r["userErrors"]: raise SystemExit("UPSERT FAILED: " + json.dumps(r["userErrors"]))
        print("  upserted", len(r["upsertedThemeFiles"]))
    back = gql("""query($id:ID!){ theme(id:$id){ files(filenames:["assets/clx-pack-*"], first:100){ nodes { filename size checksumMd5 } } } }""", {"id": gid})["theme"]["files"]["nodes"]
    bm = {n["filename"]: n for n in back}
    bad = [n for n in names if n not in bm or int(bm[n]["size"]) != len(local[n]) or bm[n]["checksumMd5"] != hashlib.md5(local[n]).hexdigest()]
    print("read-back:", len(names) - len(bad), "/", len(names), "match", ("; MISMATCH: %s" % bad) if bad else "")
    if bad: raise SystemExit(1)
if __name__ == "__main__":
    main()
