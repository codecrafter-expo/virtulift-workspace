"""The flare / bootcut size-chart clone: show the defect, print a before/after diff, and - only
behind --write - repair custom.pdp_size_chart_data on those two products.

THE DEFECT (measured 2026-10-08, audit/data/research/celeste_sizechart_today.json)

  flare  7847409844275  ACTIVE   celeste-high-waisted-back-pocket-flare-yoga-leggings
  boot   7844806590515  ACTIVE   celeste-socinched-...-ultrasculpt-slight-flare-leggings-10-642

  Both carry a BYTE-IDENTICAL custom.pdp_size_chart_data (3907 bytes, md5
  dabb4ea3ae70aab86451b01f08f9f8ec), down to the model card. Three things are wrong because of it:

  1. Bootcut publishes somebody else's garment measurements. Its Halara counterpart (product
     303582) is a 31 in inseam with outseams 40 / 40.5 / 41 / 41.5 / 42 in. The cloned payload says
     7/8 = 25 in and Full = 28 in - which are the PLUS product's numbers, not either silhouette's.
  2. Both expose a 7/8 Length tab that NEITHER product sells: flare and bootcut have no Length
     product option at all (Size XS-XL only), so the chart renders a switch the shopper cannot buy.
  3. The EU ladder is one full step too high for S / M / L / XL (XS is right). Halara ships
     32-34 / 34-36 / 38-40 / 42-44 / 46 against the same waist and hip values Celeste already has.

  A fourth, separate problem: custom.pdp_size_chart_body_measurements exists on both, holds a
  contradictory two-row table (XS and S, inseam 27) and is never read, because
  assets/pdp-size-chart-v2.js prefers json_metafield. --delete-legacy removes it.

WHAT IS SOURCED AND WHAT IS NOT

  Bootcut's garment numbers, its model card and the full 7-ladder country set come from Halara
  product 303582 - the garment Celeste's bootcut is a copy of - captured into
  audit/data/sizechart/halara_matrix_raw.json. They are measured, not inferred.

  FLARE HAS NO LOCATED SOURCE. Searching halara.com found no "High Waisted Back Pocket Flare Yoga
  Leggings" counterpart, so this script does NOT touch flare's inseam or outseam. It only removes
  the 7/8 tab flare does not sell and corrects the EU ladder, and it prints flare's garment numbers
  as UNVERIFIED so the owner knows they still need a source.

  BOTH PRODUCTS ARE LIVE, CUSTOMER-FACING PAGES. Default is a dry run. Even with --write this
  refuses unless --i-know-these-are-live is also given, and it snapshots the current value first.

    python tools/fix_cloned_size_chart.py                       # diff only, writes nothing
    python tools/fix_cloned_size_chart.py --only boot
    python tools/fix_cloned_size_chart.py --json                # the proposed payloads
    python tools/fix_cloned_size_chart.py --write --i-know-these-are-live
    python tools/fix_cloned_size_chart.py --write --i-know-these-are-live --delete-legacy
"""
import copy, datetime, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SNAP = os.path.join(ROOT, "backup")
sys.path.insert(0, HERE)

TARGETS = {
    "flare": {"id": 7847409844275, "handle": "celeste-high-waisted-back-pocket-flare-yoga-leggings",
              "keep_length": "full", "keep_label": "Floor Length",
              "garment_source": None},
    "boot": {"id": 7844806590515,
             "handle": "celeste-socinched-high-waisted-tummy-control-side-pocket-shaping-yoga-ultrasculpt-slight-flare-leggings-10-642",
             "keep_length": "default", "keep_label": "Long Length",
             "garment_source": 303582},
}

