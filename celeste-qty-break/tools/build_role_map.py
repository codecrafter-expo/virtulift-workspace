"""Build the pack-gallery role map for a pack page from the product's own media.

    python tools/build_role_map.py <handle>                       # print the map + the audit
    python tools/build_role_map.py <handle> --out <path>          # write the JSON document
    python tools/build_role_map.py <handle> --compare <path>      # diff against a map already on disk
    python tools/build_role_map.py <handle> --metafield           # dry run the metafield write
    python tools/build_role_map.py <handle> --metafield --write   # write custom.pack_gallery_roles

The document this emits is exactly what `snippets/clx-pack-gallery.liquid` reads out of
`custom.pack_gallery_roles`:

    {"roles": {"<Colour>": {"front": <media id | "asset:<theme file>">, ...}, ...},
     "details": <media id | "asset:<file>" | null>,
     "fabric":  {"default": ..., "<Colour>": ...}}

`_meta` is carried alongside for provenance; the snippet ignores every key it does not name.

WHAT A ROLE IS
    front    the straight on-model front, waist-down - the slot-2 photo of every pack
    front2   the front-3/4 with a hand in the side pocket (stands in for `front`)
    full     the full-body frame, face visible
    back     the back, waist-down
    profile  the side-walk profile, waist-down
    crop     the side-pocket close-up
A role with no photo is left out. `clx-pack-gallery.liquid` has its own fallback chain
(front -> front2 -> full, profile -> front2, crop -> front2 -> back, ...), so an omission
degrades to a real photo of the same colour instead of a hole. Never invent a slot.

WHERE THE CLASSIFICATION COMES FROM
    The Admin API gives alt text, order and dimensions. It does NOT say which way the model is
    facing, so the *position* of each view inside a colour's own run is measured once per shoot
    and recorded in LAYOUTS/SHOOTS below, with the evidence named. Two sources are supported:

      --inventory <file>   derive the slots from a measured media inventory that carries
                           role/view/framing per photo (audit/data/gallery/celeste_media.json).
                           This is the check: it must reproduce SHOOTS, or the shoot changed.
      (default)            apply the recorded per-colour layout to the live media order.

    Either way the media ids always come from a live read, so a re-ordered or replaced photo is
    picked up, and a colour whose run no longer has that many photos is reported, not guessed.

HOUSE RULES THIS TOOL OBEYS
    - Colours are matched on alt == colour name, EXACTLY. The plus catalogue carries `Black` and
      `Hazelnut Black`; a substring match pulls 14 photos from two colourways.
    - `--write` refuses any product that is not an UNLISTED/DRAFT copy. The live PDPs are
      customer-facing and the owner gates those.
"""
import sys, os, json, argparse, collections

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_PX = 200          # anything smaller is an 80x80 colour chip, never a gallery photo
NAMESPACE, KEY = "custom", "pack_gallery_roles"

# the order the snippet has always emitted, so a regenerated map diffs clean against the old one
ORDER = ["front", "front2", "full", "back", "profile", "crop"]

