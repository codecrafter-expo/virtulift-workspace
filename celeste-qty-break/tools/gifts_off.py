"""Turn the free-gift ladder off ("no gifts for now", owner, 2026-10-06).

Two places award gifts on this theme family:
  1. the bag (sections/hl-bag via templates/cart.json + cart.halara.json): gift_product / gift_tiers / gift_variant_id /
     gift_threshold. LIVE already has these blank; the dev theme (copied Oct 5) still had the Belt Bag/Tote ladder.
  2. the review step (sections/hl-review via templates/cart.review.json): its template never set gift_tiers, so the
     schema DEFAULT "149:<belt bag>|249:<tote>" applies and assets/hl-review.js reconcileGift() ADDS the gift right
     before checkout - on live too.
Fix: blank the bag's ladder; give the review step an explicit ladder whose thresholds can never be reached, so
reconcileGift() never awards a gift AND removes any gift line already sitting in a cart (it zeroes every listed gift
variant that is not earned). The review step shows no gift messaging, so the unreachable thresholds are never displayed.

    python tools/gifts_off.py <theme_id>            # dry run: prints what would change
    python tools/gifts_off.py <theme_id> --write    # backs up, writes, reads back
    python tools/gifts_off.py <theme_id> --write --restore   # puts the backed-up files back
"""
import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(ROOT, "backup", "gifts")
BELT, TOTE = "44925205282867", "44925205315635"
SWEEP = "999999:%s:a free Belt Bag|999999:%s:a free Tote Bag" % (BELT, TOTE)
BAG_OFF = {"gift_product": "", "gift_tiers": "", "gift_variant_id": "", "gift_threshold": 0}


def fetch(gid, fn):
    q = """query($id:ID!,$n:[String!]){ theme(id:$id){ name role files(filenames:$n, first:2){ nodes { filename
           body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
    t = gql(q, {"id": gid, "n": [fn]})["theme"]
    n = t["files"]["nodes"]
    return t, (n[0]["body"]["content"] if n else None)


def upsert(gid, files):
    m = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){ themeFilesUpsert(themeId:$id, files:$files){
           upsertedThemeFiles { filename } userErrors { filename message } } }"""
    r = gql(m, {"id": gid, "files": files})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("UPSERT FAILED: %s" % json.dumps(r["userErrors"]))
    return [f["filename"] for f in r["upsertedThemeFiles"]]


def split_header(text):
    m = re.match(r"\s*/\*.*?\*/\s*", text, re.S)
    return (text[:m.end()], text[m.end():]) if m else ("", text)


def edit(fn, text):
    head, body = split_header(text)
    data = json.loads(body)
    changes = []
    for sid, sec in data.get("sections", {}).items():
        st = sec.setdefault("settings", {})
        if fn == "templates/cart.review.json" and sec.get("type") == "hl-review":
            if st.get("gift_tiers") != SWEEP:
                changes.append("%s.%s gift_tiers: %r -> %r" % (fn, sid, st.get("gift_tiers", "<schema default 149 Belt Bag | 249 Tote>"), SWEEP))
                st["gift_tiers"] = SWEEP
        elif fn in ("templates/cart.json", "templates/cart.halara.json") and "gift_tiers" in st:
            for k, v in BAG_OFF.items():
                if st.get(k) != v:
                    changes.append("%s.%s %s: %r -> %r" % (fn, sid, k, st.get(k), v))
                    st[k] = v
    return head + json.dumps(data, indent=2, ensure_ascii=False), changes


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    theme = sys.argv[1]; write = "--write" in sys.argv; restore = "--restore" in sys.argv
    gid = "gid://shopify/OnlineStoreTheme/%s" % theme
    os.makedirs(BACKUP, exist_ok=True)
    out = []
    for fn in ("templates/cart.json", "templates/cart.halara.json", "templates/cart.review.json"):
        meta, text = fetch(gid, fn)
        if text is None:
            print("  %s missing - skipped" % fn); continue
        bpath = os.path.join(BACKUP, "%s__%s.BEFORE-GIFTS-OFF" % (theme, fn.replace("/", "__")))
        if restore:
            if os.path.exists(bpath): out.append({"filename": fn, "body": {"type": "TEXT", "value": open(bpath, encoding="utf-8").read()}})
            continue
        new, changes = edit(fn, text)
        print("theme %s (%s, %s)  %s: %s" % (theme, meta["role"], meta["name"][:40], fn, "; ".join(changes) if changes else "no change"))
        if changes:
            if not os.path.exists(bpath):
                open(bpath, "w", encoding="utf-8", newline="").write(text)
            out.append({"filename": fn, "body": {"type": "TEXT", "value": new}})
    if not write:
        print("DRY RUN - nothing sent."); return
    if not out:
        print("nothing to write."); return
    print("upserted:", upsert(gid, out))
    for f in out:   # read back
        _, back = fetch(gid, f["filename"])
        ok = back is not None and (json.loads(split_header(back)[1]) == json.loads(split_header(f["body"]["value"])[1]))
        print("  read-back %s: %s" % (f["filename"], "OK" if ok else "MISMATCH"))


if __name__ == "__main__":
    main()
