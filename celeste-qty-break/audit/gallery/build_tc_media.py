"""Assemble audit/data/gallery/tc_media.json from the cached TC product JSON (.js), the PDP context JSON
read on the live staple 6-Pack page, and the measured behaviour logs (g01-g13). No network."""
import json, os, re, glob, hashlib
from PIL import Image
from thumbs import SCRATCH, key as tkey, norm
import spec_tc

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(HERE)
DATA = os.path.join(AUDIT, "data", "gallery")
RAW = os.path.join(DATA, "raw")
SRC = "audit/behaviour/tc-src/pretty/"


def J(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


CTX = J(os.path.join(RAW, "ctx_the-staple-6-pack.json"))
JS = {fn[:-8]: J(os.path.join(RAW, fn)) for fn in os.listdir(RAW) if fn.endswith(".js.json")}
PACKS = {p["handle"]: p for p in CTX["packs_data_json"]}
SINGLES = {p["handle"]: p for p in CTX["singles_data_json"]}
FAMILY_VIDEO = CTX["video_data"]["family_carousel_video"]

# ---------------- tiers / tiles (live DOM, g01 6-Pack page + g03 tier pages) ----------------
TIER_ORDER = [("10", "10-Pack", "classic-crews-tees-10-pack", "BEST DEAL", "Save $213"),
              ("6", "6-Pack", "the-staple-6-pack", None, "Save $105"),
              ("3", "3-Pack", "standard-tees-3-pack", None, "Save $40"),
              ("Single", "Singles", "black-crew-neck-tee", None, "29 colors")]


def tier_pages():
    pages = {"6": J(os.path.join(DATA, "g01_the-staple-6-pack_m.json"))["page"]}
    for e in J(os.path.join(DATA, "g03_the-staple-6-pack_m.json")):
        if e.get("step") == "s17_page":
            pages["3"] = e["page"]
        if e.get("step") == "s18_page":
            pages["10"] = e["page"]
        if e.get("step") == "s19_page":
            pages["Single"] = e["page"]
    return pages


def count_colours(raw):
    out = []
    for c in [x.strip() for x in (raw or "").split(",") if x.strip()]:
        if out and out[-1][0] == c:
            out[-1][1] += 1
        else:
            hit = [o for o in out if o[0] == c]
            if hit:
                hit[0][1] += 1
            else:
                out.append([c, 1])
    return out


def badge_of(text):
    for b in ("Top Seller", "Seasonal", "Flash Deal"):
        if b in (text or ""):
            return b
    return None


# ---------------- classification ----------------
JUN_POSE = {1: "model_full_body", 2: "model_front_knee_up", 3: "model_crop_chest", 4: "model_crop_torso_hem", 5: "model_back",
            6: "detail_sleeve_or_pose", 7: "detail_collar_fabric_pinch", 8: "model_profile_portrait"}
# visual review (scratchpad review mosaics) for files whose names carry no pose number
OVERRIDES = [
    ("4000_onyx_3", "model_front_knee_up"), ("4000_onyx_2", "model_full_body"), ("4000_neofern_7", "model_front_knee_up"),
    ("4000_neofern_6", "model_full_body"), ("4000_citadel_3", "model_front_knee_up"), ("4000_citadel_4", "model_crop_chest"),
    ("4000_citadel_7", "fabric_macro_photo"), ("4000_hmilitarygreen_2", "model_front_knee_up"), ("4000_hmilitarygreen_6", "model_full_body"),
    ("4903_black_10", "fabric_macro_photo"), ("short_tee_black_2", "model_full_body"), ("short_tee_black_3", "model_back"),
    ("short_tee_black_4", "model_crop_chest"), ("short_tee_black", "model_front_knee_up"), ("ecom1647", "model_front_knee_up"),
    ("ecom1622", "model_full_body"), ("ecom1656", "model_crop_torso_hem"),
    ("f2d72d15c2ba", "model_front_knee_up"), ("3d7cb33a6c2a", "model_full_body"), ("2b33698dfc11", "model_back"),
    ("c07eff456b84", "model_crop_chest"), ("b6b853d30639", "model_crop_torso_hem"), ("0d51478289a6", "model_crop_torso_hem"),
]
ALT_OVERRIDES = [  # alternates (Tall 4501 / Curved 4030 / cloudinary) by alt text, from the visual review
    ("back view", "model_back"), ("rear view", "model_back"), ("viewed from the back", "model_back"),
    ("tall crews variety 3-pack, back", "model_back"),
]
COLOR_SPECIFIC = [("charcoal heather", "Charcoal Heather Gray"), ("charcoal-heather", "Charcoal Heather Gray"), ("woodland", "Charcoal Heather Gray"),
                  ("heather military green", "Heather Military Green"), ("hmilitarygreen", "Heather Military Green"), ("heather-green", "Heather Military Green"),
                  ("heather-navy", "Heather Navy"), ("heather navy", "Heather Navy"), ("medium blue", "Indigo"), ("indigo", "Indigo"),
                  ("onyx", "Onyx"), ("dark slate blue", "Onyx"), ("neofern", "Neo Fern"), ("sage green", "Neo Fern"), ("citadel", "Citadel"),
                  ("light teal", "Citadel"), ("light blue-green", "Citadel"), ("military-green", "Military Green"), ("military green", "Military Green"),
                  ("olive", "Military Green"), ("heather-gray", "Heather Gray"), ("heather gray", "Heather Gray"), ("heather grey", "Heather Gray"),
                  ("navy", "Navy"), ("carbon", "Carbon"), ("purple", None)]
COLOR_GENERIC = [("white", "White"), ("black", "Black"), ("gray", "Carbon"), ("grey", "Carbon")]


def stem(src):
    return norm(src).split("/")[-1].rsplit(".", 1)[0]


def colour_of(m, pack_colours):
    alt = (m.get("alt") or "").lower()
    fn = re.sub(r"[_\-]+", " ", stem(m.get("src") or "").lower())
    if "medium blue" in alt:
        return "Indigo"   # TC files named ..._CARBON_..._l1dnr/lrycl/t37oy show an Indigo shirt (alt + visual)
    # filename first (TC alts are sometimes copied from other packs, e.g. 'Woodland Shades' on a Black shot)
    for w, c in COLOR_SPECIFIC:
        if c and re.sub(r"[_\-]+", " ", w) in fn:
            return c
    for w, c in COLOR_SPECIFIC:
        if w in alt and c and w not in ("woodland",):   # pack names in alts are not colours
            return c
    for w, c in COLOR_GENERIC:
        if re.search(r"(^|\s)%s(\s|$)" % w, fn):
            return c
    for w, c in COLOR_GENERIC:
        if w in alt:
            return c
    return pack_colours[0] if len(pack_colours) == 1 else None


def role_of(m, idx, kind):
    fn = stem(m.get("src") or "").lower()
    alt = (m.get("alt") or "").lower()
    if kind == "custom_bundle":
        return "bundle_bag_render"
    if kind in ("pack", "alt_pack") and idx == 0:
        return "pack_hero"
    if "details" in fn:
        return "callout_infographic"
    if re.fullmatch(r"(fabric_)?4000_[a-z]+", fn):
        return "fabric_card"
    if "xxl" in fn:
        return "model_big_and_tall"
    for k, r in OVERRIDES:
        if k in fn:
            return r
    if re.search(r"(^|_)(4000|4903|400)_[a-z_]+?_0?1(_[a-z0-9\-]+)?$", fn) or ("light gray background" in alt and not re.search(r"\b(man|men|person|model)\b", alt)):
        return "ghost_flat_product"
    mm = re.search(r"ecomm_2025_(jun|feb|mar|aug|may|nov)_(\d+)", fn)
    if mm and mm.group(1) == "jun":
        return JUN_POSE.get(int(mm.group(2)), "model_other")
    if mm and mm.group(1) == "mar":
        return {1: "model_full_body", 2: "model_front_knee_up", 3: "model_crop_chest", 4: "model_crop_torso_hem", 5: "model_back", 7: "model_front_knee_up"}.get(int(mm.group(2)), "model_other")
    if mm and mm.group(1) == "feb":
        return {1: "model_full_body", 2: "model_front_knee_up"}.get(int(mm.group(2)), "model_other")
    for k, r in ALT_OVERRIDES:
        if k in alt:
            return r
    if ("close-up" in alt or "texture" in alt) and "fabric" in alt:
        return "fabric_macro_photo"
    if "close-up" in alt or "chin down" in alt or "neckline" in alt or "torso" in alt:
        return "model_crop_chest"
    if "sneakers" in alt or "full" in alt:
        return "model_full_body"
    return "model_front_knee_up"


# ---------------- perceptual duplicate groups (same photo uploaded under different files) ----------------
def dhash(src):
    fp = os.path.join(SCRATCH, tkey(src))
    if not os.path.exists(fp):
        fp += ".jpg"
    try:
        im = Image.open(fp).convert("L").resize((17, 16))
    except Exception:
        return None
    px = list(im.get_flattened_data()) if hasattr(im, 'get_flattened_data') else list(im.getdata())
    bits = 0
    for y in range(16):
        for x in range(16):
            bits = (bits << 1) | (1 if px[y * 17 + x] > px[y * 17 + x + 1] else 0)
    return bits


def ham(a, b):
    return bin(a ^ b).count("1")


# ---------------- products ----------------
def video_obj(cv, why):
    if not cv:
        return None
    pi = cv.get("preview_image") or {}
    return {"id": cv.get("id"), "why": why, "preview": pi.get("src"), "w": pi.get("width"), "h": pi.get("height"), "aspect": cv.get("aspect_ratio"),
            "duration_s": round((cv.get("duration") or 0) / 1000, 1), "sources": [(s.get("format"), s.get("width"), s.get("height"), (s.get("url") or "").split("/")[-1]) for s in cv.get("sources", [])]}


ALTERNATES = {
    "3": {"Tall": "classic-tall-straight-hem-crew-neck-t-shirt-3-pack", "Curved": "black-short-sleeve-curved-hem-crew-3-pack", "Short": "black-short-classic-crew-neck"},
    "6": {"Tall": "https-www-trueclassictees-com-products-all-black-tall-straight-hem-t-shirt-pack", "Curved": "short-sleeve-curved-hem-crew-6-pack", "Short": "black-short-classic-crew-neck"},
    "10": {"Tall": "all-black-tall-classic-crew-10-pack", "Curved": "wardrobe-curved-hem-classic-crew-neck-10-pack", "Short": "black-short-classic-crew-neck"},
    "Single": {"Tall": "black-straight-hem-tall-tee", "Curved": "black-short-sleeve-curved-hem-crew", "Short": "black-short-classic-crew-neck"},
}
# server-rendered video seen live on these alternates (None = loaded live, no video; '?' = not loaded)
ALT_VIDEO_LIVE = {"classic-tall-straight-hem-crew-neck-t-shirt-3-pack": None, "https-www-trueclassictees-com-products-all-black-tall-straight-hem-t-shirt-pack": None,
                  "black-short-sleeve-curved-hem-crew-3-pack": "e07910ef698943d79629921db45f8a0e (own, 1080p)", "short-sleeve-curved-hem-crew-6-pack": "e07910ef698943d79629921db45f8a0e (own, 1080p)",
                  "black-short-classic-crew-neck": None, "all-black-tall-classic-crew-10-pack": "?", "wardrobe-curved-hem-classic-crew-neck-10-pack": "?"}


def media_list(handle, kind, pack_colours):
    src = PACKS.get(handle) or SINGLES.get(handle)
    media = (src or {}).get("media") or JS[handle]["media"]
    out = []
    for i, m in enumerate(media):
        s = m.get("src") or (m.get("preview_image") or {}).get("src")
        w, h = m.get("width") or (m.get("preview_image") or {}).get("width"), m.get("height") or (m.get("preview_image") or {}).get("height")
        out.append({"pos": i + 1, "type": m.get("media_type"), "id": m.get("id"), "file": stem(s), "src": norm(s), "w": w, "h": h,
                    "aspect": "%s:%s" % ((4, 5) if (w and h and abs(w / h - 0.8) < 0.01) else (1, 1) if (w and h and w == h) else (w, h)),
                    "alt": m.get("alt"), "role": role_of(m, i, kind), "colour": (", ".join(pack_colours) if (kind in ("pack", "alt_pack") and i == 0) else colour_of(m, pack_colours))})
    return out


def main():
    pages = tier_pages()
    tiers, tiles_by_tier, custom_by_tier = [], {}, {}
    for size, label, default, chip, sub in TIER_ORDER:
        pg = pages[size]
        t = [x for x in pg["tiers"] if x["size"] == size][0]
        tiers.append({"tier": label, "data_size": size, "dom_label": t["label"], "chip": chip, "sub": sub, "default_handle": t["value"], "product_id": t["pid"]})
        if size == "Single":
            tiles_by_tier[size] = [{"order": i + 1, "handle": x["value"], "colour": x["colorList"]} for i, x in enumerate(pg["tiles"])]
            continue
        lst = []
        for i, x in enumerate(pg["tiles"]):
            lst.append({"order": i + 1, "handle": x["value"], "title": JS[x["value"]]["title"], "badge": badge_of(x["text"]), "customize_button": "Customize" in (x["text"] or ""),
                        "colours": count_colours(x["colorList"]), "tile_image": (x["img"] or "").split("?")[0], "tile_image_width_param": 150,
                        "tile_image_is_gallery_slot_1": norm(x["img"] or "") == norm(PACKS[x["value"]]["media"][0]["src"]), "tile_img_alt": x["imgAlt"]})
        tiles_by_tier[size] = lst
        byo = [c for c in pg["custom"] if c["byo"]]
        custom_by_tier[size] = {"tile_dom_position": 2, "tile_image": byo[0]["img"].split("?")[0] if byo else None, "tile_image_width_param": 300,
                                "bundle_product": "custom-classic-crew-%s-pack" % size, "bundle_media": [norm(m["src"]) for m in JS["custom-classic-crew-%s-pack" % size]["media"]],
                                "bundle_media_px": [(m["width"], m["height"]) for m in JS["custom-classic-crew-%s-pack" % size]["media"]]}

    # product records
    products = {}
    hashes = {}
    pack_handles = list(PACKS.keys())
    for h in pack_handles:
        p = PACKS[h]
        tier = p["pack_size"]
        tile = None
        for size, lst in tiles_by_tier.items():
            for x in lst:
                if x.get("handle") == h:
                    tile = x
        colours = [c for c, n in (tile["colours"] if tile else [])]
        ml = media_list(h, "pack", colours)
        own = video_obj(p.get("carousel_video"), "own carousel_video metafield")
        products[h] = {"kind": "curated_pack", "tier": tier, "title": JS[h]["title"], "product_id": p["id"], "tile_order": tile["order"] if tile else None,
                       "badge": tile["badge"] if tile else None, "colours": tile["colours"] if tile else None, "customize_button": tile["customize_button"] if tile else None,
                       "featured_image_is_media1": True, "variant_featured_media": "none (all variants null)",
                       "own_video": own, "media": ml}
    for size in ("3", "6", "10"):
        h = "custom-classic-crew-%s-pack" % size
        ml = media_list(h, "custom_bundle", [])
        products[h] = {"kind": "custom_bundle_parent", "tier": "%s-Pack" % size, "title": JS[h]["title"], "product_id": JS[h]["id"], "media": ml,
                       "note": "single-image product; shown alone in the main gallery when Custom Pack is opened empty; also the Custom Pack tile image (?width=300)"}
    for size, alts in ALTERNATES.items():
        for opt, h in alts.items():
            if h not in JS or h in products:
                continue
            kind = "alt_pack" if "pack" in h else "alt_single"
            ml = media_list(h, "alt_pack" if kind == "alt_pack" else "single", [])
            products[h] = {"kind": "length_or_hem_alternate", "reached_by": [], "title": JS[h]["title"], "product_id": JS[h]["id"],
                           "server_video_seen_live": ALT_VIDEO_LIVE.get(h, "?"), "media": ml}
    for size, alts in ALTERNATES.items():
        for opt, h in alts.items():
            if h in products and products[h]["kind"] == "length_or_hem_alternate":
                products[h]["reached_by"].append("%s tier -> %s" % ({"Single": "Singles"}.get(size, size + "-Pack"), opt))
    # singles anchor (full) + summary of all 29
    h = "black-crew-neck-tee"
    products[h] = {"kind": "single_anchor", "tier": "Singles", "title": JS[h]["title"], "product_id": JS[h]["id"],
                   "own_video": video_obj(SINGLES[h].get("carousel_video"), "own carousel_video metafield"), "media": media_list(h, "single", ["Black"])}
    singles_summary = []
    for sh, s in SINGLES.items():
        med = s.get("media") or []
        singles_summary.append({"handle": sh, "title": s["title"], "n_media": len(med), "own_video": (s.get("carousel_video") or {}).get("id"),
                                "media1_file": stem(med[0]["src"]) if med else None, "media1_role": role_of(med[0], 0, "single") if med else None,
                                "media2_file": stem(med[1]["src"]) if len(med) > 1 else None, "media2_role": role_of(med[1], 1, "single") if len(med) > 1 else None})

    # duplicate photo groups across family packs (dHash on 180px thumbs, Hamming <= 10)
    allm = []
    for ph, rec in products.items():
        if rec["kind"] != "curated_pack":
            continue
        for m in rec["media"]:
            hsh = dhash(m["src"])
            allm.append((ph, m, hsh))
    groups = []
    for ph, m, hsh in allm:
        if hsh is None:
            continue
        for g in groups:
            if ham(g["hash"], hsh) <= 10:
                g["members"].append((ph, m["pos"], m["id"]))
                break
        else:
            groups.append({"hash": hsh, "members": [(ph, m["pos"], m["id"])], "file": m["file"], "role": m["role"], "colour": m["colour"]})
    gid = {}
    for n, g in enumerate(groups):
        for ph, pos, mid in g["members"]:
            gid[(ph, pos)] = n
    for ph, rec in products.items():
        if rec["kind"] != "curated_pack":
            continue
        for m in rec["media"]:
            n = gid.get((ph, m["pos"]))
            if n is None:
                continue
            g = groups[n]
            others = sorted({x[0] for x in g["members"] if x[0] != ph})
            ids = {x[2] for x in g["members"]}
            m["photo_group"] = n
            m["shared_with_packs"] = others
            m["same_file_reused"] = len(ids) < len(g["members"])
            m["unique_to_pack"] = not others

    # served gallery per pack (what the shopper sees)
    for ph, rec in products.items():
        if rec["kind"] != "curated_pack":
            continue
        n = len(rec["media"])
        has_v = rec["own_video"] is not None
        server = (["VIDEO(own)"] if has_v else []) + ["m%d" % m["pos"] for m in rec["media"]]
        js_swap = ["VIDEO(own)" if has_v else "VIDEO(page product's video: on the staple page = 2832b8b5 fabric-hand video; on video-less pages none)"] + ["m%d" % m["pos"] for m in rec["media"]]
        rec["served"] = {
            "direct_load_slides": server,
            "direct_load_mobile_first_view": "paired slide: [%s | %s] side by side, 2 x 195x244 (gallery 244px tall)" % (server[0], server[1]),
            "direct_load_desktop_first_slide": "index 1 = %s (%s)" % (server[1], "pack hero; video is index 0 / thumb 1" if has_v else "first on-model photo; pack hero is index 0 / thumb 1"),
            "after_tile_click_slides": js_swap,
            "after_tile_click_view": "mobile: paired [video | hero] (or [hero | m2] when the page has no video); desktop: the pack hero (index 1 after the video, else 0)",
            "after_tier_switch": "section HTML swap -> direct_load_slides of the tier's default pack, then slideTo(0): desktop shows index 0 (video if the product has one, else hero); mobile paired slide",
        }

    # template statistics
    tmpl = {}
    for ph, rec in products.items():
        if rec["kind"] != "curated_pack":
            continue
        tmpl[ph] = [m["role"] for m in rec["media"]]

    # behaviour log references
    out = {
        "meta": {
            "what": "True Classic (TC) short-sleeve Classic Crew Neck family: how every tier / curated pack / Custom Pack uses gallery media, and how the gallery behaves.",
            "date": "2026-10-06", "site": "https://www.trueclassictees.com", "read_only": True, "add_to_cart": "never",
            "sources": {"product_json": "audit/data/gallery/raw/<handle>.js.json (public /products/<handle>.js, 30 products)",
                        "pdp_context_json": "audit/data/gallery/raw/ctx_the-staple-6-pack.json (.js-pdp-product-context-json on the live 6-Pack page: 19 packs, 29 singles, families, length family, bundle products, video_data)",
                        "behaviour_logs": "audit/data/gallery/g01..g13 *.json/*.log (own headless Chromium via audit/harness.py)",
                        "screenshots": "audit/shots/gallery/*.png", "tc_source": SRC, "authored_css": "audit/data/gallery/tc_gallery_css_rules.css",
                        "thumbnails": "session scratchpad only (not in the project); contact sheets in audit/gallery/tc_<handle>.png"},
            "page_loads_used": sum(1 for _ in open(os.path.join(DATA, "_page_loads.log"), encoding="utf-8")),
            "role_taxonomy": {"pack_hero": "ghost-mannequin cascade of the pack's shirts on light grey, no model (pos 1 of every pack)", "bundle_bag_render": "'Custom Pack' folded-stack-in-bag render (Custom bundle products)",
                              "model_front_knee_up": "studio on-model, front, head to mid-thigh (TCT_4000_..._JUN_2 / seasonal _3/_7)", "model_full_body": "studio on-model head-to-toe with jeans + sneakers (JUN_1 / seasonal _2/_6)",
                              "model_back": "back view (JUN_5)", "model_crop_chest": "chin-down chest/shoulder crop (JUN_3 / CITADEL_4)", "model_crop_torso_hem": "mid-torso to hem crop (JUN_4)",
                              "detail_sleeve_or_pose": "sleeve pinch / hand-to-chin pose (JUN_6)", "detail_collar_fabric_pinch": "collar/shoulder fabric pinch close-up (JUN_7)", "model_profile_portrait": "side-profile head-and-shoulders (JUN_8)",
                              "callout_infographic": "--DETAILS: on-model crop with leader-line callouts 'No-Itch Label / Hugs Arms & Shoulders / Ultra Soft / Roomy In The Torso' (+ 'Curved Hem' / '2\" Shorter In Length' on those lines)",
                              "fabric_card": "fabric texture in the shirt colour with 3 icons 'Ultra Soft Feel / Breathable / Perfect Stretch' + '60% Combed Ringspun Cotton / 40% Polyester Jersey' (1420x1775)",
                              "fabric_macro_photo": "photo macro of the knit", "ghost_flat_product": "single shirt product-only front on light grey (singles media 2; Custom Pack slot thumbnails)",
                              "model_big_and_tall": "XXL model set (singles only)", "video": "carousel video, 4:5, autoplay muted loop playsinline (not in product .media - comes from a metafield / video_data)"},
        },
        "family": {
            "tiers_dom_order": tiers,
            "tiles_by_tier": tiles_by_tier,
            "custom_pack_by_tier": custom_by_tier,
            "tile_row": {"collapsed": "first 3 curated tiles + the Custom Pack tile (2nd in DOM) + a '+' tile (.curated-packs-show-more-button--tile) that expands the rest",
                         "badges": {"Top Seller": "badge rainbow-glow badge-glow--top-seller, text '\U0001F525Top Seller'", "Seasonal": "badge-glow--seasonal, '\U0001F343Seasonal'", "Flash Deal": "badge--flash-deal ..., '⚡Flash Deal'; Flash Deal tiles have NO Customize bar"},
                         "tile_image": "the pack's gallery slot 1 (pack hero) at ?width=150; Custom Pack tile = bundle product image at ?width=300"},
            "page_video_data": {"the-staple-6-pack page": {"video_position": 0, "family_carousel_video": {"id": FAMILY_VIDEO["id"], "file": "2832b8b5fc904866a1f8ddfd72bbd171", "duration_s": 12.8, "px": "576x720 (4:5)", "what": "hand pinching/rubbing the hem fabric of a dark tee"}},
                                "all-black-6-pack / seasonal pages": {"video_position": 0, "family_carousel_video": None},
                                "black-short-sleeve-curved-hem-crew-3-pack page": {"family_carousel_video": "e07910ef698943d79629921db45f8a0e"},
                                "black-crew-neck-tee (Singles) page": {"family_carousel_video": "fc2c09a942c94db191b59ea81fb743d8"},
                                "reading": "video_data.family_carousel_video is the CURRENT page product's own carousel video; JS tile/swatch swaps insert it for any product that has no video of its own"},
            "singles": singles_summary,
            "length_hem_alternates": ALTERNATES,
        },
        "products": products,
        "template_roles_by_pack": tmpl,
        "photo_groups": [{"group": n, "file": g["file"], "role": g["role"], "colour": g["colour"], "members": g["members"]} for n, g in enumerate(groups) if len(g["members"]) > 1],
        "template": spec_tc.TEMPLATE,
        "behaviour": spec_tc.BEHAVIOUR,
        "ui": spec_tc.UI,
        "around_the_gallery": spec_tc.AROUND,
        "alt_text": spec_tc.ALT,
    }
    path = os.path.join(DATA, "tc_media.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("wrote", path, os.path.getsize(path))
    return out


if __name__ == "__main__":
    main()
