#!/usr/bin/env python3
"""create_socinched_product.py -- build the new SoCinched UltraSculpt leggings
product from LOCAL variant image folders + hero PDP metafields + real scraped
Halara reviews (spu 262120).

  Title   : L'Amour UltraSculpt(TM) High Waisted Scrunch Butt Lifting Tummy
            Control Pocket Shaping Training Leggings
  Status  : DRAFT (user flips live)
  Variants: 18 colors (folders with >=7 images) x XS,S,M,L,XL @ 39.95 / 49.99
  Media   : 7 images per color, alt = color label; first image of each color
            assigned as the variant image for that color's 5 variants.
            Carbon uses images 01,02,03,04,07,08,09 (user-specified).
  Metafields: cloned from the hero product dump (size chart trimmed to XS-XL),
            plus this product's own measured swatch map + 50 real reviews.

  python create_socinched_product.py --dry-run   # plan only
  python create_socinched_product.py             # build
Resumable: state saved to runs/main/cache/socinched_build_state.json.
"""
import csv
import json
import mimetypes
import re
import sys
import time
from pathlib import Path

import requests

import halara_common as hc
import upload_shopify_draft as U
import build_reviews as BR
import build_assign_reviews_metafields as BA

LOG = hc.setup_logger("create_socinched")

TITLE = ("L'Amour UltraSculpt\u2122 High Waisted Scrunch Butt Lifting "
         "Tummy Control Pocket Shaping Training Leggings")
SLUG = ("socinched-high-waisted-butt-lifting-tummy-control-side-pocket-"
        "shaping-training-ultrasculpt-leggings")
SRC = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\images"
           r"\socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings"
           r"\00_source_by_variant")
STATE = hc.OUTPUT.parent / "cache" / "socinched_build_state.json"
HERO_DUMP = hc.OUTPUT.parent / "cache" / "hero_metafields_dump.json"
SWATCH_MAP = hc.OUTPUT / "pdp" / "pdp_swatch_hex_map.json"

SIZES = ["XS", "S", "M", "L", "XL"]
PRICE, COMPARE_AT = "39.95", "49.99"
TEMPLATE = "buy-2-get-1-free"
CARBON_PICKS = [1, 2, 3, 4, 7, 8, 9]
MIN_IMAGES = 7

# hero metafields copied verbatim (value + type) onto the new product
COPY_KEYS = [
    "custom.care_instruction", "custom.claim_chips", "custom.collection_promo_text",
    "custom.designed_for_list", "custom.fit_features", "custom.offer_collection",
    "custom.offer_primary_label", "custom.offer_quantity_primary",
    "custom.offer_quantity_secondary", "custom.offer_secondary_label",
    "custom.offer_type", "custom.pdp_brand_name", "custom.pdp_community_points",
    "custom.pdp_enable_size_chart", "custom.pdp_fabric_feature",
    "custom.pdp_key_attributes", "custom.pdp_promo_collection",
    "custom.pdp_promo_text", "custom.pdp_size_chart_body_measure_image",
    "custom.pdp_size_chart_body_measurements", "custom.pdp_size_chart_model_image",
    "custom.pdp_size_chart_product_measure_image", "custom.pdp_size_chart_title",
    "custom.product_highlights", "custom.promo_text", "custom.promo_text_short",
    "custom.similar_styles_collection", "custom.similar_styles_products",
    "custom.system_name", "custom.tech_spec",
]


def folder_key(label):
    return re.sub(r"[^a-z0-9]+", "-", label.lower().replace("'", "")).strip("-")


def num_stem(p):
    m = re.match(r"^(\d+)", p.stem)
    return int(m.group(1)) if m else 999


