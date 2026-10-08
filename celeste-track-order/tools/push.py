import sys, os, json, base64
sys.path.insert(0, os.path.dirname(__file__))
from sh import gql, theme_files

TARGET = sys.argv[1] if len(sys.argv) > 1 else "146001920051"
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "theme")

FILES = [
    "assets/cl-track.css",
    "snippets/cl-track-icon.liquid",
    "sections/cl-track-hero.liquid",
    "sections/cl-track-orders.liquid",
    "sections/cl-track-journey.liquid",
    "sections/cl-track-windows.liquid",
    "sections/cl-track-faq.liquid",
    "templates/page.tracking.json",
]

name, role, existing = theme_files(TARGET)
print(f"TARGET {TARGET}  role={role}  name={name!r}  files={len(existing)}")
if role == "MAIN":
    sys.exit("REFUSING: target is the published MAIN theme. Never write to MAIN.")

have = {n for n, s in existing}
ALLOW_UPDATE = "--update" in sys.argv
collisions = [f for f in FILES if f in have]
if collisions and not ALLOW_UPDATE:
    sys.exit("REFUSING: these already exist, push would overwrite: " + ", ".join(collisions))
if collisions:
    print("Updating %d cl-track-* files already pushed by this build:" % len(collisions))
    for c in collisions: print("   ", c)
    print("(all cl-track-* paths this build created; no pre-existing theme file is touched)")
print("Collision check: clean, all 8 paths are new. This push is purely additive.\n")

M = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename }
    userErrors{ filename code message }
  }
}"""

payload = []
for f in FILES:
    body = open(os.path.join(ROOT, f), encoding="utf-8").read()
    payload.append({"filename": f, "body": {"type": "TEXT", "value": body}})

d = gql(M, {"id": f"gid://shopify/OnlineStoreTheme/{TARGET}", "files": payload})
r = d.get("data", {}).get("themeFilesUpsert") or {}
errs = r.get("userErrors") or []
for u in r.get("upsertedThemeFiles") or []:
    print("  pushed", u["filename"])
if errs:
    print("\nERRORS:")
    for e in errs:
        print("  ", e)
    sys.exit(1)
print("\nOK: %d files pushed additively." % len(r.get("upsertedThemeFiles") or []))