# ---------------------------------------------------------------------------------------- sourced
# Halara product 303582, length group "Regular" (its default), mall-goods-rest/api/v1/sizeChart.
# audit/data/sizechart/halara_matrix_raw.json holds the raw capture.
BOOT_GARMENT = {
    "XS": {"inseam": {"in": "31", "cm": "79"}, "outseam": {"in": "40", "cm": "102"}},
    "S": {"inseam": {"in": "31", "cm": "79"}, "outseam": {"in": "40.5", "cm": "103"}},
    "M": {"inseam": {"in": "31", "cm": "79"}, "outseam": {"in": "41", "cm": "104"}},
    "L": {"inseam": {"in": "31", "cm": "79"}, "outseam": {"in": "41.5", "cm": "105"}},
    "XL": {"inseam": {"in": "31", "cm": "79"}, "outseam": {"in": "42", "cm": "106"}},
}
# Same capture: all seven ladders against the identical waist/hip rows Celeste already carries.
LADDERS = {
    "XS": {"US": "0 - 2", "UK": "4 - 6", "EU": "32-34", "AU": "4 - 6", "JP": "JP-S", "KR": "KR-S", "FR": "32-34"},
    "S": {"US": "4 - 6", "UK": "8 - 10", "EU": "34-36", "AU": "8 - 10", "JP": "JP-M", "KR": "KR-M", "FR": "34-36"},
    "M": {"US": "8 - 10", "UK": "12 - 14", "EU": "38-40", "AU": "12 - 14", "JP": "JP-L", "KR": "KR-L", "FR": "38-40"},
    "L": {"US": "12 - 14", "UK": "16 - 18", "EU": "42-44", "AU": "16 - 18", "JP": "JP-XL", "KR": "KR-XL", "FR": "42-44"},
    "XL": {"US": "16", "UK": "20", "EU": "46", "AU": "20", "JP": "JP-2XL", "KR": "KR-2XL", "FR": "46"},
}
COUNTRY_DEFS = [{"code": c, "label": c + " SIZE"} for c in ("US", "UK", "EU", "AU", "JP", "KR", "FR")]
BOOT_MODEL = {"height_in": "5'8\"", "height_cm": "171.5", "wearing": "S",
              "bust": {"in": "32.5", "cm": "82.5"}, "waist": {"in": "26", "cm": "66"},
              "hip": {"in": "37.5", "cm": "95.5"}}


def _gql():
    sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                    "celeste-pdp-rebuild", "tools"))
    from shopify_api import gql
    return gql


def read_product(gql, pid):
    q = """query($id:ID!){ product(id:$id){ id title handle status options{ name values }
            metafields(namespace:"custom", first:60){ nodes{ key type value } } } }"""
    p = gql(q, {"id": "gid://shopify/Product/%s" % pid})["product"]
    p["_mf"] = dict((n["key"], n) for n in p["metafields"]["nodes"])
    return p


def has_length_option(p):
    for o in p["options"]:
        if str(o["name"]).strip().lower() == "length":
            return o["values"]
    return None


