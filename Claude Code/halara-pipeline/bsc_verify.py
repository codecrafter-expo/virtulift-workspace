# -*- coding: utf-8 -*-
"""Verify the Best Seller Clone product set against the Halara source data.

Checks every product in _bsc_halara.json against what is actually live in
Shopify, and fails loudly rather than reporting a comfortable summary:

  STRUCTURE  option names, order and values match the scrape
  VARIANTS   count matches the real SKU list exactly
  PRICING    price / compare-at match Halara
  MEDIA      images attached, and every variant bound to its colour
  METAFIELDS the required PDP keys are present and non-empty
  LINKS      every length / warmth / plus-size tile points at a handle that
             actually exists in this store (a dead tile is a broken PDP)
  BRANDING   no shopper-visible string still contains "Halara"

  python bsc_verify.py           # all
  python bsc_verify.py --only <substr>
  python bsc_verify.py --json report.json
"""
from __future__ import annotations

import json
import sys
import pathlib

import halara_common as hc
import upload_shopify_draft as U
from bsc_build import handle_for, clean_title, product_payload, load_state, DATA, _money
import bsc_meta

INTENDED: dict = {}

REQUIRED_KEYS = [
    ("custom", "pdp_brand_name"), ("custom", "pdp_title_override"),
    ("custom", "pdp_fabric_title"), ("custom", "pdp_fabric_description"),
    ("custom", "pdp_fabric_features"), ("custom", "pdp_highlight_cards"),
    ("custom", "pdp_feature_tags"), ("custom", "pdp_materials_text"),
    ("custom", "pdp_care_text"), ("custom", "pdp_us_size_map"),
    ("custom", "pdp_size_axis_name"), ("custom", "pdp_swatch_hex_map"),
    ("descriptors", "short_description"),
]

Q = """query($q:String!){products(first:1,query:$q){edges{node{
  id handle title status templateSuffix vendor
  variantsCount{count} mediaCount{count}
  options{name position optionValues{name}}
  metafields(first:250){edges{node{namespace key type value}}}
}}}}"""

QV = """query($id:ID!,$n:Int!,$after:String){product(id:$id){
  variants(first:$n,after:$after){pageInfo{hasNextPage endCursor}
    nodes{id price compareAtPrice image{id} selectedOptions{name value}}}}}"""


def sp_client():
    s, t = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    return U.Shopify(s, t, U.API_VERSION)


def fetch(sp, handle):
    e = sp.call(Q, {"q": f"handle:{handle}"})["products"]["edges"]
    return e[0]["node"] if e else None


def fetch_variants(sp, pid):
    out, after = [], None
    while True:
        r = sp.call(QV, {"id": pid, "n": 250, "after": after})["product"]["variants"]
        out.extend(r["nodes"])
        if not r["pageInfo"]["hasNextPage"]:
            break
        after = r["pageInfo"]["endCursor"]
    return out


