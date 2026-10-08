"""Contact sheets of TC galleries (analysis only): audit/gallery/tc_<handle>.png for every product in
tc_media.json, plus tc__overview_by_tier.png (all 19 curated packs, slot by slot, colour-coded by role).
Thumbnails are read from the session scratchpad (never stored in the project)."""
import json, os
from PIL import Image, ImageDraw, ImageFont
from thumbs import SCRATCH, key as tkey, norm

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data", "gallery")
D = json.load(open(os.path.join(DATA, "tc_media.json"), encoding="utf-8"))
F = lambda n, b=False: ImageFont.truetype("arialbd.ttf" if b else "arial.ttf", n)
ROLE_COL = {"pack_hero": "#E07A00", "bundle_bag_render": "#E07A00", "video": "#D00000", "callout_infographic": "#7B2CBF",
            "fabric_card": "#2B9348", "fabric_macro_photo": "#2B9348", "model_front_knee_up": "#1D4ED8", "model_full_body": "#0EA5E9",
            "model_back": "#64748B", "ghost_flat_product": "#111111", "model_big_and_tall": "#DB2777"}
SHORT = {"pack_hero": "PACK HERO", "bundle_bag_render": "BAG RENDER", "video": "VIDEO", "callout_infographic": "CALLOUT (DETAILS)",
         "fabric_card": "FABRIC CARD", "fabric_macro_photo": "FABRIC MACRO", "model_front_knee_up": "model front", "model_full_body": "model full body",
         "model_back": "model back", "model_crop_chest": "chest crop", "model_crop_torso_hem": "hem crop", "detail_sleeve_or_pose": "sleeve/pose detail",
         "detail_collar_fabric_pinch": "collar pinch", "model_profile_portrait": "profile", "ghost_flat_product": "GHOST FLAT", "model_big_and_tall": "big & tall (XXL)"}


def rc(role):
    return ROLE_COL.get(role, "#A16207")


def thumb(src, size):
    fp = os.path.join(SCRATCH, tkey(src))
    if not os.path.exists(fp):
        fp += ".jpg"
    try:
        im = Image.open(fp).convert("RGB")
    except Exception:
        im = Image.new("RGB", (160, 200), "#ccc")
    tw, th = size
    # object-fit: cover into 4:5 (what TC does)
    r = max(tw / im.width, th / im.height)
    im = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))))
    x0, y0 = (im.width - tw) // 2, (im.height - th) // 2
    return im.crop((x0, y0, x0 + tw, y0 + th))


def wrap(text, n, lines):
    words, out, cur = (text or "").split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
        if len(out) == lines:
            break
    if len(out) < lines and cur:
        out.append(cur)
    if len(out) == lines and len(" ".join(out)) < len(text or ""):
        out[-1] = out[-1][: n - 1] + "…"
    return out[:lines]


def cells_for(rec):
    cells = []
    v = rec.get("own_video")
    if v:
        cells.append({"label": "slot 0", "role": "video", "src": v["preview"], "colour": "", "px": "%sx%s %ss" % (v["w"], v["h"], v["duration_s"]),
                      "alt": "own video %s - poster = frame 0; autoplay muted loop" % str(v["id"]), "share": ""})
    for m in rec["media"]:
        sh = m.get("shared_with_packs")
        share = "" if sh is None else ("UNIQUE" if not sh else "shared x%d" % (len(sh) + 1))
        cells.append({"label": "slot %d" % (len(cells)), "role": m["role"], "src": m["src"], "colour": m.get("colour") or "", "px": "%sx%s" % (m["w"], m["h"]),
                      "alt": m.get("alt") or "(no alt)", "share": share})
    return cells