# ---------------------------------------------------------------------------------------- the fix
def propose(name, raw, product):
    """The repaired payload. Only changes what is either measured or provably wrong."""
    meta = TARGETS[name]
    new = copy.deepcopy(raw)
    notes = []

    keep = meta["keep_length"]
    old_codes = [l.get("code") for l in (raw.get("lengths") or [])]
    src_code = raw.get("default_length") or (old_codes[0] if old_codes else None)
    if keep not in old_codes and src_code:
        # the surviving bucket keeps the numbers the chart already opens on
        pass

    # 1. collapse to ONE length bucket. These products have no Length option, so a tab group here
    #    offers a choice that does not exist on the PDP.
    if has_length_option(product):
        notes.append("ABORT CONDITION: this product now HAS a Length option - re-measure before collapsing.")
    carry = keep if keep in old_codes else src_code
    new["lengths"] = [{"code": meta["keep_length"], "label": meta["keep_label"]}]
    new["default_length"] = meta["keep_length"]
    notes.append("lengths %s -> ['%s'] (no Length product option; the 7/8 tab was unsellable). "
                 "Numbers carried from the '%s' bucket." % (old_codes, meta["keep_length"], carry))

    for section, keys in (("body_measurements", ("waist", "hip")), ("product_measurements", ("inseam", "outseam"))):
        for row in new.get(section) or []:
            m = row.get("measurements") or {}
            bucket = m.get(carry) or m.get(src_code) or (list(m.values())[0] if m else {})
            row["measurements"] = {meta["keep_length"]: copy.deepcopy(bucket)}

    # 2. garment numbers: bootcut only, and only because they were measured on its own Halara product
    if meta["garment_source"]:
        for row in new.get("product_measurements") or []:
            s = row.get("size")
            if s in BOOT_GARMENT:
                row["measurements"][meta["keep_length"]] = copy.deepcopy(BOOT_GARMENT[s])
        notes.append("product_measurements replaced with Halara product %d (group 'Regular'): "
                     "inseam 31 in, outseam 40 / 40.5 / 41 / 41.5 / 42 in. The old values were the "
                     "PLUS product's (25 / 28 in)." % meta["garment_source"])
        new["model_fit"] = {
            "image": "",
            "title": "Model is %s, wearing: %s" % (BOOT_MODEL["height_in"], BOOT_MODEL["wearing"]),
            "details": {"bust": BOOT_MODEL["bust"], "waist": BOOT_MODEL["waist"],
                        "hip": BOOT_MODEL["hip"], "size_worn": BOOT_MODEL["wearing"]},
            "models": copy.deepcopy((raw.get("model_fit") or {}).get("models") or []),
        }
        notes.append("model_fit replaced with Halara %d's own model (bust 32.5 / waist 26 / hip 37.5 in). "
                     "The cloned card carried flare's (34 / 24.5 / 36)." % meta["garment_source"])
        new["countries"] = copy.deepcopy(COUNTRY_DEFS)
        for row in new.get("body_measurements") or []:
            s = row.get("size")
            if s in LADDERS:
                row["country_sizes"] = copy.deepcopy(LADDERS[s])
        notes.append("country ladders extended to all 7 Halara publishes and the EU column corrected.")
    else:
        # flare: correct ONLY the provably wrong EU column, within the ladders it already declares
        declared = [c.get("code") for c in (raw.get("countries") or [])]
        changed = []
        for row in new.get("body_measurements") or []:
            s, cs = row.get("size"), row.get("country_sizes") or {}
            if s in LADDERS and "EU" in cs:
                want = LADDERS[s]["EU"]
                if str(cs["EU"]).replace(" ", "") != want.replace(" ", ""):
                    changed.append("%s %s -> %s" % (s, cs["EU"], want))
                    cs["EU"] = want
        notes.append("EU ladder corrected within the %s ladders already declared: %s"
                     % (declared, changed or "nothing to change"))
        notes.append("UNVERIFIED AND LEFT ALONE: flare's inseam / outseam. No Halara counterpart for "
                     "'High Waisted Back Pocket Flare Yoga Leggings' was located, and the values it "
                     "carries today are the PLUS product's. They still need a source - do not ship "
                     "them as flare's measurements on the strength of this script.")
    return new, notes


# ---------------------------------------------------------------------------------------- diffing
def flat(raw):
    """Flatten to comparable leaf paths so the diff reads like a table, not like JSON."""
    out = {}

    def walk(o, path):
        if isinstance(o, dict):
            for k in o:
                walk(o[k], path + [str(k)])
        elif isinstance(o, list):
            for i, v in enumerate(o):
                key = None
                if isinstance(v, dict):
                    key = v.get("size") or v.get("code") or v.get("name")
                walk(v, path + [str(key if key else i)])
        else:
            out[".".join(path)] = o
    walk(raw, [])
    return out


def diff(before, after):
    a, b = flat(before), flat(after)
    rows = []
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            rows.append((k, a.get(k, "(absent)"), b.get(k, "(absent)")))
    return rows