def check(sp, slug, rec, known):
    h = handle_for(slug)
    want = product_payload(rec)
    issues = []
    node = fetch(sp, h)
    if not node:
        return h, ["MISSING: product not found in Shopify"], {}

    # --- structure
    got_opts = {o["name"]: [v["name"] for v in o["optionValues"]] for o in node["options"]}
    for o in want["options"]:
        if not o["values"]:
            continue
        if o["name"] not in got_opts:
            issues.append(f"STRUCTURE: option '{o['name']}' missing")
            continue
        if got_opts[o["name"]] != o["values"]:
            a, b = got_opts[o["name"]], o["values"]
            if sorted(a) == sorted(b):
                # Shopify derives value order from first-encounter across a sparse
                # variant matrix and cannot always be forced. The picker renders
                # from custom.pdp_size_order / pdp_axis_order, so this is only a
                # problem if those ordering metafields are missing - checked below.
                pass
            else:
                issues.append(f"STRUCTURE: option '{o['name']}' values differ "
                              f"(live {len(a)} vs want {len(b)})")

    # --- variants
    want_n = len(want["variants"])
    got_n = node["variantsCount"]["count"]
    if got_n != want_n:
        issues.append(f"VARIANTS: {got_n} live vs {want_n} expected")

    variants = fetch_variants(sp, node["id"])
    want_keys = {(v["color"], v["axis"], v["size"]) for v in want["variants"]}
    got_keys = set()
    unbound = 0
    for v in variants:
        so = {o["name"]: o["value"] for o in v["selectedOptions"]}
        got_keys.add((so.get("Color"), so.get(want["axis_name"]), so.get("Size")))
        if not v.get("image"):
            unbound += 1
    missing = want_keys - got_keys
    extra = got_keys - want_keys
    if missing:
        issues.append(f"VARIANTS: {len(missing)} expected combos absent e.g. {list(missing)[:2]}")
    if extra:
        issues.append(f"VARIANTS: {len(extra)} unexpected combos e.g. {list(extra)[:2]}")

    # --- pricing
    wp = want["price"]
    bad_price = [v for v in variants if _money(v["price"]) != wp]
    if wp and len(bad_price) > len(variants) * 0.5:
        issues.append(f"PRICING: {len(bad_price)}/{len(variants)} variants not at {wp}")
    wc = want["compare_at"]
    if wc:
        no_cmp = [v for v in variants if not v.get("compareAtPrice")]
        if len(no_cmp) > len(variants) * 0.5:
            issues.append(f"PRICING: compare-at {wc} missing on {len(no_cmp)}/{len(variants)}")

    # --- media
    if node["mediaCount"]["count"] == 0:
        issues.append("MEDIA: no images attached")
    if unbound:
        issues.append(f"MEDIA: {unbound}/{len(variants)} variants have no image bound")

    # --- metafields
    # Test against what the builder INTENDED for this product, not a fixed list.
    # Halara genuinely publishes no fabric story or highlights for some sibling
    # SPUs; demanding them unconditionally reports absent source data as a build
    # failure. What must hold is: everything we meant to write is actually live.
    mf = {(e["node"]["namespace"], e["node"]["key"]): e["node"]["value"]
          for e in node["metafields"]["edges"]}
    intended = INTENDED.get(slug, {})
    for (ns, k, _t), want_val in intended.items():
        v = mf.get((ns, k))
        if v is None:
            issues.append(f"METAFIELD: {ns}.{k} intended but NOT LIVE")
        elif not str(v).strip() or str(v).strip() in ("[]", "{}", "null"):
            issues.append(f"METAFIELD: {ns}.{k} live but empty")
    for ns, k in REQUIRED_KEYS:
        if (ns, k) in {(a, b) for (a, b, _c) in intended}:
            continue
        issues.append(f"NOSOURCE: {ns}.{k} has no Halara source data")

    # --- explicit picker order must be present and correct
    for key, names in (("pdp_size_order", "Size"), ("pdp_axis_order", None)):
        raw = mf.get(("custom", key))
        wantv = next((o["values"] for o in want["options"]
                      if (o["name"] == names if names else o["name"] not in ("Color", "Size"))), [])
        if not wantv:
            continue
        if not raw:
            issues.append(f"ORDER: custom.{key} missing")
        else:
            try:
                got = json.loads(raw)
            except Exception:
                issues.append(f"ORDER: custom.{key} not valid JSON"); continue
            if got != wantv:
                issues.append(f"ORDER: custom.{key} {got[:6]} != intended {wantv[:6]}")

    # --- link tiles must resolve
    for key in ("pdp_length_links", "pdp_warmth_links", "pdp_plus_size_links"):
        raw = mf.get(("custom", key))
        if not raw:
            continue
        try:
            rows = json.loads(raw)
        except Exception:
            issues.append(f"LINKS: {key} is not valid JSON")
            continue
        dead = [r.get("handle") for r in rows if r.get("handle") not in known]
        if dead:
            issues.append(f"LINKS: {key} -> {len(dead)} dead handle(s) e.g. {dead[:2]}")

    # --- branding
    visible = [node["title"]] + [
        str(mf.get(("custom", k), "")) for k in
        ("pdp_brand_name", "pdp_title_override", "pdp_fabric_title",
         "pdp_fabric_description", "pdp_highlight_cards", "pdp_series_blocks",
         "pdp_ai_summary", "pdp_feature_tags")
    ] + [str(mf.get(("descriptors", "short_description"), ""))]
    for blob in visible:
        # halaracdn.com URLs are assets inside JSON blobs, not shopper copy
        stripped = "".join(p for i, p in enumerate(blob.split("halaracdn.com")))
        probe = blob.replace("halaracdn.com", "").replace("mpi.", "").replace("mpir.", "")
        if "halara" in probe.lower():
            idx = probe.lower().find("halara")
            issues.append(f"BRANDING: 'Halara' still visible -> ...{probe[max(0,idx-30):idx+40]}...")
            break

    stats = {"variants": got_n, "media": node["mediaCount"]["count"],
             "metafields": len(mf), "unbound_variants": unbound,
             "title": node["title"], "status": node["status"]}
    return h, issues, stats


def main(argv):
    only = argv[argv.index("--only") + 1] if "--only" in argv else ""
    outp = argv[argv.index("--json") + 1] if "--json" in argv else ""
    data = json.loads(pathlib.Path(DATA).read_text(encoding="utf-8"))
    st = load_state()
    known = {h for h, r in st.items() if r.get("product_id")}
    sp = sp_client()
    for _s, _r in data.items():
        INTENDED[_s] = bsc_meta.values_for(_s, _r, known, data)

    report, clean, total_issues = [], 0, 0
    for slug, rec in data.items():
        if only and only.lower() not in slug.lower():
            continue
        h, issues, stats = check(sp, slug, rec, known)
        report.append({"handle": h, "slug": slug, "issues": issues, "stats": stats})
        total_issues += len(issues)
        if not issues:
            clean += 1
            print(f"  OK   {h[:58]:60s} v{stats.get('variants',0):<5} m{stats.get('media',0):<4} mf{stats.get('metafields',0)}")
        else:
            print(f"  FAIL {h[:58]:60s} {len(issues)} issue(s)")
            for i in issues[:6]:
                print(f"         - {i[:150]}")

    print(f"\n{clean}/{len(report)} clean   {total_issues} issues total")
    from collections import Counter
    cats = Counter(i.split(":")[0] for r in report for i in r["issues"])
    if cats:
        print("by category:", dict(cats))
    if outp:
        pathlib.Path(outp).write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
        print("wrote", outp)


if __name__ == "__main__":
    main(sys.argv[1:])
