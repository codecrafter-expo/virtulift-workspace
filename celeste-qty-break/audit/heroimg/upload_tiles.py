"""Upload the pack-tile JPEGs (celeste-pack-hero-kit/outputs/tiles/) to the dev theme as NEW assets/clx-pack-*.jpg files.

    python audit/heroimg/upload_tiles.py            # dry run: what would be sent, what already exists
    python audit/heroimg/upload_tiles.py --write    # upload (themeFilesUpsert, BASE64, <= 10 files per call) + read-back

Guards: theme 146164154419 only, refused if its role is MAIN; filenames must be assets/clx-pack-(us|sc)-*.jpg; an
existing file with different bytes is never overwritten (pass --replace NAME[,NAME] to allow exactly those). Nothing
else on the theme is touched. Read-back compares every file's size and MD5 with the local bytes.
"""
import base64, glob, hashlib, json, os, re, sys, time

sys.path.insert(0, "C:/Users/keita/OneDrive/Desktop/celeste-pdp-rebuild/tools")
from shopify_api import gql, LIVE_THEME_ID  # noqa: E402

THEME_ID = "146164154419"
GID = "gid://shopify/OnlineStoreTheme/" + THEME_ID
SRC = "C:/Users/keita/OneDrive/Desktop/celeste-pack-hero-kit/outputs/tiles"
NAME_OK = re.compile(r"^assets/clx-pack-(us|sc)-[a-z0-9-]+\.jpg$")
BATCH = 10


def theme_guard():
    if THEME_ID == LIVE_THEME_ID:
        raise SystemExit("REFUSING: %s is the live theme" % THEME_ID)
    t = gql("query($id: ID!){ theme(id:$id){ id name role processing } }", {"id": GID})["theme"]
    if not t:
        raise SystemExit("theme %s not found" % THEME_ID)
    if t["role"] == "MAIN":
        raise SystemExit("REFUSING: theme %s (%s) is MAIN" % (THEME_ID, t["name"]))
    return t


def remote(names):
    q = """query($id: ID!, $n: [String!]){ theme(id: $id){ files(filenames: $n, first: 50){
             nodes { filename size checksumMd5 contentType updatedAt } } } }"""
    out = {}
    for i in range(0, len(names), 50):
        for n in gql(q, {"id": GID, "n": names[i:i + 50]})["theme"]["files"]["nodes"]:
            out[n["filename"]] = n
    return out


def md5_forms(b):
    h = hashlib.md5(b)
    return {h.hexdigest(), base64.b64encode(h.digest()).decode()}


def main():
    write = "--write" in sys.argv
    replace = set(sys.argv[sys.argv.index("--replace") + 1].split(",")) if "--replace" in sys.argv else set()
    t = theme_guard()
    print("theme %s  role=%s  name=%r" % (THEME_ID, t["role"], t["name"]))
    local = {}
    for p in sorted(glob.glob(os.path.join(SRC, "clx-pack-*.jpg"))):
        name = "assets/" + os.path.basename(p)
        if not NAME_OK.match(name):
            raise SystemExit("refusing unexpected file name: " + name)
        local[name] = open(p, "rb").read()
    if len(local) != 24:
        raise SystemExit("expected 24 tile JPEGs in %s, found %d" % (SRC, len(local)))
    before = remote(sorted(local))
    send = []
    for name, b in local.items():
        r = before.get(name)
        if r is None:
            send.append(name)
        elif r["checksumMd5"] in md5_forms(b) and int(r["size"]) == len(b):
            print("  identical on theme, skip  %s" % name)
        elif os.path.basename(name) in replace or name in replace:
            send.append(name)
        else:
            raise SystemExit("REFUSING: %s already exists on the theme with different bytes (size %s). "
                             "Pass --replace %s to overwrite it." % (name, r["size"], os.path.basename(name)))
    print("%d new file(s) to upload, %d already identical" % (len(send), len(local) - len(send)))
    if not write:
        for n in send:
            print("  would upload %-46s %6d bytes" % (n, len(local[n])))
        print("DRY RUN - nothing sent. Re-run with --write.")
        return
    m = """mutation($id: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!){
             themeFilesUpsert(themeId: $id, files: $files){ job { id done } upsertedThemeFiles { filename } userErrors { filename code message } } }"""
    for i in range(0, len(send), BATCH):
        chunk = send[i:i + BATCH]
        files = [{"filename": n, "body": {"type": "BASE64", "value": base64.b64encode(local[n]).decode()}} for n in chunk]
        r = gql(m, {"id": GID, "files": files})["themeFilesUpsert"]
        if r["userErrors"]:
            raise SystemExit("UPSERT FAILED: " + json.dumps(r["userErrors"], indent=1))
        print("  call %d: %d file(s) upserted, job %s" % (i // BATCH + 1, len(r["upsertedThemeFiles"]),
                                                        (r.get("job") or {}).get("id")))
    # read back until every file is there with the right bytes (the upsert job is asynchronous)
    for attempt in range(20):
        back = remote(sorted(local))
        bad = [n for n, b in local.items()
               if n not in back or int(back[n]["size"]) != len(b) or back[n]["checksumMd5"] not in md5_forms(b)]
        if not bad:
            break
        time.sleep(3)
    print("\nread-back (%d files):" % len(local))
    for n in sorted(local):
        r = back.get(n) or {}
        ok = n not in bad
        print("  %-4s %-46s %6s bytes  md5 %s  %s" % ("OK" if ok else "BAD", n, r.get("size"), r.get("checksumMd5"), r.get("contentType")))
    if bad:
        raise SystemExit("READ-BACK MISMATCH: " + ", ".join(bad))
    print("all %d match the local bytes (size + MD5)." % len(local))


if __name__ == "__main__":
    main()