def sheet(handle, rec):
    cells = cells_for(rec)
    per_row = min(len(cells), 10)
    rows = (len(cells) + per_row - 1) // per_row
    CW, TW, TH = 168, 152, 190
    head = 92
    CH = TH + 92
    W = max(per_row * CW + 16, 900)
    img = Image.new("RGB", (W, head + rows * CH + 34), "white")
    dr = ImageDraw.Draw(img)
    tier = rec.get("tier") or ""
    title = "%s  |  %s  |  %s" % (tier, rec.get("title"), handle)
    dr.text((10, 8), title[:150], fill="black", font=F(15, True))
    cols = ", ".join("%dx %s" % (n, c) if n > 1 else c for c, n in (rec.get("colours") or []))
    line2 = "badge: %s   colours: %s   media: %d%s" % (rec.get("badge") or "-", cols or "-", len(rec["media"]), "  + own video" if rec.get("own_video") else "")
    if rec.get("kind") == "length_or_hem_alternate":
        line2 = "reached by: %s   server video seen: %s   media: %d" % ("; ".join(rec.get("reached_by") or []), rec.get("server_video_seen_live"), len(rec["media"]))
    if rec.get("kind") == "custom_bundle_parent":
        line2 = rec.get("note", "")
    dr.text((10, 30), line2[:170], fill="#333", font=F(12))
    sv = rec.get("served") or {}
    line3 = ("direct load -> mobile: %s | desktop: %s" % (sv.get("direct_load_mobile_first_view", "").split(" side")[0], sv.get("direct_load_desktop_first_slide", ""))) if sv else ""
    dr.text((10, 48), line3[:175], fill="#555", font=F(11))
    for i, c in enumerate(cells):
        x, y = 8 + (i % per_row) * CW, head + (i // per_row) * CH
        t = thumb(c["src"], (TW, TH))
        img.paste(t, (x + 4, y + 4))
        dr.rectangle((x + 1, y + 1, x + TW + 6, y + TH + 6), outline=rc(c["role"]), width=3)
        if c["role"] == "video":
            dr.polygon([(x + TW / 2 - 14, y + TH / 2 - 18), (x + TW / 2 - 14, y + TH / 2 + 18), (x + TW / 2 + 18, y + TH / 2)], fill="white", outline="black")
        dr.rectangle((x + 4, y + 4, x + 58, y + 20), fill="black")
        dr.text((x + 8, y + 5), c["label"], fill="white", font=F(11, True))
        ty = y + TH + 10
        dr.text((x + 3, ty), SHORT.get(c["role"], c["role"]), fill=rc(c["role"]), font=F(12, True))
        dr.text((x + 3, ty + 15), ("%s  %s" % (c["colour"][:20], c["px"]))[:30], fill="#222", font=F(10))
        dr.text((x + 3, ty + 28), c["share"], fill="#B00020" if c["share"] == "UNIQUE" else "#555", font=F(10, c["share"] == "UNIQUE"))
        for k, ln in enumerate(wrap('"%s"' % c["alt"], 30, 3)):
            dr.text((x + 3, ty + 41 + 12 * k), ln, fill="#666", font=F(9))
    # mobile pairing bracket over slots 0-1 (curated packs / alternates / singles with >= 2 slides)
    if len(cells) >= 2:
        y = head - 10
        dr.line((10, y, 8 + 2 * CW - 4, y), fill="#D00000", width=3)
        dr.line((10, y, 10, y + 8), fill="#D00000", width=3)
        dr.line((8 + 2 * CW - 4, y, 8 + 2 * CW - 4, y + 8), fill="#D00000", width=3)
        dr.text((8 + 2 * CW + 6, y - 7), "<- mobile (<=500px): slots 0+1 = ONE paired slide, 2 x 195x244, gallery 244px tall", fill="#D00000", font=F(10, True))
    dr.text((10, img.height - 18), "TC analysis only - thumbnails from trueclassictees.com CDN (?width=180), object-fit:cover into 4:5 like the PDP. Frame colour = role.", fill="#888", font=F(10))
    path = os.path.join(HERE, "tc_%s.png" % handle)
    img.save(path, optimize=True)
    return path


def overview():
    tiers = {"10-Pack": [], "6-Pack": [], "3-Pack": []}
    order = {t["handle"]: (s, t["order"]) for s, lst in D["family"]["tiles_by_tier"].items() if s != "Single" for t in lst}
    for h, r in D["products"].items():
        if r["kind"] == "curated_pack":
            tiers[r["tier"]].append((order.get(h, ("", 99))[1], h, r))
    TW, TH, CW = 74, 92, 80
    rows = sum(len(v) for v in tiers.values())
    W = 290 + 11 * CW
    img = Image.new("RGB", (W, 60 + rows * (TH + 14) + 3 * 28 + 120), "white")
    dr = ImageDraw.Draw(img)
    dr.text((10, 8), "TC Classic Crew Neck (short sleeve) - every curated pack's gallery, slot by slot (direct-load order; slot 0 = own video when present)", fill="black", font=F(14, True))
    dr.text((10, 30), "Frame colour = role: orange hero, red video, purple DETAILS callout, blue front knee-up, light-blue full body, slate back, brown crops/details, green fabric card/macro", fill="#444", font=F(11))
    y = 52
    for tier in ("10-Pack", "6-Pack", "3-Pack"):
        dr.text((10, y + 4), tier, fill="black", font=F(14, True))
        y += 26
        for _, h, r in sorted(tiers[tier]):
            cells = cells_for(r)
            lab = "%s %s" % ("[%s]" % r["badge"] if r.get("badge") else "", h)
            dr.text((10, y + 4), lab[:44], fill="black", font=F(10, True))
            cols = ", ".join("%dx %s" % (n, c) if n > 1 else c for c, n in (r.get("colours") or []))
            for k, ln in enumerate(wrap(cols, 44, 3)):
                dr.text((10, y + 20 + 12 * k), ln, fill="#555", font=F(9))
            for i, c in enumerate(cells):
                x = 290 + i * CW
                img.paste(thumb(c["src"], (TW, TH)), (x + 3, y + 3))
                dr.rectangle((x + 1, y + 1, x + TW + 4, y + TH + 4), outline=rc(c["role"]), width=3)
                if c["share"] == "UNIQUE" and c["role"] != "pack_hero":
                    dr.text((x + 5, y + TH - 12), "UNIQUE", fill="#B00020", font=F(9, True))
            y += TH + 14
        y += 4
    path = os.path.join(HERE, "tc__overview_by_tier.png")
    img = img.crop((0, 0, img.width, y + 10))
    img.save(path, optimize=True)
    return path


if __name__ == "__main__":
    out = []
    for h, r in D["products"].items():
        out.append(sheet(h, r))
    out.append(overview())
    print(len(out), "sheets")
    for p in out[-3:]:
        print(p)