def main():
    args = sys.argv[1:]
    write = "--write" in args
    confirmed = "--i-know-these-are-live" in args
    as_json = "--json" in args
    drop_legacy = "--delete-legacy" in args
    only = args[args.index("--only") + 1] if "--only" in args else None
    names = [only] if only else list(TARGETS)

    gql = _gql()
    out_json, any_abort = {}, False
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

    for name in names:
        meta = TARGETS[name]
        p = read_product(gql, meta["id"])
        mf = p["_mf"].get("pdp_size_chart_data")
        print("=" * 90)
        print("%s  %s  status=%s  id=%s" % (name, p["handle"], p["status"], meta["id"]))
        if not mf:
            print("  no custom.pdp_size_chart_data - nothing to fix")
            continue
        raw = json.loads(mf["value"])
        md5 = hashlib.md5(mf["value"].encode("utf-8")).hexdigest()
        print("  current payload: %d bytes, md5 %s" % (len(mf["value"]), md5))
        lo = has_length_option(p)
        print("  Length product option: %s" % (lo if lo else "NONE - a length tab group is unsellable here"))
        new, notes = propose(name, raw, p)
        out_json[name] = new
        for n in notes:
            print("  - " + n)
        rows = diff(raw, new)
        print("\n  BEFORE -> AFTER  (%d leaf changes)" % len(rows))
        print("  %-62s %-22s %s" % ("path", "before", "after"))
        for k, bv, av in rows:
            print("  %-62s %-22s %s" % (k[:62], str(bv)[:22], str(av)))
        if drop_legacy and p["_mf"].get("pdp_size_chart_body_measurements"):
            print("\n  --delete-legacy: custom.pdp_size_chart_body_measurements would be DELETED "
                  "(never read, contradicts the JSON payload)")
        if any("ABORT CONDITION" in n for n in notes):
            any_abort = True
            print("\n  REFUSING this product: an abort condition fired above.")
            continue
        if not write:
            print("\n  DRY RUN - nothing written. Add --write --i-know-these-are-live to apply.")
            continue
        if not confirmed:
            raise SystemExit("REFUSED: %s is a LIVE customer-facing PDP. Pass --i-know-these-are-live "
                             "as well, and only after the owner has approved the diff above." % name)
        os.makedirs(SNAP, exist_ok=True)
        snap = os.path.join(SNAP, "sizechart-%s-%s-BEFORE-%s.json" % (name, meta["id"], stamp))
        with open(snap, "w", encoding="utf-8") as f:
            f.write(mf["value"])
        print("  snapshot -> %s" % snap)
        m = """mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){
                 metafields{ key updatedAt } userErrors{ field message } } }"""
        r = gql(m, {"mf": [{"ownerId": "gid://shopify/Product/%s" % meta["id"], "namespace": "custom",
                            "key": "pdp_size_chart_data", "type": "json",
                            "value": json.dumps(new, ensure_ascii=False)}]})["metafieldsSet"]
        if r["userErrors"]:
            raise SystemExit("WRITE FAILED: " + json.dumps(r["userErrors"]))
        back = read_product(gql, meta["id"])["_mf"]["pdp_size_chart_data"]["value"]
        ok = json.loads(back) == new
        print("  written; read-back matches = %s" % ok)
        if not ok:
            raise SystemExit("READ-BACK MISMATCH on %s" % name)
        if drop_legacy and p["_mf"].get("pdp_size_chart_body_measurements"):
            dm = """mutation($mf:[MetafieldIdentifierInput!]!){ metafieldsDelete(metafields:$mf){
                      deletedMetafields{ key } userErrors{ message } } }"""
            dr = gql(dm, {"mf": [{"ownerId": "gid://shopify/Product/%s" % meta["id"],
                                  "namespace": "custom", "key": "pdp_size_chart_body_measurements"}]})["metafieldsDelete"]
            print("  legacy metafield deleted: %s  errors: %s" % (dr["deletedMetafields"], dr["userErrors"]))

    if as_json:
        print(json.dumps(out_json, indent=1, ensure_ascii=False))
    if any_abort:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
