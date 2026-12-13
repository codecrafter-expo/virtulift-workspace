# -*- coding: utf-8 -*-
"""Where does "Black Friday" live on the LIVE theme?"""
import io, json, re
import mr_lib
THEME = "146022301747"
QL = """query($id:ID!,$cur:String){ theme(id:$id){ name role
  files(first:250, after:$cur){ pageInfo{hasNextPage endCursor} nodes{ filename } } } }"""
cur, names = None, []
while True:
    d = mr_lib.gql(QL, {"id": "gid://shopify/OnlineStoreTheme/%s" % THEME, "cur": cur})
    t = d["theme"]
    names += [n["filename"] for n in t["files"]["nodes"]]
    if not t["files"]["pageInfo"]["hasNextPage"]:
        break
    cur = t["files"]["pageInfo"]["endCursor"]
print("theme %r [%s], %d files" % (t["name"].encode("ascii", "replace").decode(), t["role"], len(names)))
text = [n for n in names if not n.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg",
                                            ".woff", ".woff2", ".eot", ".ttf", ".ico", ".mp4", ".webm"))]
pat = re.compile(r"black friday", re.I)
hits = {}
for i in range(0, len(text), 40):
    got = mr_lib.read_files(THEME, text[i:i+40])["files"]
    for n, f in got.items():
        body = f["content"] or ""
        if pat.search(body):
            lines = [(k + 1, l.strip()) for k, l in enumerate(body.split("\n")) if pat.search(l)]
            hits[n] = {"md5": f["checksumMd5"], "lines": lines}
print("")
print("%d file(s) mention Black Friday:" % len(hits))
for n, h in sorted(hits.items()):
    print("")
    print("%s  md5=%s" % (n, h["md5"]))
    for ln, l in h["lines"][:6]:
        snip = l if len(l) < 240 else l[:240] + "..."
        print("   %5d  %s" % (ln, snip))
io.open("bf-hits.json", "w", encoding="utf-8", newline="\n").write(json.dumps(hits, indent=1))