# ---------------------------------------------------------------- measured shoots -------------
# role -> 1-based position inside ONE colour's catalogue photos (chips already dropped).
LAYOUTS = {
    # --- UltraSculpt straight catalogue, measured 2026-10-06 into audit/data/gallery/celeste_media.json
    "S": {"front": 2, "front2": 4, "full": 7, "back": 3, "profile": 1, "crop": 6},
    "T": {"front": 3, "front2": 1, "full": 7, "back": 2, "profile": 4, "crop": 6},
    "H": {"front": 3, "front2": 4, "full": 7, "back": 2, "profile": 1, "crop": 6},
    "F": {"front": 3, "full": 7, "back": 2, "profile": 1, "crop": 5},
    "B": {"front2": 9, "full": 10, "back": 8, "crop": 7},
    "D": {"front2": 8, "back": 7, "crop": 6},
    # --- UltraSculpt Plus catalogue, measured 2026-10-08 off the product's own media (contact
    #     sheets of all 85 photos). Running order is: 1 front-3/4 hand in pocket, 2 back,
    #     3 straight front, 4 pocket close-up, 5 back close-up, 6 waistband close-up, 7 full body.
    #     There is NO side-walk profile anywhere in this shoot, so `profile` is absent by design.
    "P": {"front": 3, "front2": 1, "back": 2, "crop": 4, "full": 7},
    # Deep Woodland Green: #1 carries a "Flat Tummy Effect" callout overlay - not a clean model
    # photo, so it cannot play front2.
    "Pc": {"front": 3, "back": 2, "crop": 4, "full": 7},
    # Iceberg Green: the pocket close-up and the waistband close-up are swapped (crop is #6).
    "Pi": {"front": 3, "front2": 1, "back": 2, "crop": 6, "full": 7},
    # Dawn Brown: 8 photos - #1 is the callout overlay and #2 is a fabric card with
    # "Halara UltraSculpt" rendered into the PIXELS. Both are excluded; the rest shift by one.
    "Pd": {"front": 4, "back": 3, "crop": 5, "full": 8},
}

SHOOTS = {
    "ultrasculpt-high-rise-pocket-legging-packs": {
        "evidence": "audit/data/gallery/celeste_media.json (235 media, 2026-10-06; re-read 2026-10-08, order unchanged)",
        "default": "S",
        "colours": {"Black": "B", "Dawn Brown": "D", "Tibetan Red": "T", "Almond Milk": "T",
                    "Hot Fudge": "H", "Fusion Coral": "F"},
    },
    "ultrasculpt-plus-pocket-legging-packs": {
        "evidence": "contact sheets of all 85 catalogue photos, 2026-10-08 (this tool's run)",
        "default": "P",
        "colours": {"Deep Woodland Green": "Pc", "Iceberg Green": "Pi", "Dawn Brown": "Pd"},
    },
}

# photos a colour does not carry on the product, supplied as theme files instead. `asset:<file>`
# is resolved by the snippet with `| asset_url`, so the map stays theme-independent.
OVERRIDES = {
    "ultrasculpt-high-rise-pocket-legging-packs": {
        # the original straight front was removed from the product on 2026-10-01; the owner's own
        # file is on the theme (PACK-GALLERY-PLAN.md, decision 1).
        "Black": {"front": "asset:clx-pack-us-black-front.jpg",
                  "profile": "asset:clx-pack-us-black-side.jpg"},
        "Dawn Brown": {"front": "asset:clx-pack-us-dawn-brown-front.jpg",
                       "full": "asset:clx-pack-us-dawn-brown-full.jpg",
                       "profile": "asset:clx-pack-us-dawn-brown-side.jpg"},
    },
}

# the two shared slots: TC's DETAILS callout (slot 3) and the fabric card (last).
EXTRAS = {
    "ultrasculpt-high-rise-pocket-legging-packs": {
        "details": "asset:clx-pack-us-details.jpg",
        "fabric": {"default": "asset:clx-pack-us-fabric-card-black.jpg",
                   "Hot Fudge": "asset:clx-pack-us-fabric-card-hot-fudge.jpg",
                   "Chocolate Torte": "asset:clx-pack-us-fabric-card-hot-fudge.jpg"},
    },
    # Plus has no DETAILS callout and no fabric card yet: assets/clx-pack-pl-* do not exist on
    # theme 146164154419 (checked 2026-10-08). Leaving them out drops the slot; it does NOT
    # borrow the straight legging's callout, which is a different garment.
    "ultrasculpt-plus-pocket-legging-packs": {"details": None, "fabric": {}},
}

# ---------------------------------------------------------------- shopify ----------------------
P_Q = """query($q:String!){ products(first:1, query:$q){ nodes{ id handle title status templateSuffix
  options{ name values }
  metafields(namespace:"custom", first:50){ nodes{ key type value } } } } }"""
M_Q = """query($id:ID!,$c:String){ product(id:$id){ media(first:250, after:$c){
  pageInfo{ hasNextPage endCursor }
  nodes{ id alt mediaContentType ... on MediaImage { image { width height } } } } } }"""