def plan_media():
    """[(label, [Path x7]), ...] in scraped color order, only folders >=7 imgs."""
    prods = hc.read_json(hc.HALARA_PRODUCTS, {}) or {}
    rec = prods[SLUG]
    labels = [c.get("label") for c in (rec.get("colors") or []) if c.get("label")]
    folders = {f.name: f for f in SRC.iterdir() if f.is_dir()}
    out, skipped = [], []
    for label in labels:
        fk = folder_key(label)
        d = folders.get(fk)
        if not d:
            skipped.append((label, "no folder"))
            continue
        imgs = sorted([p for p in d.iterdir()
                       if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")],
                      key=num_stem)
        if len(imgs) < MIN_IMAGES:
            skipped.append((label, "only %d images" % len(imgs)))
            continue
        if fk == "carbon":
            by_num = {num_stem(p): p for p in imgs}
            missing = [n for n in CARBON_PICKS if n not in by_num]
            if missing:
                raise SystemExit("Carbon picks missing: %s" % missing)
            sel = [by_num[n] for n in CARBON_PICKS]
        else:
            sel = imgs[:7]
        out.append((label, sel))
    return out, skipped, rec


def build_reviews_payload(handle):
    """First 50 real reviews from the scraped file -> compact celeste schema."""
    data = json.load(open(hc.REVIEWS / (SLUG + ".json"), encoding="utf-8"))
    header = BR.template_header()
    entries = []
    for i, rv in enumerate(data["reviews"][:50]):
        row_list = BR.row_for(rv, i + 1, handle, header)
        row = dict(zip(header, [str(x) for x in row_list]))
        entries.append(BA.compact(row, "%s-%d" % (handle, i + 1)))
    agg = data.get("aggregate") or {}
    return entries, agg


def load_state():
    return hc.read_json(STATE, {}) or {}


def save_state(st):
    hc.write_json(STATE, st)


def main(argv):
    dry = "--dry-run" in argv
    media_plan, skipped, rec = plan_media()
    n_imgs = sum(len(v) for _, v in media_plan)
    print("colors qualifying : %d  (images: %d)" % (len(media_plan), n_imgs))
    for label, sel in media_plan:
        print("  %-22s %s" % (label, ", ".join(p.name for p in sel)))
    print("skipped:", skipped)
    print("variants: %d colors x %d sizes = %d" % (len(media_plan), len(SIZES),
                                                   len(media_plan) * len(SIZES)))
    if dry:
        print("\n(DRY RUN -- nothing created)")
        return 0

    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)
    st = load_state()

    # ---- 1. product ----
    if not st.get("product_gid"):
        q = sp.call('query($q:String){products(first:1,query:$q){edges{node{id title}}}}',
                    {"q": 'title:"%s"' % TITLE.replace('"', '\\"')})
        ex = q["products"]["edges"]
        if ex:
            raise SystemExit("ABORT: product with this title already exists: %s" % ex[0]["node"]["id"])
        M = ('mutation($input:ProductInput!){productCreate(input:$input){'
             'product{id handle} userErrors{field message}}}')
        out = sp.call(M, {"input": {
            "title": TITLE, "status": "DRAFT", "vendor": "Celeste L'Amour",
            "productType": "Leggings", "templateSuffix": TEMPLATE,
            "productOptions": [
                {"name": "Color", "values": [{"name": l} for l, _ in media_plan]},
                {"name": "Size", "values": [{"name": s} for s in SIZES]},
            ]}})
        ue = out["productCreate"]["userErrors"]
        if ue:
            raise SystemExit("productCreate: %s" % ue)
        st["product_gid"] = out["productCreate"]["product"]["id"]
        st["handle"] = out["productCreate"]["product"]["handle"]
        save_state(st)
    gid, handle = st["product_gid"], st["handle"]
    LOG.info("product %s (%s)", gid, handle)

    # ---- 2. variants ----
    if not st.get("variants_done"):
        variants = [{"optionValues": [{"optionName": "Color", "name": label},
                                      {"optionName": "Size", "name": s}],
                     "price": PRICE, "compareAtPrice": COMPARE_AT,
                     "inventoryPolicy": "CONTINUE"}
                    for label, _ in media_plan for s in SIZES]
        M = ('mutation($pid:ID!,$v:[ProductVariantsBulkInput!]!){'
             'productVariantsBulkCreate(productId:$pid,variants:$v,'
             'strategy:REMOVE_STANDALONE_VARIANT){userErrors{field message} '
             'productVariants{id}}}')
        out = sp.call(M, {"pid": gid, "v": variants})["productVariantsBulkCreate"]
        if out["userErrors"]:
            raise SystemExit("variants: %s" % out["userErrors"][:3])
        LOG.info("created %d variants", len(out["productVariants"]))
        st["variants_done"] = True
        save_state(st)

    # ---- 3. staged uploads + media ----
    if not st.get("media_done"):
        uploads = st.setdefault("uploads", {})   # local path -> resourceUrl
        flat = [(label, p) for label, sel in media_plan for p in sel]
        todo = [(l, p) for l, p in flat if str(p) not in uploads]
        LOG.info("uploading %d/%d files", len(todo), len(flat))
        MS = ('mutation($input:[StagedUploadInput!]!){stagedUploadsCreate(input:$input){'
              'stagedTargets{url resourceUrl parameters{name value}} userErrors{field message}}}')
        for i in range(0, len(todo), 10):
            chunk = todo[i:i + 10]
            inp = [{"filename": p.name, "mimeType": mimetypes.guess_type(p.name)[0] or "image/jpeg",
                    "httpMethod": "POST", "resource": "IMAGE"} for _, p in chunk]
            tg = sp.call(MS, {"input": inp})["stagedUploadsCreate"]
            if tg["userErrors"]:
                raise SystemExit("staged: %s" % tg["userErrors"][:2])
            for (label, p), t in zip(chunk, tg["stagedTargets"]):
                files = {"file": (p.name, open(p, "rb"),
                                  mimetypes.guess_type(p.name)[0] or "image/jpeg")}
                form = {x["name"]: x["value"] for x in t["parameters"]}
                r = requests.post(t["url"], data=form, files=files, timeout=120)
                if r.status_code not in (200, 201, 204):
                    raise SystemExit("upload %s failed HTTP %d" % (p.name, r.status_code))
                uploads[str(p)] = t["resourceUrl"]
            save_state(st)
            LOG.info("uploaded %d/%d", min(i + 10, len(todo)), len(todo))

        # create media in color order, alt = color label
        MC = ('mutation($pid:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$pid,media:$m){'
              'media{... on MediaImage{id alt}} mediaUserErrors{field message}}}')
        media_ids = st.setdefault("media_ids", [])   # [[label, media_gid], ...]
        if not media_ids:
            for i in range(0, len(flat), 15):
                chunk = flat[i:i + 15]
                m = [{"originalSource": uploads[str(p)], "alt": label,
                      "mediaContentType": "IMAGE"} for label, p in chunk]
                out = sp.call(MC, {"pid": gid, "m": m})["productCreateMedia"]
                if out["mediaUserErrors"]:
                    raise SystemExit("media: %s" % out["mediaUserErrors"][:2])
                for (label, p), mm in zip(chunk, out["media"]):
                    media_ids.append([label, mm["id"]])
                save_state(st)
                LOG.info("media created %d/%d", min(i + 15, len(flat)), len(flat))
        st["media_done"] = True
        save_state(st)

    # ---- 4. variant image assignment (first media of each color) ----
    if not st.get("varimg_done"):
        first_media = {}
        for label, mid in st["media_ids"]:
            first_media.setdefault(label, mid)
        # wait for media READY
        for _ in range(30):
            q = sp.call('query($id:ID!){product(id:$id){media(first:250){edges{node{'
                        '... on MediaImage{id status}}}}}}', {"id": gid})
            sts = [e["node"].get("status") for e in q["product"]["media"]["edges"] if e["node"]]
            if all(s == "READY" for s in sts if s):
                break
            LOG.info("media processing... (%d not ready)", sum(1 for s in sts if s != "READY"))
            time.sleep(4)
        # variant ids per color
        vs, cur = [], None
        while True:
            d = sp.call('query($id:ID!,$c:String){product(id:$id){variants(first:100,after:$c){'
                        'pageInfo{hasNextPage endCursor} edges{node{id selectedOptions{name value}}}}}}',
                        {"id": gid, "c": cur})["product"]["variants"]
            vs += [e["node"] for e in d["edges"]]
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        MA = ('mutation($pid:ID!,$vm:[ProductVariantAppendMediaInput!]!){'
              'productVariantAppendMedia(productId:$pid,variantMedia:$vm){'
              'userErrors{field message}}}')
        vm = []
        for v in vs:
            color = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Color"), None)
            mid = first_media.get(color)
            if mid:
                vm.append({"variantId": v["id"], "mediaIds": [mid]})
        for i in range(0, len(vm), 50):
            out = sp.call(MA, {"pid": gid, "vm": vm[i:i + 50]})["productVariantAppendMedia"]
            if out["userErrors"]:
                LOG.error("variant media: %s", out["userErrors"][:2])
        LOG.info("assigned variant images for %d variants", len(vm))
        st["varimg_done"] = True
        save_state(st)

    # ---- 5. metafields ----
    if not st.get("metafields_done"):
        hero = json.load(open(HERO_DUMP, encoding="utf-8"))
        mf = []
        for k in COPY_KEYS:
            if k not in hero:
                LOG.warning("hero missing %s", k)
                continue
            ns, key = k.split(".", 1)
            mf.append({"ownerId": gid, "namespace": ns, "key": key,
                       "type": hero[k]["type"], "value": hero[k]["value"]})
        # size chart: trim to the sizes this product sells (XS-XL)
        scd = json.loads(hero["custom.pdp_size_chart_data"]["value"])
        scd["body_measurements"] = [r for r in scd.get("body_measurements", [])
                                    if r.get("size") in SIZES]
        scd["product_measurements"] = [r for r in scd.get("product_measurements", [])
                                       if r.get("size") in SIZES]
        mf.append({"ownerId": gid, "namespace": "custom", "key": "pdp_size_chart_data",
                   "type": "json", "value": json.dumps(scd)})
        # this product's own values
        swatch_all = json.load(open(SWATCH_MAP, encoding="utf-8"))
        swatch = {l: swatch_all[l] for l, _ in media_plan}
        reviews, agg = build_reviews_payload(handle)
        mf += [
            {"ownerId": gid, "namespace": "custom", "key": "pdp_swatch_hex_map",
             "type": "json", "value": json.dumps(swatch)},
            {"ownerId": gid, "namespace": "custom", "key": "pdp_title_override",
             "type": "single_line_text_field", "value": TITLE},
            {"ownerId": gid, "namespace": "custom", "key": "celeste_reviews",
             "type": "json", "value": json.dumps(reviews, ensure_ascii=False)},
            {"ownerId": gid, "namespace": "custom", "key": "pdp_rating",
             "type": "number_decimal", "value": str(agg.get("rating") or "4.6")},
            {"ownerId": gid, "namespace": "custom", "key": "pdp_review_count",
             "type": "number_integer", "value": str(len(reviews))},
            {"ownerId": gid, "namespace": "reviews", "key": "rating", "type": "rating",
             "value": json.dumps({"scale_min": "1.0", "scale_max": "5.0",
                                  "value": str(agg.get("rating") or "4.6")})},
            {"ownerId": gid, "namespace": "reviews", "key": "rating_count",
             "type": "number_integer", "value": str(len(reviews))},
        ]
        for i in range(0, len(mf), 25):
            out = sp.call(U.Q_METASET, {"mf": mf[i:i + 25]})["metafieldsSet"]
            if out["userErrors"]:
                raise SystemExit("metafieldsSet: %s" % out["userErrors"][:3])
        LOG.info("set %d metafields", len(mf))
        st["metafields_done"] = True
        save_state(st)

    print("\n===== BUILD COMPLETE =====")
    print("product : %s" % gid)
    print("handle  : %s" % handle)
    print("status  : DRAFT (activate in admin when ready)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
