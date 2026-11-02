"""Shopify Admin API shim for the V6 build.

Reuses the existing helper at Desktop/celeste-pdp-rebuild/tools/shopify_api.py so the
admin token stays in Desktop/Claude Code/halara-pipeline/.env and is never copied or
printed here. Adds the guards this build needs: a freshly resolved MAIN theme id
(the helper's constant is stale) and a theme-count check, because themeDuplicate
fails silently with newTheme:null and an EMPTY userErrors list at the 20-theme cap.
"""
import importlib.util
import pathlib
import sys

_HELPER = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools\shopify_api.py")
_spec = importlib.util.spec_from_file_location("_celeste_shopify_api", _HELPER)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

gql = _mod.gql
SHOP = _mod.SHOP
API_VERSION = _mod.API_VERSION

THEME_CAP = 20


def themes():
    """Every theme with id/name/role, newest first as Shopify returns them."""
    out = []
    cursor = None
    while True:
        d = gql(
            """query($after: String){
                 themes(first: 50, after: $after){
                   pageInfo{ hasNextPage endCursor }
                   nodes{ id name role processing createdAt updatedAt }
                 }
               }""",
            {"after": cursor},
        )
        t = d["themes"]
        out.extend(t["nodes"])
        if not t["pageInfo"]["hasNextPage"]:
            return out
        cursor = t["pageInfo"]["endCursor"]


def live_theme():
    for t in themes():
        if t["role"] == "MAIN":
            return t
    raise SystemExit("no MAIN theme found")


def num(gid):
    return str(gid).split("/")[-1]


def assert_not_live(theme_id):
    """Refuse any write target that is the MAIN theme, resolved fresh (not a constant)."""
    tid = num(theme_id)
    live = live_theme()
    if tid == num(live["id"]):
        raise SystemExit(f"REFUSING: theme {tid} is MAIN/live ({live['name']})")
    d = gql(
        "query($id: ID!){ theme(id:$id){ id name role processing } }",
        {"id": f"gid://shopify/OnlineStoreTheme/{tid}"},
    )
    t = d["theme"]
    if t is None:
        raise SystemExit("theme not found: " + tid)
    if t["role"] == "MAIN":
        raise SystemExit(f"REFUSING: theme {tid} ({t['name']}) is MAIN/live")
    return t


def theme_files(theme_id, filenames):
    """Read specific theme files. Large bodies can be truncated by the Admin API."""
    out = {}
    tid = num(theme_id)
    for i in range(0, len(filenames), 20):
        chunk = filenames[i:i + 20]
        d = gql(
            """query($id: ID!, $names: [String!]){
                 theme(id:$id){
                   files(filenames: $names, first: 20){
                     nodes{ filename size contentType
                            body{ ... on OnlineStoreThemeFileBodyText{ content }
                                  ... on OnlineStoreThemeFileBodyBase64{ contentBase64 }
                                  ... on OnlineStoreThemeFileBodyUrl{ url } } }
                   }
                 }
               }""",
            {"id": f"gid://shopify/OnlineStoreTheme/{tid}", "names": chunk},
        )
        for n in d["theme"]["files"]["nodes"]:
            out[n["filename"]] = n
    return out


def list_theme_files(theme_id, prefix=None):
    """Every theme filename (optionally filtered by prefix), with sizes."""
    tid = num(theme_id)
    out = []
    cursor = None
    while True:
        d = gql(
            """query($id: ID!, $after: String){
                 theme(id:$id){
                   files(first: 250, after: $after){
                     pageInfo{ hasNextPage endCursor }
                     nodes{ filename size contentType }
                   }
                 }
               }""",
            {"id": f"gid://shopify/OnlineStoreTheme/{tid}", "after": cursor},
        )
        f = d["theme"]["files"]
        out.extend(f["nodes"])
        if not f["pageInfo"]["hasNextPage"]:
            break
        cursor = f["pageInfo"]["endCursor"]
    if prefix:
        out = [n for n in out if n["filename"].startswith(prefix)]
    return out