SET = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){
  metafields{ key namespace type updatedAt } userErrors{ field message } } }"""


def gid_num(gid):
    return int(str(gid).rsplit("/", 1)[1])


def read_product(handle):
    nodes = gql(P_Q, {"q": "handle:%s" % handle})["products"]["nodes"]
    if not nodes:
        raise SystemExit("no product with handle %r" % handle)
    p = nodes[0]
    cur, media = None, []
    while True:
        d = gql(M_Q, {"id": p["id"], "c": cur})["product"]["media"]
        media += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    p["media"] = media
    return p


def colour_runs(product):
    """{colour: [media id, ...]} in product order, alt matched EXACTLY, colour chips dropped."""
    opt = [o for o in product["options"] if o["name"].strip().lower() in ("color", "colour")]
    if not opt:
        raise SystemExit("product has no Color option - the gallery has nothing to key on")
    names = opt[0]["values"]
    norm = {n.strip().casefold(): n for n in names}
    runs = collections.OrderedDict((n, []) for n in names)
    dropped = collections.Counter()
    for m in product["media"]:
        img = m.get("image") or {}
        name = norm.get(str(m.get("alt") or "").strip().casefold())
        if name is None:
            dropped["alt is not a colour name"] += 1
            continue
        if (img.get("width") or 0) < MIN_PX:
            dropped["colour chip under %dpx" % MIN_PX] += 1
            continue
        if m.get("mediaContentType") != "IMAGE":
            dropped["not an image"] += 1
            continue
        runs[name].append(gid_num(m["id"]))
    return runs, dict(dropped)


# ---------------------------------------------------------------- classification ---------------
def from_inventory(path, runs):
    """Slots from a measured inventory that carries role/view/framing per photo."""
    inv = json.load(open(path, encoding="utf-8"))
    out, seen = {}, {}
    for it in inv["items"]:
        mid = gid_num(it["media_id"])
        role, view = it.get("role") or "", (it.get("view") or "").lower()
        framing = it.get("framing") or ""
        slot = None
        if role in ("on-model front", "side") and framing == "full-body":
            slot = "full"                               # framing decides first: Fusion Coral's
                                                        # full-body frame is a front-3/4, not a front2
        elif role == "on-model front":
            slot = "front2" if ("3/4" in view or "hand in" in view) else "front"
        elif role == "back":
            slot = "back"
        elif role == "side":
            slot = "profile"
        elif role == "detail" and "pocket" in view:
            slot = "crop"
        if slot is None:
            continue
        for colour, ids in runs.items():
            if mid in ids:
                d = out.setdefault(colour, {})
                if slot not in d:                      # first photo of a kind wins, as the map does
                    d[slot] = mid
                    seen.setdefault(colour, []).append((slot, ids.index(mid) + 1))
                break
    return out


def from_layout(handle, runs):
    """Slots from the recorded per-colour layout applied to the live media order."""
    shoot = SHOOTS.get(handle)
    if not shoot:
        raise SystemExit("no measured shoot for handle %r. Measure it (contact sheet every colour's\n"
                         "photos in order), add a LAYOUTS entry and a SHOOTS entry, then re-run." % handle)
    out, short = {}, []
    for colour, ids in runs.items():
        name = shoot["colours"].get(colour, shoot["default"])
        table = LAYOUTS[name]
        d = {}
        for role in ORDER:
            pos = table.get(role)
            if pos is None:
                continue
            if pos > len(ids):
                short.append("%s: layout %s wants photo #%d for %r but the colour has %d"
                             % (colour, name, pos, role, len(ids)))
                continue
            d[role] = ids[pos - 1]
        out[colour] = d
    return out, short


def apply_overrides(handle, roles):
    hits = []
    for colour, over in (OVERRIDES.get(handle) or {}).items():
        if colour not in roles:
            hits.append("override for %r but the product has no such colour" % colour)
            continue
        for role, val in over.items():
            roles[colour][role] = val
            hits.append("%s.%s <- %s" % (colour, role, val))
    return hits


def ordered(roles):
    out = collections.OrderedDict()
    for colour, d in roles.items():
        if not d:
            continue
        out[colour] = collections.OrderedDict((r, d[r]) for r in ORDER if r in d)
    return out


# ---------------------------------------------------------------- compare ----------------------
def as_roles(doc):
    return doc.get("roles", doc) if isinstance(doc, dict) else {}


def same_value(a, b):
    """`asset:x.jpg` and a rendered `//.../assets/x.jpg?v=1` are the same photo."""
    if a == b:
        return True
    for x, y in ((a, b), (b, a)):
        if isinstance(x, str) and x.startswith("asset:") and isinstance(y, str):
            return os.path.basename(y.split("?")[0]) == x[len("asset:"):]
    return str(a) == str(b)


def compare(new, old_path):
    old = as_roles(json.load(open(old_path, encoding="utf-8")))
    diffs = []
    for colour in sorted(set(new) | set(old)):
        a, b = new.get(colour), old.get(colour)
        if a is None or b is None:
            diffs.append("%s: %s" % (colour, "only in the new map" if b is None else "only in %s" % old_path))
            continue
        for role in sorted(set(a) | set(b)):
            if role not in a:
                diffs.append("%s.%s: missing from the new map (was %s)" % (colour, role, b[role]))
            elif role not in b:
                diffs.append("%s.%s: new (%s)" % (colour, role, a[role]))
            elif not same_value(a[role], b[role]):
                diffs.append("%s.%s: %s -> %s" % (colour, role, b[role], a[role]))
    return diffs


# ---------------------------------------------------------------- pack photos ------------------
def pack_photo_audit(product, runs):
    """Which line-ups have no pack photo. The gallery degrades to the first colour's model front
    (clx-pack-gallery.liquid packList: the hero node is only added when the preset carries one),
    so this is a record of what is standing in, not of a hole."""
    cfg, source = None, None
    for m in product["metafields"]["nodes"]:
        if m["key"] == "pack_config":
            try:
                cfg, source = json.loads(m["value"]), "custom.pack_config"
            except ValueError:
                cfg, source = {}, "custom.pack_config (unparseable)"
    if cfg is None:
        return {"line_ups_read_from": "nothing on the product",
                "note": "custom.pack_config is absent, so the line-ups (and their pack photos) come "
                        "from the hardcoded `case pk_p.handle` block in snippets/clx-pack.liquid. "
                        "This audit cannot see them; read that block."}
    missing, have, lead = [], [], []
    for tier, key in ((3, "presets"), (6, "presets6")):
        for i, p in enumerate(cfg.get(key) or []):
            cols = p.get("colours") or p.get("colors") or []
            first = cols[0] if cols else None
            (have if (p.get("image") or p.get("hero")) else missing).append(
                {"tier": tier, "index": i, "colours": cols, "stands_in_with": first})
            if first and first not in lead:
                lead.append(first)
    return {
        "line_ups_read_from": source,
        "presets_with_a_pack_photo": have,
        "presets_with_no_pack_photo": missing,
        "colours_standing_in_as_slot_1": [c for c in lead if any(
            m["stands_in_with"] == c for m in missing)],
        "degrade_rule": "no pack photo -> slot 1 is that line-up's first colour's model front "
                        "(role `front`), not an empty slot",
        "front_available_for_those_colours": {c: bool(runs.get(c)) for c in lead},
    }


# ---------------------------------------------------------------- main -------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("handle")
    ap.add_argument("--inventory", help="measured media inventory with role/view/framing per photo")
    ap.add_argument("--compare", help="a role map already on disk to diff against")
    ap.add_argument("--out", help="write the JSON document here")
    ap.add_argument("--metafield", action="store_true", help="set custom.pack_gallery_roles")
    ap.add_argument("--write", action="store_true", help="actually write (metafield)")
    a = ap.parse_args()

    p = read_product(a.handle)
    runs, dropped = colour_runs(p)
    print("product %s  %s  %s  template=%s" % (gid_num(p["id"]), p["handle"], p["status"], p["templateSuffix"]))
    print("  colours %d   catalogue photos %d   dropped %s" % (len(runs), sum(len(v) for v in runs.values()), dropped))

    roles, short = from_layout(a.handle, runs)
    if a.inventory:
        inv_roles = from_inventory(a.inventory, runs)
        mism = []
        for colour in sorted(set(roles) | set(inv_roles)):
            x, y = roles.get(colour, {}), inv_roles.get(colour, {})
            for role in sorted(set(x) | set(y)):
                if x.get(role) != y.get(role):
                    mism.append("%s.%s: layout=%s inventory=%s" % (colour, role, x.get(role), y.get(role)))
        print("  inventory cross-check: %s" % ("MATCHES the recorded layouts" if not mism else "%d DIFFERENCE(S)" % len(mism)))
        for m in mism:
            print("    ! " + m)
        roles = inv_roles if mism else roles

    for s in short:
        print("  ! " + s)
    for h in apply_overrides(a.handle, roles):
        print("  override %s" % h)

    extras = EXTRAS.get(a.handle, {"details": None, "fabric": {}})
    doc = collections.OrderedDict()
    doc["_meta"] = {
        "what": "pack-gallery slot roles read by snippets/clx-pack-gallery.liquid",
        "product": "%s %s" % (gid_num(p["id"]), p["handle"]),
        "built_by": "tools/build_role_map.py",
        "shoot_evidence": SHOOTS[a.handle]["evidence"],
        "layouts_used": {c: SHOOTS[a.handle]["colours"].get(c, SHOOTS[a.handle]["default"]) for c in runs},
        "slot_order": ORDER,
        "pack_photos": pack_photo_audit(p, runs),
        "notes": short,
    }
    doc["roles"] = ordered(roles)
    doc["details"] = extras.get("details")
    doc["fabric"] = extras.get("fabric") or {}

    missing = {c: [r for r in ORDER if r not in doc["roles"].get(c, {})] for c in runs}
    print("  roles: %d colours;  slots absent: %s" % (
        len(doc["roles"]), {c: v for c, v in missing.items() if v} or "none"))

    if a.compare:
        diffs = compare(doc["roles"], a.compare)
        print("  compare vs %s: %s" % (a.compare, "IDENTICAL" if not diffs else "%d difference(s)" % len(diffs)))
        for d in diffs:
            print("    ! " + d)

    if a.out:
        path = a.out if os.path.isabs(a.out) else os.path.join(ROOT, a.out)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, indent=1, ensure_ascii=False)
            f.write("\n")
        print("  wrote " + path)
    else:
        print(json.dumps(doc["roles"], indent=1, ensure_ascii=False))

    if a.metafield:
        payload = collections.OrderedDict((k, doc[k]) for k in ("_meta", "roles", "details", "fabric"))
        body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        print("  metafield %s.%s  type=json  %d bytes" % (NAMESPACE, KEY, len(body)))
        if p["status"] == "ACTIVE":
            raise SystemExit("REFUSED: %s is ACTIVE. This tool only writes the UNLISTED pack copies;\n"
                             "a live PDP's metafields are the owner's call." % p["handle"])
        if not a.write:
            print("  DRY RUN - pass --write")
            return
        r = gql(SET, {"m": [{"ownerId": p["id"], "namespace": NAMESPACE, "key": KEY,
                             "type": "json", "value": body}]})["metafieldsSet"]
        if r["userErrors"]:
            raise SystemExit("metafieldsSet FAILED: " + json.dumps(r["userErrors"]))
        back = gql(P_Q, {"q": "handle:%s" % a.handle})["products"]["nodes"][0]
        got = [m for m in back["metafields"]["nodes"] if m["key"] == KEY]
        ok = bool(got) and json.loads(got[0]["value"]) == json.loads(body)
        print("  wrote metafield; read-back matches = %s" % ok)
        if not ok:
            raise SystemExit("READ-BACK MISMATCH")


if __name__ == "__main__":
    main()
