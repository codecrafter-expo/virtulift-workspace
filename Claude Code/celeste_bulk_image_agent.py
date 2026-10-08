#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse, base64, csv, html, os, re, shutil, statistics, time, urllib.request

VALID_EXT = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}
IGNORE_DIRS = {
    "00_source_by_variant","01_manifest","02_classified_by_variant","03_prompts_by_variant",
    "04_clean_no_text_outputs","05_final_template_outputs","06_shopify_ready","07_ads_ready",
    "08_rejected_needs_review","09_reports","config","templates","scripts"
}

TYPE_MAP = {
    "01": ("full_body_composite_feature", "pdp_composite_dual_feature_layout", "Smooth Waist Support / Natural Lift Fit", "Stay-put comfort, sleek shaping / Flattering contour, no squeeze"),
    "02": ("front_full_body_product", "clean_catalog_product_layout", "Smooth Tummy Support", "High-rise comfort that stays put"),
    "03": ("waist_closeup_slimming", "sculpted_waist_closeup_layout", "Sculpted Waist Fit", "Smooth support without squeezing"),
    "04": ("yoga_no_roll_no_slip", "movement_no_roll_layout", "No Roll Waistband", "Secure fit through every move"),
    "05": ("glute_closeup_lift", "natural_lift_closeup_layout", "Natural Lift Fit", "Contoured support, no squeeze"),
    "06": ("size_chart_fabric_benefit", "size_chart_fabric_benefit_layout", "Curve-Hugging Sculpt Fabric", "Breathable / Moisture-wicking / Soft and smooth / Shaping compression"),
    "07": ("pocket_closeup", "pocket_or_smooth_side_detail_layout", "Smooth Side Fit", "Clean contour without bulk"),
    "08": ("front_waistband_closeup", "smooth_tummy_support_layout", "Smooth Tummy Support", "High-rise comfort that stays put"),
    "09": ("back_full_body_lifestyle", "clean_back_lifestyle_layout", "Natural Lift Fit", "Flattering contour, no squeeze"),
    "10": ("multi_feature_callout", "multi_callout_feature_layout", "Multi Feature Callouts", "Waist Sculpt Design / Natural Lift Design / Smooth Side Fit / Seamless Comfort"),
    "11": ("lifestyle_compression_pose", "lifestyle_compression_layout", "Perfectly Balanced Comfort & Compression", "Supportive stretch designed for everyday movement"),
    "12": ("wearing_guide_3_step", "instructional_3_step_layout", "Wearing Our Butt-Lifting Design", "3-step wearing and adjustment guide"),
}

def read_config(path):
    data = {}
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip()
        if v.startswith("[") and v.endswith("]"):
            data[k] = [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()]
        elif v.lower() in ("true","false"):
            data[k] = v.lower() == "true"
        elif v.startswith('"') and v.endswith('"'):
            data[k] = v[1:-1]
        elif v.startswith("'") and v.endswith("'"):
            data[k] = v[1:-1]
        else:
            try: data[k] = int(v)
            except ValueError: data[k] = v
    return data

def load_env_file(path):
    env_path = Path(path)
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip()
        if not k or k in os.environ:
            continue
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            v = v[1:-1]
        os.environ[k] = v

def load_runtime_env(config_path):
    script_dir = Path(__file__).resolve().parent
    config_dir = Path(config_path).resolve().parent
    candidates = [Path.cwd() / ".env", script_dir / ".env", config_dir / ".env", config_dir.parent / ".env"]
    try:
        from dotenv import load_dotenv
    except ImportError:
        load_dotenv = None
    for candidate in candidates:
        if load_dotenv and candidate.exists():
            load_dotenv(dotenv_path=candidate, override=False)
        else:
            load_env_file(candidate)

def require_openai_api_key(config_path):
    load_runtime_env(config_path)
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Add it to .env as OPENAI_API_KEY=sk-... "
            "or set it in the environment before running full-production."
        )
    return api_key

def slugify(s):
    s = re.sub(r"[_\s]+", "-", s.strip().lower())
    s = re.sub(r"[^a-z0-9-]+", "", s)
    return re.sub(r"-+", "-", s).strip("-") or "variant"

def pretty(s):
    return re.sub(r"[-_]+", " ", s).strip().title()

def folders(root):
    names = {
        "source":"00_source_by_variant", "manifest":"01_manifest", "classified":"02_classified_by_variant",
        "prompts":"03_prompts_by_variant", "clean":"04_clean_no_text_outputs", "final":"05_final_template_outputs",
        "shopify":"06_shopify_ready", "ads":"07_ads_ready", "rejected":"08_rejected_needs_review", "reports":"09_reports"
    }
    out = {k: root / v for k,v in names.items()}
    for p in out.values(): p.mkdir(parents=True, exist_ok=True)
    return out

def image_number(path, idx):
    m = re.search(r"(^|[^0-9])([0-9]{1,2})([^0-9]|$)", path.stem)
    return f"{int(m.group(2)):02d}" if m else f"{idx:02d}"

def selected(num, cfg):
    sel = cfg.get("image_numbers_to_generate", "all")
    if isinstance(sel, str) and sel.lower() == "all":
        return True
    if isinstance(sel, list):
        return num in {f"{int(x):02d}" if str(x).isdigit() else str(x) for x in sel}
    return True

def out_name(variant, num, typ):
    return f"celeste_{variant}_{num}_{typ.replace('_','-')}.png"

def build_jobs(root, cfg, f):
    jobs, skipped = [], []
    for var_dir in sorted([p for p in root.iterdir() if p.is_dir() and p.name not in IGNORE_DIRS]):
        variant = slugify(var_dir.name)
        color = pretty(var_dir.name)
        imgs = sorted([p for p in var_dir.iterdir() if p.is_file() and p.suffix.lower() in VALID_EXT])
        for idx, src in enumerate(imgs, 1):
            num = image_number(src, idx)
            if not selected(num, cfg):
                skipped.append((str(src), f"image {num} not selected"))
                continue
            typ, template, headline, subtext = TYPE_MAP.get(num, TYPE_MAP["02"])
            name = out_name(variant, num, typ)
            jobs.append({
                "variant_color": color, "variant_slug": variant, "source_folder": str(var_dir),
                "source_file": src.name, "source_path": str(src), "image_number": num,
                "detected_image_type": typ, "assigned_prompt_type": typ, "assigned_template": template,
                "preserve_color_instruction": f"Preserve exact {color} leggings color from the source image.",
                "color_hex": "",
                "pocket_policy": cfg.get("pocket_policy_default", "remove"),
                "headline": headline, "subtext": subtext,
                "output_prompt_file": str(f["prompts"] / variant / f"{num}_{typ}.txt"),
                "clean_output_file": str(f["clean"] / variant / name),
                "final_output_file": str(f["final"] / variant / name),
                "shopify_output_file": str(f["shopify"] / variant / name),
                "ads_output_file": str(f["ads"] / variant / name),
                "final_width": cfg.get("final_width", 1200), "final_height": cfg.get("final_height", 1600),
                "final_aspect_ratio": cfg.get("final_aspect_ratio", "3:4"),
                "status":"pending", "quality_notes":"", "pocket_removed":"pending",
                "color_checked":"pending", "ready_for_shopify":"false", "ready_for_ads":"false"
            })
    return jobs, skipped

def legacy_layout_prompt(job):
    return f"""Recreate the uploaded product image as one original Celeste L'Amour ecommerce product asset.

Output format:
One standalone 3:4 portrait image.
Final size: 1200 x 1600 px.
Generate exactly one image for this source file.
Do not create a collage.
Do not create a grid.
Do not create a contact sheet.
Do not include multiple product images inside one final image.
Do not show images 01-12 together.
This final output must be a single Shopify-ready product image.

Variant color:
{job['variant_color']}

Source file:
{job['source_file']}

Image number:
{job['image_number']}

Image type:
{job['assigned_prompt_type']}

Template:
{job['assigned_template']}

Preserve the exact leggings color from the uploaded source image. Do not shift the leggings into another shade or another variant. Maintain realistic matte fabric texture, lighting, shadows, compression, and body contouring.

Remove competitor branding, typography, arrows, logos, watermarks, text placement, and layout details.

Pocket instruction:
{job['pocket_policy']}

If removing the pocket, remove the pocket opening, pocket seam, pocket outline, stitching curve, pocket-shaped panel, and pocket-shaped fabric distortion. Reconstruct the leggings so the side area looks smooth, seamless, premium, natural, and realistic.

Use the Celeste L'Amour visual system:
- soft warm beige or light neutral background
- clean premium ecommerce lighting
- elegant modern typography
- refined spacing
- subtle minimalist callout lines
- polished Shopify PDP / ad-ready composition
- single-image 3:4 portrait layout

Apply this headline and subtext:
{job['headline']}
{job['subtext']}

Negative prompt:
No collage, no grid, no contact sheet, no 7-image layout, no 9-image layout, no multi-panel overview, no multiple source images inside one output, no copied competitor layout, no competitor logo, no watermark, no misspelled text, no random extra text, no distorted body, no extra limbs, no warped hands, no warped feet, no color drift, no blurry fabric, no unnatural shadows, no messy seams, no leftover pocket artifacts unless intentionally kept.

Quality checklist:
- final image is exactly 1200 x 1600 px
- final aspect ratio is 3:4 portrait
- exactly one standalone output
- no collage/grid/contact-sheet output
- product color matches variant
- pocket policy followed
- no competitor branding remains
- Shopify-ready and ads-ready
"""

def write_csv(jobs, path):
    # Merge with the existing manifest so filtered runs (--variant/--numbers/--limit)
    # update their own rows without clobbering everyone else's.
    rows = {}
    if path.exists():
        with path.open(encoding="utf-8") as fp:
            for r in csv.DictReader(fp):
                rows[(r.get("variant_slug", ""), r.get("image_number", ""))] = r
    for j in jobs:
        rows[(j["variant_slug"], j["image_number"])] = j
    if not rows:
        return
    fields = list(jobs[0].keys()) if jobs else list(next(iter(rows.values())).keys())
    merged = [{k: r.get(k, "") for k in fields} for r in rows.values()]
    merged.sort(key=lambda r: (r.get("variant_slug", ""), r.get("image_number", "")))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=fields)
        w.writeheader()
        w.writerows(merged)

def copy_sources(jobs, f):
    for j in jobs:
        src = Path(j["source_path"])
        for dst in [f["source"] / j["variant_slug"] / src.name, f["classified"] / j["variant_slug"] / j["assigned_prompt_type"] / src.name]:
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists(): shutil.copy2(src, dst)

def bg_color(img):
    rgb = img.convert("RGB")
    w,h = rgb.size
    patch = max(8, min(w,h)//24)
    boxes = [(0,0,patch,patch),(w-patch,0,w,patch),(0,h-patch,patch,h),(w-patch,h-patch,w,h)]
    pix = []
    for box in boxes:
        data = list(rgb.crop(box).getdata())
        pix += data[::max(1, len(data)//600)]
    return tuple(int(statistics.median([p[i] for p in pix])) for i in range(3))

def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*(int(c) for c in rgb))

def _color_dist(a, b):
    return (sum((a[i] - b[i]) ** 2 for i in range(3))) ** 0.5

def garment_color(src):
    # Sample the dominant garment color from a central-lower band of the source.
    # Used only as an approximate hex HINT for the generation prompt; the source
    # pixels are never uploaded to the image API. Background-near pixels are dropped.
    img = Image.open(src).convert("RGB")
    w, h = img.size
    bg = bg_color(img)
    region = img.crop((int(w * 0.28), int(h * 0.45), int(w * 0.72), int(h * 0.93)))
    region.thumbnail((140, 180), Image.Resampling.BILINEAR)
    pixels = list(region.getdata())
    fg = [p for p in pixels if _color_dist(p, bg) >= 40]
    if len(fg) < 25:
        fg = pixels
    med = tuple(int(statistics.median([p[i] for p in fg])) for i in range(3))
    return med, rgb_to_hex(med)

def make_3x4(src, dst, W=1200, H=1600):
    img = Image.open(src).convert("RGB")
    r_src, r_dst = img.width/img.height, W/H
    if r_src >= r_dst:
        nw, nh = W, round(W/r_src)
    else:
        nh, nw = H, round(H*r_src)
    resized = img.resize((nw,nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (W,H), bg_color(img))
    canvas.paste(resized, ((W-nw)//2, (H-nh)//2))
    dst.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dst, "PNG", compress_level=1)

def cover_crop(src, dst, W, H):
    # Scale to fill the target canvas, then center-crop the overflow.
    img = Image.open(src).convert("RGB")
    scale = max(W / img.width, H / img.height)
    nw, nh = max(W, round(img.width * scale)), max(H, round(img.height * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    x, y = (nw - W) // 2, (nh - H) // 2
    out = resized.crop((x, y, x + W, y + H))
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst, "PNG", compress_level=1)

def seamless_extend(src, dst, W, H):
    # Fit the whole graphic inside the target canvas (nothing cropped), then
    # extend the leftover margins by stretching+blurring the image edges so the
    # background continues seamlessly. Full-bleed result with zero content loss.
    from PIL import ImageFilter
    img = Image.open(src).convert("RGB")
    scale = min(W / img.width, H / img.height)
    nw, nh = max(1, round(img.width * scale)), max(1, round(img.height * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (W, H), bg_color(img))
    x, y = (W - nw) // 2, (H - nh) // 2
    strip = 14
    if x > 0:
        left = resized.crop((0, 0, strip, nh)).resize((x, nh), Image.Resampling.BILINEAR)
        right = resized.crop((nw - strip, 0, nw, nh)).resize((W - nw - x, nh), Image.Resampling.BILINEAR)
        canvas.paste(left.filter(ImageFilter.GaussianBlur(5)), (0, y))
        canvas.paste(right.filter(ImageFilter.GaussianBlur(5)), (x + nw, y))
    if y > 0:
        top = resized.crop((0, 0, nw, strip)).resize((nw, y), Image.Resampling.BILINEAR)
        bottom = resized.crop((0, nh - strip, nw, nh)).resize((nw, H - nh - y), Image.Resampling.BILINEAR)
        canvas.paste(top.filter(ImageFilter.GaussianBlur(5)), (x, 0))
        canvas.paste(bottom.filter(ImageFilter.GaussianBlur(5)), (x, y + nh))
    canvas.paste(resized, (x, y))
    dst.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dst, "PNG", compress_level=1)

def force_3x4_no_crop(src, dst, W=1200, H=1600):
    img = Image.open(src)
    if img.size == (W, H):
        dst.parent.mkdir(parents=True, exist_ok=True)
        img.convert("RGB").save(dst, "PNG", compress_level=1)
        return
    make_3x4(src, dst, W, H)

def reject_generated_file(path, f, job, reason, attempt=None):
    if not path.exists():
        return
    suffix = f".attempt-{attempt}" if attempt is not None else ""
    rejected = f["rejected"] / job["variant_slug"] / f"{path.stem}{suffix}{path.suffix}"
    rejected.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, rejected)

def likely_collage_grid_contact_sheet(path):
    if not path.exists():
        return True, "missing generated file"
    img = Image.open(path).convert("RGB").resize((300, 400), Image.Resampling.BILINEAR)
    w, h = img.size
    pix = img.load()

    def channel_stats(values):
        means = [sum(v[i] for v in values) / len(values) for i in range(3)]
        variance = sum(sum((v[i] - means[i]) ** 2 for i in range(3)) for v in values) / len(values)
        brightness = sum(means) / 3
        return variance, brightness

    def stripe_values(axis, pos, width=4):
        values = []
        if axis == "x":
            for x in range(max(0, pos - width), min(w, pos + width + 1)):
                for y in range(h):
                    values.append(pix[x, y])
        else:
            for y in range(max(0, pos - width), min(h, pos + width + 1)):
                for x in range(w):
                    values.append(pix[x, y])
        return values

    def divider_count(axis):
        limit = w if axis == "x" else h
        hits = 0
        for frac in [0.25, 1/3, 0.5, 2/3, 0.75]:
            pos = int(limit * frac)
            vals = stripe_values(axis, pos)
            variance, brightness = channel_stats(vals)
            if variance < 120 and (brightness > 210 or brightness < 45):
                hits += 1
        return hits

    vertical = divider_count("x")
    horizontal = divider_count("y")
    if vertical >= 2 or horizontal >= 2 or (vertical >= 1 and horizontal >= 1):
        return True, f"collage/grid/contact-sheet heuristic triggered (vertical dividers={vertical}, horizontal dividers={horizontal})"
    return False, "single-image heuristic passed"

def decode_image_response(result):
    if not getattr(result, "data", None):
        raise RuntimeError("API returned no image data")
    if len(result.data) != 1:
        raise RuntimeError(f"API returned {len(result.data)} images; expected exactly 1")
    item = result.data[0]
    b64 = getattr(item, "b64_json", None)
    if b64:
        return base64.b64decode(b64)
    url = getattr(item, "url", None)
    if url:
        with urllib.request.urlopen(url, timeout=120) as response:
            return response.read()
    raise RuntimeError("API response did not include b64_json or url image data")

# Where the photo should leave clean negative space so the Pillow reference
# template can place typography there. Keyed by prompt type.
NEGSPACE = {
    "full_body_composite_feature": "Place the model in the right half of the frame; leave the left half as clean, open background.",
    "front_full_body_product": "Place the model slightly right of center; leave the left third as clean, open background.",
    "waist_closeup_slimming": "Keep the garment detail in the right two-thirds; leave the left third as clean, open background.",
    "yoga_no_roll_no_slip": "Keep the pose in the lower-right two-thirds; leave the upper-left area as clean, open background.",
    "glute_closeup_lift": "Keep the garment detail in the left two-thirds; leave the upper-right area as clean, open background.",
    "back_full_body_lifestyle": "Place the model right of center; leave the left third as clean, open background.",
    "multi_feature_callout": "Place the model in the right half of the frame; leave the left half as clean, open background.",
    "lifestyle_compression_pose": "Place the model in the right half of the frame; leave the left half as clean, open background.",
    "front_waistband_closeup": "Keep the garment detail in the right two-thirds; leave the left third as clean, open background.",
    "size_chart_fabric_benefit": "Place the model in the left half of the frame; leave the right half as clean, open background.",
    "pocket_closeup": "Keep the garment detail in the right two-thirds; leave the left third as clean, open background.",
    "wearing_guide_3_step": "Center the model full-body from behind, head to feet fully visible with margin.",
}

def prompt(job):
    negspace = NEGSPACE.get(job["assigned_prompt_type"], "")
    return f"""Clean and recompose the uploaded leggings product image as one original no-text product photograph.

Output format:
One standalone clean product photo on a tall portrait canvas (1408 x 1632).
Extend the studio scene naturally to fill the whole canvas — warm cream / soft beige seamless studio background with soft natural shadows, optionally a subtle white architectural arch panel behind the model.
{negspace}
Generate exactly one cleaned image for this source file.
Use only the single uploaded source image as input.
Do not create a collage, grid, or contact sheet.
Do not include multiple product images inside one image.
Do not render typography, headlines, subtext, icons, callout lines, size charts, or branded layouts.
Do not add any text of any kind.

Variant color:
{job['variant_color']}

Source file:
{job['source_file']}

Image number:
{job['image_number']}

Image type:
{job['assigned_prompt_type']}

Preserve the exact {job['variant_color']} leggings color from the uploaded source image. Do not shift the leggings into another shade or another variant.
Preserve the source pose, anatomy, fabric texture, lighting, shadows, compression, and body contouring.
Keep the result realistic, matte, premium, flattering, and natural.

Remove competitor text, typography, arrows, logos, watermarks, brand names, Halara, UltraSculpt, and layout marks.
Remove every logo and brand mark from all clothing and footwear — shoes must be plain unbranded white sneakers.

Pocket instruction:
{job['pocket_policy']}

If removing the pocket, remove the pocket opening, pocket seam, pocket outline, stitching curve, pocket-shaped panel, and pocket-shaped fabric distortion. Reconstruct the leggings so the side area looks smooth, seamless, premium, natural, and realistic.

Output clean no-text product photography only.

Negative prompt:
No text, no words, no letters, no numbers, no typography, no captions, no icons, no callout lines, no size chart, no brand lockup, no collage, no grid, no contact sheet, no 7-image layout, no 9-image layout, no 12-image layout, no multi-panel overview, no multiple source images inside one output, no copied competitor layout, no competitor logo, no watermark, no arrows, no pocket opening, no pocket seam, no pocket outline, no pocket stitching curve, no pocket panel, no pocket-shaped distortion, no distorted body, no extra limbs, no warped hands, no warped feet, no color drift, no blurry fabric, no unnatural shadows, no messy seams, no leftover pocket artifacts unless intentionally kept.

Quality checklist:
- clean image is no-text product photography
- one standalone 1408 x 1632 portrait output
- no collage/grid/contact-sheet output
- product color matches the source exactly
- pocket policy followed
- no competitor branding remains
"""

COMPOSITION = {
    "full_body_composite_feature": "a full-body three-quarter back view of a woman standing upright, showing the high waistband fit",
    "front_full_body_product": "a clean full-body front-facing catalog view of a woman standing in a relaxed neutral pose",
    "waist_closeup_slimming": "a cropped mid-section view from ribcage to mid-thigh on a standing model wearing a sports bra and the leggings, focused on the high-rise waistband",
    "yoga_no_roll_no_slip": "a standing or gentle stretching activewear pose that shows waistband security and flexibility",
    "glute_closeup_lift": "a three-quarter back view from mid-back to the knee on a standing model, showing the smooth contouring fit of the leggings",
    "back_full_body_lifestyle": "a clean full-body three-quarter-back lifestyle view of a woman standing",
    "multi_feature_callout": "a clean full-body side-back view with open negative space around the figure",
    "lifestyle_compression_pose": "a confident full-body lifestyle pose with natural everyday movement",
    "front_waistband_closeup": "a cropped front mid-section view from navel to upper thigh on a standing model wearing a sports bra and the leggings, focused on the high-rise waistband",
    "size_chart_fabric_benefit": "a cropped waist-to-knee product view of the leggings on a standing model",
    "pocket_closeup": "a side-profile view from waist to knee on a standing model, showing the smooth seamless side with no pocket",
    "wearing_guide_3_step": "a clean full-body back view of a woman adjusting the high waistband",
}

# Per-variant color language from the kit config (02_CONFIG/celeste_production_config.json).
# description replaces the bare color name in prompts; avoid-list guards against drift.
VARIANT_COLOR_SPEC = {
    "red-plum": ("rich muted deep plum-red with burgundy undertones, matte premium finish",
                 ["purple", "pink", "brown", "black", "bright red"]),
    "volcanic-ash": ("medium smoky ash gray, neutral to slightly warm, matte premium finish",
                     ["blue", "brown", "green", "black", "silver"]),
}

# Per-type layout spec for one-pass composed graphics (typography rendered by the
# image model). Style matched to the approved Celeste reference set.
COMPOSED_LAYOUT = {
    "full_body_composite_feature": """Layout: premium PDP composite graphic.
Right ~55% of the canvas: hero photo — a full-body three-quarter back view of the model standing, head to shoes visible, white sneakers.
Left column: two stacked rounded-corner inset close-up photo cards with a thin warm-tan border — top card a side waistband close-up, bottom card a back contour close-up of the same leggings.
Under each inset card: a small beige circular badge containing a thin-line minimalist icon, then the feature title in an elegant serif font in dark warm brown, then one short line of small sans-serif subtext in lighter brown.
Feature block 1 — title "Smooth Waist Support", subtext "Stay-put comfort, sleek shaping".
Feature block 2 — title "Natural Lift Fit", subtext "Flattering contour, no squeeze".""",
    "front_full_body_product": """Layout: clean catalog product image.
Centered full-body front view of the model, generous cream negative space, no text anywhere, no graphic elements. Pure premium product photography.""",
    "waist_closeup_slimming": """Layout: feature close-up graphic.
Photo fills the canvas: cropped mid-section view from ribcage to mid-thigh, model standing, sports bra and leggings, focused on the smooth high-rise waistband.
In the open negative-space area: the headline "Sculpted Waist Fit" in a large elegant serif font in dark warm brown on two lines, a thin tan divider line beneath it, then small sans-serif subtext "Smooth support without squeezing".""",
    "yoga_no_roll_no_slip": """Layout: movement feature graphic.
Photo fills the canvas: model in a gentle standing stretch or lunge activewear pose showing waistband security.
In the open negative-space area: the headline "No Roll Waistband" in a large elegant serif font in dark warm brown, a thin tan divider, then small sans-serif subtext "Secure fit through every move". Add one small beige circular badge with a thin-line waistband icon near the text.""",
    "glute_closeup_lift": """Layout: fit feature graphic.
Photo fills the canvas: a modest three-quarter back view of the model standing, framed from the shoulders down to the calves, fully dressed in a sports bra and the leggings, showing the smooth tailored fit of the garment.
A single thin curved gold accent line follows the outer seam line of the leggings.
In the upper open corner: the headline "Natural Lift Fit" in a large elegant serif font in dark warm brown on two lines, a small tan diamond divider, then small sans-serif subtext "Contoured support, no squeeze". One small beige circular badge with a thin-line icon below the text.""",
    "back_full_body_lifestyle": """Layout: clean lifestyle product image.
Full-body three-quarter back view, model standing slightly off-center with generous cream negative space, white sneakers, no text anywhere. Pure premium product photography.""",
    "multi_feature_callout": """Layout: multi-feature overview graphic.
Center: full-body side-back view of the model.
Around the figure: four minimal feature callouts, each a thin straight tan line pointing to the garment with a serif label in dark warm brown and one short sans-serif subtext line:
"Waist Sculpt Design — Smooth, supportive tummy control" pointing to the waistband;
"Natural Lift Design — Contours and enhances your shape" pointing to the back contour;
"Smooth Side Fit — Clean contour without bulk" pointing to the side hip;
"Seamless Comfort — Smooth, flattering fit for all-day wear" pointing to the thigh.""",
    "lifestyle_compression_pose": """Layout: lifestyle hero graphic.
Photo fills the canvas: confident full-body lifestyle pose with natural movement.
Across the top open area: the headline "Perfectly Balanced Comfort & Compression" in an elegant serif font in dark warm brown on two lines, then small sans-serif subtext "Supportive stretch designed for everyday movement".""",
    "front_waistband_closeup": """Layout: tummy-support feature close-up.
Photo fills the canvas: cropped front mid-section from navel to upper thigh, model standing, sports bra and leggings, focused on the smooth high-rise front waistband.
In the open negative-space area: the headline "Smooth Tummy Support" in a large elegant serif font in dark warm brown on two lines, a thin tan divider, then small sans-serif subtext "High-rise comfort that stays put".""",
    "size_chart_fabric_benefit": """Layout: fabric benefit graphic.
Top half: cropped waist-to-knee photo of the leggings on the model.
Title above or beside the photo: "Curve-Hugging Sculpt Fabric" in an elegant serif font in dark warm brown.
Bottom area on cream background: four benefit rows, each with a small beige circular thin-line icon badge and a serif label: "Breathable", "Moisture-wicking", "Soft and smooth", "Shaping compression". No size table, no measurements, no numbers.""",
    "pocket_closeup": """Layout: smooth-side feature close-up.
Photo fills the canvas: side-profile view from waist to knee, model standing, showing the completely smooth seamless side of the leggings with no pocket.
In the open negative-space area: the headline "Smooth Side Fit" in a large elegant serif font in dark warm brown on two lines, a thin tan divider, then small sans-serif subtext "Clean contour without bulk".""",
    "wearing_guide_3_step": """Layout: wearing guide graphic.
Title across the top: "Wearing Our Butt-Lifting Design" in an elegant serif font in dark warm brown.
Below, three vertical panels of the same model from behind, each with a small serif number (1, 2, 3) in a beige circle and one short sans-serif caption line:
1 "Gently adjust and lift the fit into place."
2 "Position the contour seams along your curves."
3 "Smooth the waistband and legs for a clean finish."
All three panels show the same leggings color and the same model.""",
}

def generation_prompt(job, cfg):
    color_name = job["variant_color"]
    hex_hint = job.get("color_hex") or ""
    if not hex_hint and cfg.get("sample_source_color", True):
        try:
            _, hex_hint = garment_color(Path(job["source_path"]))
        except Exception:
            hex_hint = ""
    job["color_hex"] = hex_hint
    spec = VARIANT_COLOR_SPEC.get(job["variant_slug"])
    if spec:
        # Kit description is authoritative; skip the sampled hex (source crops
        # skew dark and would anchor the model against the spec).
        desc, avoid = spec
        color_line = f"{color_name} — {desc}"
        color_line += ". Do not let the color drift toward: " + ", ".join(avoid)
    else:
        color_line = f"{color_name}" + (f" (approximately {hex_hint})" if hex_hint else "")
    typ = job["assigned_prompt_type"]
    composed = cfg.get("ai_compose_full_graphic", True)
    if not composed:
        comp = COMPOSITION.get(typ, COMPOSITION["front_full_body_product"])
        layout_block = f"Composition:\n{comp}.\n\nOutput exactly one clean, no-text product photograph."
        text_rules = 'No text, no words, no letters, no numbers, no captions, no icons, no callout lines, no size chart, no arrows.'
    else:
        layout_block = COMPOSED_LAYOUT.get(typ, COMPOSED_LAYOUT["front_full_body_product"])
        if typ in ("front_full_body_product", "back_full_body_lifestyle"):
            text_rules = ('THIS IMAGE CONTAINS NO TEXT AT ALL. No words, no letters, no labels, '
                          'no captions, no numbers, no typography of any kind anywhere in the image. '
                          'Pure clean product photography only.')
        else:
            text_rules = ('Render ONLY the exact text specified in the layout above, spelled exactly as given — '
                          'no other words, no extra labels, no invented text, no gibberish lettering. '
                          'Every word must be complete and correctly spelled.')
    return f"""Create one original, premium ecommerce product graphic for the brand Celeste L'Amour. This is a brand-new asset generated from scratch. Do not reproduce, trace, or copy any specific existing photograph; use no reference image.

Subject:
High-waisted, high-support, tummy-control compression athletic leggings worn by a realistic adult woman who is fully dressed in a sports bra and the leggings, with natural anatomy and a flattering, true-to-life fit.

Framing:
Keep all framing modest, tasteful, and strictly product-focused, in the style of a mainstream activewear catalog (such as lululemon or Athleta). No suggestive posing, no sexualized framing.

{layout_block}

Leggings color:
{color_line}. Render the leggings in this exact tone with consistent matte athletic fabric texture, realistic compression, lighting, and shadows. Do not shift the color into another shade or another variant. The same exact color in every photo panel of this graphic.

Side construction:
Smooth, seamless sides. No side pockets. No pocket opening, pocket seam, pocket outline, stitching curve, or pocket-shaped panel anywhere on the garment.

Celeste L'Amour visual system:
- soft warm cream / light beige background
- elegant editorial serif typography in dark warm brown for titles; light sans-serif for small subtext
- thin warm-tan accent lines, small diamond dividers, beige circular thin-line icon badges
- rounded-corner inset photo cards with thin warm borders when the layout calls for insets
- clean premium studio lighting with soft natural shadows
- realistic matte performance fabric, photorealistic skin and anatomy
- refined spacing, generous negative space, polished Shopify PDP composition
- one cohesive portrait graphic

Margins:
Use the full canvas for the composition, with modest breathing room — keep text, badges, and inset cards at least 4% away from every edge, never touching or running off the frame. The left and right background will be extended slightly in post-production, so keep the background simple and continuous at the side edges.

Text rules:
{text_rules}

Negative prompt:
No logos, no watermarks, no brand names on the garment, no "Halara", no "UltraSculpt", no misspelled words, no random extra text, no gibberish characters. No contact sheet, no photo-dump grid, no unrelated multiple images inside one frame. No side pockets, no pocket seams, no pocket outlines. No distorted body, no extra limbs, no warped hands, no warped feet, no blurry or plastic fabric, no unnatural shadows, no color drift.
"""

def build_prompt_text(job, cfg):
    if str(cfg.get("ai_mode", "generate")).lower() == "edit":
        return prompt(job)
    return generation_prompt(job, cfg)

def load_font(size, bold=False):
    names = ["arialbd.ttf", "segoeuib.ttf"] if bold else ["arial.ttf", "segoeui.ttf"]
    for name in names:
        path = Path("C:/Windows/Fonts") / name
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()

def fit_to_box(img, box_w, box_h):
    ratio = min(box_w / img.width, box_h / img.height)
    return img.resize((max(1, round(img.width * ratio)), max(1, round(img.height * ratio))), Image.Resampling.LANCZOS)

def wrap_text(draw, text, font, max_width):
    words = str(text).split()
    lines, line = [], ""
    for word in words:
        trial = word if not line else f"{line} {word}"
        if draw.textbbox((0, 0), trial, font=font)[2] <= max_width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines or [""]

def draw_centered_text(draw, text, y, font, fill, max_width, line_gap=8):
    lines = wrap_text(draw, text, font, max_width)
    for line in lines:
        box = draw.textbbox((0, 0), line, font=font)
        x = (1200 - (box[2] - box[0])) // 2
        draw.text((x, y), line, font=font, fill=fill)
        y += (box[3] - box[1]) + line_gap
    return y

def draw_template_icon(draw, center, kind, color, r=16):
    x, y = center
    if kind == "waist":
        draw.arc((x - r, y - r*0.8, x + r, y + r*0.8), 205, 335, fill=color, width=3)
        draw.arc((x - r, y - r*0.8, x + r, y + r*0.8), 25, 155, fill=color, width=3)
    elif kind == "lift":
        draw.line((x - r, y + r*0.7, x, y - r*0.8, x + r, y + r*0.7), fill=color, width=3)
        draw.line((x, y - r*0.8, x, y + r), fill=color, width=3)
    elif kind == "check":
        draw.line((x - r*0.6, y, x - r*0.1, y + r*0.55, x + r*0.7, y - r*0.6), fill=color, width=3)
    else:
        draw.ellipse((x - r, y - r, x + r, y + r), outline=color, width=3)

def draw_wordmark(draw, text, y, font, fill, tracking=10, W=1200):
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = (W - total) / 2
    for ch, wch in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += wch + tracking

def _split_parts(s):
    return [p.strip() for p in str(s).split("/") if p.strip()]

FEATURE_ICON = {
    "Smooth Waist Support": "waist", "Sculpted Waist Fit": "waist", "Smooth Tummy Support": "waist",
    "No Roll Waistband": "waist", "Waist Sculpt Design": "waist",
    "Natural Lift Fit": "lift", "Natural Lift Design": "lift",
    "Smooth Side Fit": "check", "Seamless Comfort": "check",
}

def render_final_template(clean_path, final_path, job, cfg):
    W, H = cfg.get("final_width", 1200), cfg.get("final_height", 1600)
    bg, band, divider = (247, 243, 237), (250, 247, 242), (226, 217, 206)
    ink, muted, line = (55, 48, 42), (106, 93, 81), (170, 150, 130)
    canvas = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(canvas)
    cleaned = Image.open(clean_path).convert("RGB")

    title_font = load_font(54, bold=True)
    label_font = load_font(34, bold=True)
    sub_font = load_font(30, bold=False)
    mark_font = load_font(23, bold=True)

    heads, subs = _split_parts(job["headline"]), _split_parts(job["subtext"])
    dual = len(heads) >= 2 and len(subs) >= 2 and len(heads) == len(subs)
    bullets = (not dual) and len(subs) >= 3

    def place_product(box):
        x1, y1, x2, y2 = box
        fitted = fit_to_box(cleaned, x2 - x1, y2 - y1)
        canvas.paste(fitted, (x1 + ((x2 - x1) - fitted.width)//2, y1 + ((y2 - y1) - fitted.height)//2))

    def centered(text, y, font, fill, max_w):
        for ln in wrap_text(draw, text, font, max_w):
            w = draw.textlength(ln, font=font)
            draw.text(((W - w)/2, y), ln, font=font, fill=fill)
            box = draw.textbbox((0, 0), ln, font=font)
            y += (box[3] - box[1]) + 8
        return y

    if dual:
        draw.rectangle((0, 0, W, 116), fill=band)
        draw_wordmark(draw, "CELESTE L'AMOUR", 46, mark_font, muted)
        place_product((150, 138, 1050, 1288))
        draw.rectangle((0, 1300, W, H), fill=band)
        draw.line((W//2, 1334, W//2, 1556), fill=divider, width=2)
        for (cx0, cx1), lab, desc in [((0, W//2), heads[0], subs[0]), ((W//2, W), heads[1], subs[1])]:
            cx = (cx0 + cx1)//2
            draw_template_icon(draw, (cx, 1372), FEATURE_ICON.get(lab, "check"), line, r=19)
            y = 1408
            for ln in wrap_text(draw, lab, label_font, (cx1 - cx0) - 70):
                w = draw.textlength(ln, font=label_font); draw.text((cx - w/2, y), ln, font=label_font, fill=ink); y += 44
            y += 2
            for ln in wrap_text(draw, desc, sub_font, (cx1 - cx0) - 80):
                w = draw.textlength(ln, font=sub_font); draw.text((cx - w/2, y), ln, font=sub_font, fill=muted); y += 36
    elif bullets:
        draw.rectangle((0, 0, W, 150), fill=band)
        centered(job["headline"], 48, title_font, ink, 1000)
        draw.line((W//2 - 58, 130, W//2 + 58, 130), fill=line, width=3)
        place_product((180, 178, 1020, 1186))
        draw.rectangle((0, 1206, W, H), fill=band)
        for i, it in enumerate(subs[:6]):
            col, row = i % 2, i // 2
            cxx, yy = 150 + col * 520, 1252 + row * 92
            draw_template_icon(draw, (cxx, yy + 14), "check", line, r=14)
            draw.text((cxx + 36, yy), it, font=sub_font, fill=ink)
    else:
        draw.rectangle((0, 0, W, 150), fill=band)
        draw.rectangle((0, 1422, W, H), fill=band)
        centered(job["headline"], 50, title_font, ink, 1000)
        draw.line((W//2 - 58, 130, W//2 + 58, 130), fill=line, width=3)
        place_product((130, 188, 1070, 1392))
        if subs:
            centered(subs[0], 1446, sub_font, muted, 960)

    final_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(final_path, "PNG", compress_level=1)

# ---------------- Reference-style Pillow templates (carbon reference set) ----------------

REF_INK = (47, 45, 52)
REF_GOLD = (176, 140, 95)
REF_SUB = (85, 82, 90)
REF_CREAM = (240, 228, 218)

def _serif(size):
    p = Path("C:/Windows/Fonts/georgia.ttf")
    return ImageFont.truetype(str(p), size) if p.exists() else ImageFont.load_default()

def _sans(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    p = Path("C:/Windows/Fonts") / name
    return ImageFont.truetype(str(p), size) if p.exists() else ImageFont.load_default()

def _text_lines(draw, lines, x, y, font, fill, gap=8, align="left", box_w=0):
    for ln in lines:
        w = draw.textlength(ln, font=font)
        tx = x if align == "left" else (x + (box_w - w) / 2 if align == "center" else x + box_w - w)
        draw.text((tx, y), ln, font=font, fill=fill)
        bb = draw.textbbox((0, 0), ln, font=font)
        y += (bb[3] - bb[1]) + gap
    return y

def _diamond_rule(draw, x, y, width, center=False):
    draw.line((x, y, x + width, y), fill=REF_GOLD, width=2)
    cx = x + width // 2
    d = 7
    draw.polygon([(cx, y - d), (cx + d, y), (cx, y + d), (cx - d, y)], fill=REF_GOLD)

def _line_icon(draw, cx, cy, kind, color, s=22):
    w = 3
    if kind == "waist":
        draw.arc((cx - s, cy - s + 6, cx - 2, cy + s - 6), 250, 110, fill=color, width=w)
        draw.arc((cx + 2, cy - s + 6, cx + s, cy + s - 6), 70, 290, fill=color, width=w)
        draw.line((cx - s - 6, cy, cx - s + 2, cy), fill=color, width=w)
        draw.line((cx + s - 2, cy, cx + s + 6, cy), fill=color, width=w)
    elif kind == "lift":
        for dx in (-12, 0, 12):
            draw.line((cx + dx, cy + s - 8, cx + dx, cy - s + 10), fill=color, width=w)
            draw.line((cx + dx - 5, cy - s + 16, cx + dx, cy - s + 10, cx + dx + 5, cy - s + 16), fill=color, width=w)
    elif kind == "side":
        draw.arc((cx - s, cy - s, cx + 4, cy + s), 300, 60, fill=color, width=w)
        draw.line((cx + 8, cy - 8, cx + 14, cy, cx + 8, cy + 8), fill=color, width=w)
    elif kind == "feather":
        draw.arc((cx - s, cy - s, cx + s, cy + s + 10), 200, 320, fill=color, width=w)
        draw.arc((cx - s + 6, cy - s + 8, cx + s - 4, cy + s), 210, 310, fill=color, width=w)
    elif kind == "drop":
        draw.arc((cx - 12, cy - 6, cx + 12, cy + 18), 0, 360, fill=color, width=w)
        draw.line((cx, cy - 16, cx - 10, cy + 2), fill=color, width=w)
        draw.line((cx, cy - 16, cx + 10, cy + 2), fill=color, width=w)
    elif kind == "breathe":
        for i, r in enumerate((8, 14, 20)):
            draw.arc((cx - r, cy - r, cx + r, cy + r), 300, 60, fill=color, width=w - (1 if i == 2 else 0))
        draw.line((cx - 14, cy + 14, cx - 4, cy + 4), fill=color, width=w)
    else:  # compress
        for dy in (-10, 0, 10):
            draw.arc((cx - s, cy + dy - 6, cx + s, cy + dy + 6), 200, 340, fill=color, width=w)

def _outline_badge(draw, cx, cy, kind, r=50):
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=REF_GOLD, width=3)
    _line_icon(draw, cx, cy, kind, REF_GOLD)

def _rounded_card(src_img, box, size, radius=26, border=10):
    crop = src_img.crop(box).resize(size, Image.Resampling.LANCZOS)
    card = Image.new("RGB", (size[0] + border * 2, size[1] + border * 2), (255, 255, 255))
    card.paste(crop, (border, border))
    mask = Image.new("L", card.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, card.size[0] - 1, card.size[1] - 1), radius, fill=255)
    return card, mask

# Per-type overlay spec: headline lines, headline px, anchor, subtext lines, badge.
REF_OVERLAY = {
    "front_full_body_product":  (["Smooth", "Tummy Support"], 96, ("left", 70, 560), ["High-rise comfort", "that stays put"], None),
    "waist_closeup_slimming":   (["Sculpted", "Waist Fit"], 100, ("left", 70, 330), ["Smooth support", "without squeezing"], ("waist", 130, 1010)),
    "yoga_no_roll_no_slip":     (["No Roll", "Waistband"], 100, ("left", 70, 290), ["Secure fit", "through every move"], ("waist", 130, 880)),
    "glute_closeup_lift":       (["Natural", "Lift Fit"], 100, ("right", 860, 250), ["Contoured support,", "no squeeze"], ("lift", 1180, 900)),
    "back_full_body_lifestyle": (["Natural", "Lift Fit"], 96, ("left", 70, 580), ["Flattering contour, no squeeze"], None),
    "lifestyle_compression_pose": (["Perfectly", "Balanced", "Comfort &", "Compression"], 88, ("left", 70, 380), ["Supportive stretch designed", "for everyday movement"], None),
    "front_waistband_closeup":  (["Smooth", "Tummy", "Support"], 96, ("left", 70, 210), ["High-rise comfort", "that stays put"], ("waist", 130, 1000)),
    "pocket_closeup":           (["Smooth", "Side Fit"], 100, ("left", 70, 320), ["Clean contour", "without bulk"], ("side", 130, 960)),
}

CALLOUTS_10 = [
    ("waist", "Waist Sculpt Design", ["Smooth, supportive", "tummy control"]),
    ("lift", "Natural Lift Design", ["Contours and enhances", "your shape"]),
    ("side", "Smooth Side Fit", ["Clean contour", "without bulk"]),
    ("feather", "Seamless Comfort", ["Smooth, flattering fit", "for all-day wear"]),
]

SIZE_TABLE = {
    "cols": ["SIZE", "XS", "S", "M", "L", "XL"],
    "rows": [("WAIST (IN)", ["24.5 – 26.5", "26.5 – 28.5", "28.5 – 30.5", "30.5 – 33", "33 – 36"]),
             ("HIP (IN)",   ["34.5 – 36.5", "36.5 – 38.5", "38.5 – 40.5", "40.5 – 43", "43 – 46"])],
}

def _region_content(photo, rect):
    # Fraction of pixels in rect that differ from the background — 0 = clean bg.
    bg = bg_color(photo)
    crop = photo.crop(rect)
    crop.thumbnail((90, 90), Image.Resampling.BILINEAR)
    px = list(crop.getdata())
    return sum(1 for p in px if _color_dist(p, bg) >= 38) / max(1, len(px))

def _best_text_anchor(photo, W, H, block_w, block_h, prefer=("left", 70, 300)):
    # Try the preferred anchor, its horizontal mirror, and high-left/high-right;
    # return the anchor whose text rectangle covers the least photo content.
    side, x, y = prefer
    mirror_x = W - 70 - block_w
    candidates = [(x, y), (mirror_x if side == "left" else 70, y), (70, 56), (mirror_x, 56)]
    scored = []
    for cx, cy in candidates:
        cx = max(40, min(cx, W - block_w - 40))
        cy = max(40, min(cy, H - block_h - 40))
        scored.append((_region_content(photo, (cx, cy, cx + block_w, cy + block_h)), cx, cy))
    scored.sort()
    return scored[0][1], scored[0][2], scored[0][0]

def _hero_on_cream(photo, W, H, model_right, frac=0.58, feather=80):
    # Rebuild the canvas as solid background + the model's half of the photo,
    # feather-blended at the inner edge. Guarantees clean space for text/insets.
    canvas = Image.new("RGB", (W, H), bg_color(photo))
    hw = int(W * frac)
    if model_right:
        crop = photo.crop((W - hw, 0, W, H))
        pos = (W - hw, 0)
    else:
        crop = photo.crop((0, 0, hw, H))
        pos = (0, 0)
    mask = Image.new("L", (hw, H), 255)
    md = ImageDraw.Draw(mask)
    for i in range(feather):
        a = int(255 * i / feather)
        x = i if model_right else hw - 1 - i
        md.line((x, 0, x, H), fill=a)
    canvas.paste(crop, pos, mask)
    return canvas

def render_reference_template(clean_path, final_path, job, cfg):
    W, H = cfg.get("final_width", 1400), cfg.get("final_height", 1624)
    photo = Image.open(clean_path).convert("RGB")
    if photo.size != (W, H):
        photo = photo.resize((W, H), Image.Resampling.LANCZOS)
    typ = job["assigned_prompt_type"]
    canvas = photo.copy()
    draw = ImageDraw.Draw(canvas)

    if typ in REF_OVERLAY:
        lines, px, (side, x, y), sub, badge = REF_OVERLAY[typ]
        words = " ".join(lines).split()
        best = None
        for cand_lines, cand_px in [(lines, px), (lines, int(px * 0.82)),
                                    (words, int(px * 0.82)), (words, int(px * 0.68))]:
            font = _serif(cand_px)
            block_w = max(int(draw.textlength(ln, font=font)) for ln in cand_lines)
            block_w = max(block_w, max(int(draw.textlength(s, font=_sans(40))) for s in sub))
            block_h = len(cand_lines) * (cand_px + 6) + 66 + len(sub) * 50
            ax, ay, cover = _best_text_anchor(photo, W, H, block_w, block_h, (side, x, y))
            if best is None or cover < best[0]:
                best = (cover, cand_lines, cand_px, ax, ay)
            if cover <= 0.07:
                break
        _, lines, px, x, y = best
        y2 = _text_lines(draw, lines, x, y, _serif(px), REF_INK, gap=6)
        _diamond_rule(draw, x, y2 + 18, 210)
        y3 = _text_lines(draw, sub, x, y2 + 48, _sans(40), REF_SUB, gap=8)
        if badge:
            kind, _, _ = badge
            by = min(y3 + 110, H - 120)
            _outline_badge(draw, x + 60, by, kind)

    elif typ == "full_body_composite_feature":
        # Hero half on cream canvas (reference structure) — text/insets can never overlap.
        left_busy = _region_content(photo, (0, int(H * 0.1), int(W * 0.45), int(H * 0.9)))
        right_busy = _region_content(photo, (int(W * 0.55), int(H * 0.1), W, int(H * 0.9)))
        model_right = right_busy >= left_busy
        canvas = _hero_on_cream(photo, W, H, model_right)
        draw = ImageDraw.Draw(canvas)
        tx = 70 if model_right else W - 70 - 660
        cx0, cx1 = (0.52, 0.97) if model_right else (0.03, 0.48)
        y2 = _text_lines(draw, ["Smooth Waist Support /", "Natural Lift Fit"], tx, 64, _serif(68), REF_INK, gap=6)
        _diamond_rule(draw, tx, y2 + 14, 210)
        _text_lines(draw, ["Stay-put comfort, sleek shaping /", "Flattering contour, no squeeze"], tx, y2 + 42, _sans(38), REF_SUB, gap=6)
        feats = [((int(W * (cx0 + 0.03)), int(H * 0.24), int(W * (cx1 - 0.02)), int(H * 0.46)), "waist", "Smooth Waist Support",
                  ["High-rise design hugs your", "waist for all-day confidence."], 430),
                 ((int(W * cx0), int(H * 0.42), int(W * cx1), int(H * 0.68)), "lift", "Natural Lift Fit",
                  ["Contoured seams enhance your", "shape with a flattering, natural lift."], 1010)]
        inset_x = 70 if model_right else W - 70 - 450
        for box, kind, label, desc, cy in feats:
            card, mask = _rounded_card(photo, box, (430, 360))
            canvas.paste(card, (inset_x, cy), mask)
            draw = ImageDraw.Draw(canvas)
            _outline_badge(draw, inset_x + 40, cy + 410, kind, r=38)
            draw.text((inset_x + 100, cy + 386), label, font=_sans(38, bold=True), fill=REF_INK)
            _text_lines(draw, desc, inset_x + 100, cy + 432, _sans(30), REF_SUB, gap=4)

    elif typ == "multi_feature_callout":
        left_busy = _region_content(photo, (0, int(H * 0.1), int(W * 0.45), int(H * 0.9)))
        right_busy = _region_content(photo, (int(W * 0.55), int(H * 0.1), W, int(H * 0.9)))
        canvas = _hero_on_cream(photo, W, H, right_busy >= left_busy)
        draw = ImageDraw.Draw(canvas)
        y2 = _text_lines(draw, ["Multi Feature", "Callouts"], 70, 60, _serif(88), REF_INK, gap=6)
        _diamond_rule(draw, 70, y2 + 16, 210)
        targets = [(int(W * 0.62), int(H * 0.34)), (int(W * 0.65), int(H * 0.47)),
                   (int(W * 0.60), int(H * 0.62)), (int(W * 0.63), int(H * 0.80))]
        y = 470
        for (kind, label, desc), tgt in zip(CALLOUTS_10, targets):
            _outline_badge(draw, 130, y + 40, kind, r=46)
            draw.text((210, y + 6), label, font=_sans(40, bold=True), fill=REF_INK)
            _text_lines(draw, desc, 210, y + 56, _sans(31), REF_SUB, gap=4)
            draw.line((210 + 360, y + 40, tgt[0], tgt[1]), fill=REF_GOLD, width=2)
            draw.ellipse((tgt[0] - 4, tgt[1] - 4, tgt[0] + 4, tgt[1] + 4), fill=REF_GOLD)
            y += 280

    elif typ == "wearing_guide_3_step":
        base = Image.new("RGB", (W, H), bg_color(photo))
        bd = ImageDraw.Draw(base)
        tw = bd.textlength("Wearing Guide", font=_serif(92))
        bd.text(((W - tw) / 2, 52), "Wearing Guide", font=_serif(92), fill=REF_INK)
        _diamond_rule(bd, (W - 240) // 2, 190, 240)
        steps = [("1.", ["Pull up and", "adjust the fit."], (0.16, 0.46)),
                 ("2.", ["Position seams", "naturally."], (0.36, 0.66)),
                 ("3.", ["Smooth waistband", "and legs."], (0.56, 0.92))]
        py = 250
        for num, caption, (t0, t1) in steps:
            box = (int(W * 0.18), int(H * t0), int(W * 0.62), int(H * t1))
            card, mask = _rounded_card(photo, box, (600, 400))
            base.paste(card, (70, py), mask)
            bd = ImageDraw.Draw(base)
            cyc = py + 210
            bd.ellipse((760, cyc - 48, 856, cyc + 48), fill=REF_CREAM)
            nw_ = bd.textlength(num, font=_serif(54))
            bd.text((808 - nw_ / 2, cyc - 36), num, font=_serif(54), fill=(150, 110, 70))
            bd.line((900, cyc - 60, 900, cyc + 60), fill=REF_GOLD, width=2)
            _text_lines(bd, caption, 940, cyc - 44, _sans(40), REF_INK, gap=8)
            py += 450
        canvas = base
        draw = ImageDraw.Draw(canvas)

    elif typ == "size_chart_fabric_benefit":
        # Halara size-chart sources contain colored table graphics that bleed into
        # the garment on edit — use the variant's clean 02 catalog photo instead.
        sib = sorted(Path(clean_path).parent.glob(f"celeste_{job['variant_slug']}_02_*.png"))
        if sib:
            photo = Image.open(sib[0]).convert("RGB")
            if photo.size != (W, H):
                photo = photo.resize((W, H), Image.Resampling.LANCZOS)
        base = Image.new("RGB", (W, H), bg_color(photo))
        bd = ImageDraw.Draw(base)
        # Crop the photo card around the model, whichever side she stands on.
        lb = _region_content(photo, (0, int(H * 0.15), int(W * 0.45), int(H * 0.85)))
        rb = _region_content(photo, (int(W * 0.55), int(H * 0.15), W, int(H * 0.85)))
        if rb >= lb:
            box = (int(W * 0.42), int(H * 0.12), int(W * 0.92), int(H * 0.71))
        else:
            box = (int(W * 0.08), int(H * 0.12), int(W * 0.58), int(H * 0.71))
        card, mask = _rounded_card(photo, box, (560, 660))
        base.paste(card, (60, 70), mask)
        bd = ImageDraw.Draw(base)
        y2 = _text_lines(bd, ["Curve-Hugging", "Sculpt Fabric"], 700, 90, _serif(70), REF_INK, gap=6)
        _diamond_rule(bd, 700, y2 + 14, 210)
        y2 = _text_lines(bd, ["Designed to move with you and", "support you in all the right places."], 700, y2 + 44, _sans(34), REF_SUB, gap=6)
        y = y2 + 30
        for kind, label in [("breathe", "Breathable"), ("drop", "Moisture-wicking"),
                            ("feather", "Soft and smooth"), ("compress", "Shaping compression")]:
            _outline_badge(bd, 740, y + 34, kind, r=38)
            bd.text((810, y + 12), label, font=_sans(38), fill=REF_INK)
            y += 102
        ty = 880
        label = "S I Z E   C H A R T"
        lw = bd.textlength(label, font=_sans(42, bold=True))
        bd.line((90, ty + 22, (W - lw) / 2 - 30, ty + 22), fill=REF_GOLD, width=2)
        bd.line(((W + lw) / 2 + 30, ty + 22, W - 90, ty + 22), fill=REF_GOLD, width=2)
        bd.text(((W - lw) / 2, ty), label, font=_sans(42, bold=True), fill=REF_INK)
        cols, rows = SIZE_TABLE["cols"], SIZE_TABLE["rows"]
        tx0, ty0, cw, rh = 70, ty + 80, (W - 140) // 6, 96
        for ci, col in enumerate(cols):
            bd.rectangle((tx0 + ci * cw, ty0, tx0 + (ci + 1) * cw, ty0 + rh), fill=REF_CREAM if ci else (60, 55, 60))
            t = col
            tw2 = bd.textlength(t, font=_sans(34, bold=True))
            bd.text((tx0 + ci * cw + (cw - tw2) / 2, ty0 + 28), t, font=_sans(34, bold=True),
                    fill=REF_INK if ci else (255, 255, 255))
        for ri, (rl, vals) in enumerate(rows):
            ry = ty0 + rh * (ri + 1)
            for ci in range(6):
                fill = (250, 246, 242) if (ri % 2 == 0) else (243, 236, 229)
                if ci == 0:
                    fill = (60, 55, 60)
                bd.rectangle((tx0 + ci * cw, ry, tx0 + (ci + 1) * cw, ry + rh), fill=fill)
                t = rl if ci == 0 else vals[ci - 1]
                fnt = _sans(30, bold=(ci == 0))
                tw2 = bd.textlength(t, font=fnt)
                bd.text((tx0 + ci * cw + (cw - tw2) / 2, ry + 30), t, font=fnt,
                        fill=(255, 255, 255) if ci == 0 else REF_INK)
        note = "Between sizes? We recommend sizing up for the most comfortable fit."
        nw2 = bd.textlength(note, font=_sans(30))
        bd.text(((W - nw2) / 2, ty0 + rh * 3 + 40), note, font=_sans(30), fill=REF_SUB)
        canvas = base

    final_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(final_path, "PNG", compress_level=1)

def run_ai_edit_job(job, cfg, client, f):
    prompt_path = Path(job["output_prompt_file"])
    if not prompt_path.exists():
        return False, "generated prompt file missing"
    prompt_text = prompt_path.read_text(encoding="utf-8")
    src = Path(job["source_path"])
    if not src.exists():
        return False, "source image missing"

    W, H = cfg.get("final_width", 1200), cfg.get("final_height", 1600)
    model = cfg.get("ai_model", "gpt-image-1")
    api_size = cfg.get("ai_size", "1024x1536")
    retries = max(0, int(cfg.get("max_retries", 2)))
    tmp = Path(job["clean_output_file"]).with_suffix(".api.png")
    clean = Path(job["clean_output_file"])

    ai_mode = str(cfg.get("ai_mode", "generate")).lower()

    def call_image_edit_api():
        # Contract: n=1, exactly one returned image.
        params = {
            "model": model,
            "prompt": prompt_text,
            "n": 1,
            "size": api_size,
        }
        for cfg_key, api_key in [
            ("ai_quality", "quality"),
            ("ai_output_format", "output_format"),
        ]:
            value = cfg.get(cfg_key)
            if value:
                params[api_key] = value
        if ai_mode == "edit":
            # img2img: uploads the source pixels. Only used when ai_mode: edit.
            bg = cfg.get("ai_background")
            if bg:
                params["background"] = bg
            with src.open("rb") as image_file:
                params["image"] = image_file
                return client.images.edit(**params)
        # generate (default): fresh text-to-image, no source pixels uploaded.
        return client.images.generate(**params)

    last_error = ""
    for attempt in range(retries + 1):
        attempt_no = attempt + 1
        try:
            if tmp.exists():
                tmp.unlink()
            if clean.exists():
                clean.unlink()
            result = call_image_edit_api()
            tmp.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_bytes(decode_image_response(result))
            if not tmp.exists():
                raise RuntimeError("generated file missing after API write")

            if cfg.get("ai_compose_full_graphic", True):
                collage, collage_note = False, "collage heuristic skipped (composed graphic mode)"
            else:
                collage, collage_note = likely_collage_grid_contact_sheet(tmp)
            if collage:
                reject_generated_file(tmp, f, job, collage_note, attempt_no)
                tmp.unlink(missing_ok=True)
                last_error = f"attempt {attempt_no}/{retries + 1} rejected: {collage_note}"
                if attempt < retries:
                    time.sleep(2 * attempt_no)
                    continue
                return False, last_error

            if cfg.get("template_style") == "reference":
                # Native-ratio generation (1408x1632) -> trim a few px to exact size.
                cover_crop(tmp, clean, W, H)
            elif cfg.get("ai_compose_full_graphic", True):
                seamless_extend(tmp, clean, W, H)
            else:
                force_3x4_no_crop(tmp, clean, W, H)
            tmp.unlink(missing_ok=True)

            if cfg.get("ai_compose_full_graphic", True):
                collage, collage_note = False, "collage heuristic skipped (composed graphic mode)"
            else:
                collage, collage_note = likely_collage_grid_contact_sheet(clean)
            if collage:
                reject_generated_file(clean, f, job, collage_note, attempt_no)
                clean.unlink(missing_ok=True)
                last_error = f"attempt {attempt_no}/{retries + 1} rejected after 3:4 normalization: {collage_note}"
                if attempt < retries:
                    time.sleep(2 * attempt_no)
                    continue
                return False, last_error

            ok, note = qc(clean, W, H)
            if not ok:
                reject_generated_file(clean, f, job, note, attempt_no)
                clean.unlink(missing_ok=True)
                last_error = f"attempt {attempt_no}/{retries + 1} rejected: {note}"
                if attempt < retries:
                    time.sleep(2 * attempt_no)
                    continue
                return False, last_error

            srcs = 0 if ai_mode != "edit" else 1
            return True, f"{note}; {collage_note}; clean no-text AI {ai_mode} completed with {model}; attempts used {attempt_no}/{retries + 1}; source images submitted {srcs}; generated images accepted 1"
        except Exception as exc:
            last_error = f"attempt {attempt_no}/{retries + 1} failed: {exc}"
            if attempt >= retries and tmp.exists():
                reject_generated_file(tmp, f, job, last_error, attempt_no)
                tmp.unlink(missing_ok=True)
            if attempt < retries:
                time.sleep(2 * attempt_no)
    if ai_mode == "edit" and "moderation_blocked" in last_error:
        # Source pixels keep tripping the safety system — fall back to one fresh
        # text-to-image generation (no source upload), same clean-photo contract.
        try:
            gen_prompt = generation_prompt(job, cfg)
            params = {"model": model, "prompt": gen_prompt, "n": 1, "size": api_size}
            if cfg.get("ai_quality"):
                params["quality"] = cfg["ai_quality"]
            result = client.images.generate(**params)
            tmp.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_bytes(decode_image_response(result))
            if cfg.get("template_style") == "reference":
                cover_crop(tmp, clean, W, H)
            else:
                force_3x4_no_crop(tmp, clean, W, H)
            tmp.unlink(missing_ok=True)
            ok, note = qc(clean, W, H)
            if ok:
                return True, f"{note}; edit blocked by moderation, fell back to fresh generation with {model}; source images submitted 0"
            clean.unlink(missing_ok=True)
            last_error += f"; generate fallback failed QC: {note}"
        except Exception as exc:
            last_error += f"; generate fallback failed: {exc}"
    return False, last_error or "AI edit failed"

def generate_prompts(jobs, cfg):
    for j in jobs:
        p = Path(j["output_prompt_file"])
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(build_prompt_text(j, cfg), encoding="utf-8")
        j["status"] = "prompt_generated"

def qc(path, W=1200, H=1600):
    if not path.exists(): return False, "missing"
    im = Image.open(path)
    if im.size != (W,H): return False, f"wrong dimensions {im.size}"
    return True, f"passed {W}x{H} dimension check"

def publish_template_outputs(job, cfg):
    final = Path(job["final_output_file"])
    clean = Path(job["clean_output_file"])
    W, H = cfg.get("final_width", 1200), cfg.get("final_height", 1600)
    composed = cfg.get("ai_compose_full_graphic", True)
    reference = cfg.get("template_style") == "reference"
    ok, note = qc(clean, W, H)
    if not ok:
        return False, f"clean image failed QC before template render: {note}"
    if reference:
        # Clean photo from AI; typography/icons/insets rendered by code.
        render_reference_template(clean, final, job, cfg)
    elif not composed:
        collage, collage_note = likely_collage_grid_contact_sheet(clean)
        if collage:
            return False, f"clean image rejected before template render: {collage_note}"
        render_final_template(clean, final, job, cfg)
    else:
        # Composed mode: the AI output IS the final graphic (insets/panels are
        # intentional, so the collage heuristic does not apply). Copy as final.
        final.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(clean, final)
    ok, note = qc(final, W, H)
    if not ok:
        return False, f"final template failed QC: {note}"
    if not composed and not reference:
        collage, collage_note = likely_collage_grid_contact_sheet(final)
        if collage:
            return False, f"final template rejected: {collage_note}"
    for key in ["shopify_output_file", "ads_output_file"]:
        dst = Path(job[key])
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(final, dst)
        ok, note = qc(dst, W, H)
        if not ok:
            return False, f"{key} failed approval copy QC: {note}"
    return True, "passed 3:4 dimension check; approved copies written to Shopify and ads folders"

def production(jobs, cfg, f, config_path):
    W,H = cfg.get("final_width",1200), cfg.get("final_height",1600)
    overwrite = cfg.get("overwrite_existing_outputs", False)
    ai_enabled = cfg.get("ai_edit_enabled", True)
    client = None
    if ai_enabled:
        api_key = require_openai_api_key(config_path)
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("Missing dependency: openai. Run pip install -r requirements.txt") from exc
        client = OpenAI(api_key=api_key)
    for j in jobs:
        final = Path(j["final_output_file"])
        clean = Path(j["clean_output_file"])
        if clean.exists() and not overwrite:
            ok,note = publish_template_outputs(j, cfg)
            note += "; rebuilt final layout from existing clean image with Pillow template"
        else:
            if ai_enabled:
                ok,note = run_ai_edit_job(j, cfg, client, f)
                if ok:
                    final_ok, final_note = publish_template_outputs(j, cfg)
                    ok = final_ok
                    note += f"; {final_note}; final layout rendered with Pillow template and approved copy"
            else:
                make_3x4(Path(j["source_path"]), Path(j["clean_output_file"]), W,H)
                ok,note = publish_template_outputs(j, cfg)
                note += "; local clean image rendered with Pillow template and approved copy"
        j["status"] = "approved" if ok else "rejected"
        j["quality_notes"] = note + "; visual review still required for color/pocket/anatomy"
        j["ready_for_shopify"] = "true" if ok else "false"
        j["ready_for_ads"] = "true" if ok else "false"
        j["pocket_removed"] = "requires_visual_review"
        j["color_checked"] = "requires_visual_review"
        if not ok and final.exists():
            rej = f["rejected"] / j["variant_slug"] / final.name
            rej.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(final, rej)
    return jobs

# ---------------- gpt-5.5 vision: classification + QC notes ----------------

def _b64_jpeg(path, max_px=768):
    import io
    img = Image.open(path).convert("RGB")
    img.thumbnail((max_px, max_px))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()

def _llm_client(cfg, config_path):
    from openai import OpenAI
    return OpenAI(api_key=require_openai_api_key(config_path)), cfg.get("llm_model", "gpt-5.5")

TYPE_BY_NAME = {t: (tpl, h, s) for t, tpl, h, s in TYPE_MAP.values()}

def llm_classify(jobs, cfg, config_path):
    client, model = _llm_client(cfg, config_path)
    types = ", ".join(TYPE_BY_NAME.keys())
    for j in jobs:
        try:
            r = client.chat.completions.create(model=model, messages=[{"role": "user", "content": [
                {"type": "text", "text": f"Classify this leggings product image into exactly one of: {types}. Reply with the type name only."},
                {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + _b64_jpeg(j["source_path"])}}]}])
            t = (r.choices[0].message.content or "").strip().lower()
            if t in TYPE_BY_NAME and t != j["assigned_prompt_type"]:
                tpl, h, s = TYPE_BY_NAME[t]
                j.update({"detected_image_type": t, "assigned_prompt_type": t, "assigned_template": tpl,
                          "headline": h, "subtext": s,
                          "quality_notes": f"llm reclassified from number-mapping to {t}"})
            elif t in TYPE_BY_NAME:
                j["detected_image_type"] = t
                j["quality_notes"] = "llm classification agrees with number mapping"
        except Exception as exc:
            j["quality_notes"] = f"llm classify failed: {exc}"

def llm_qc(jobs, cfg, config_path):
    client, model = _llm_client(cfg, config_path)
    for j in jobs:
        final = Path(j["final_output_file"])
        if not final.exists():
            continue
        try:
            hexh = j.get("color_hex") or ""
            src_for_color = Path(j["source_path"])
            if j["assigned_prompt_type"] == "size_chart_fabric_benefit":
                # Chart sources contain colored table graphics; sample the variant's
                # clean catalog source (02) for the true garment tone instead.
                sib = sorted(Path(j["source_folder"]).glob("02.*"))
                if sib:
                    src_for_color, hexh = sib[0], ""
            if not hexh:
                try:
                    _, hexh = garment_color(src_for_color)
                except Exception:
                    pass
            color_ctx = (f"The variant is named '{j['variant_color']}' but variant names are stylized, not literal — "
                         f"the true garment tone is approximately {hexh}." if hexh else
                         f"The variant is named '{j['variant_color']}'.")
            r = client.chat.completions.create(model=model, messages=[{"role": "user", "content": [
                {"type": "text", "text":
                    f"QC this ecommerce graphic for leggings. {color_ctx} Check: 1) leggings color is close to that true tone (do not judge by the variant name alone), 2) no visible side POCKET OPENINGS or pocket flaps (normal construction seams and contour seams are fine), 3) all text complete and correctly spelled, 4) no clipped/cut-off text or elements, 5) natural anatomy, 6) no competitor branding or logos anywhere including shoes. Reply exactly: VERDICT: approved|needs_revision|rejected; NOTES: <one line>"},
                {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + _b64_jpeg(final, 1024)}}]}])
            txt = (r.choices[0].message.content or "").strip()
            verdict = "needs_revision"
            for v in ("approved", "needs_revision", "rejected"):
                if f"VERDICT: {v}" in txt or txt.lower().startswith(v):
                    verdict = v
                    break
            j["status"] = verdict
            j["quality_notes"] = (j.get("quality_notes", "") + "; LLM-QC: " + txt.replace("\n", " "))[:600]
        except Exception as exc:
            j["quality_notes"] = (j.get("quality_notes", "") + f"; LLM-QC failed: {exc}")[:600]

def apply_job_filters(jobs, variant="", limit=0, numbers=""):
    filtered = jobs
    if variant:
        wanted = slugify(variant)
        filtered = [j for j in filtered if j["variant_slug"] == wanted or slugify(j["variant_color"]) == wanted]
    if numbers:
        keep = {f"{int(n):02d}" for n in str(numbers).replace(" ", "").split(",") if n.strip().isdigit()}
        filtered = [j for j in filtered if j["image_number"] in keep]
    if limit and int(limit) > 0:
        filtered = filtered[:int(limit)]
    return filtered

def reports(root, jobs, skipped, f, cfg):
    variants = sorted(set(j["variant_slug"] for j in jobs))
    pre = ["# Preflight Inventory Report","",f"Root: `{root}`",f"Variants found: {len(variants)}",f"Images selected: {len(jobs)}",f"Skipped: {len(skipped)}",""]
    for v in variants: pre.append(f"- {v}: {sum(1 for j in jobs if j['variant_slug']==v)} images")
    if skipped:
        pre += ["","## Skipped"]
        pre += [f"- `{p}` — {r}" for p,r in skipped]
    (f["reports"]/"preflight_inventory_report.md").write_text("\n".join(pre), encoding="utf-8")
    approved = sum(1 for j in jobs if j["status"]=="approved")
    rejected = sum(1 for j in jobs if j["status"]=="rejected")
    summary = ["# Production Summary Report","",f"Final size: {cfg.get('final_width',1200)} x {cfg.get('final_height',1600)}",f"Final aspect ratio: {cfg.get('final_aspect_ratio','3:4')}",f"Total jobs: {len(jobs)}",f"Approved: {approved}",f"Rejected: {rejected}",""]
    summary += ["## Needs Review"] + [f"- {j['variant_slug']} {j['image_number']} — {j['status']}: {j['quality_notes']}" for j in jobs if j["status"]!="approved"]
    (f["reports"]/"production_summary_report.md").write_text("\n".join(summary), encoding="utf-8")
    cards = []
    for j in jobs:
        rel = os.path.relpath(j["shopify_output_file"], f["reports"])
        cards.append(f"<div class='card'><h3>{html.escape(j['variant_slug'])} {j['image_number']}</h3><p>{html.escape(j['status'])}</p><img src='{html.escape(rel)}'></div>")
    page = "<html><head><style>body{font-family:Arial;background:#f5f2ee;padding:24px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}.card{background:white;padding:12px;border-radius:12px}.card img{width:100%;height:auto}</style></head><body><h1>Review Board</h1><p>Review only. Final outputs are individual files.</p><div class='grid'>"+"".join(cards)+"</div></body></html>"
    (f["reports"]/"classification_review_board.html").write_text(page, encoding="utf-8")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--mode", required=True, choices=["preview","prompts","full-production","validate-3x4","classify","qc-vision"])
    ap.add_argument("--variant", default="", help="Optional variant slug/name to process for testing")
    ap.add_argument("--limit", type=int, default=0, help="Optional max jobs to process after variant filtering")
    ap.add_argument("--numbers", default="", help="Optional comma-separated image numbers to process, e.g. 01,05,07")
    args = ap.parse_args()
    cfg = read_config(args.config)
    root = Path(cfg["root_folder"])
    if not root.exists(): raise FileNotFoundError(root)
    f = folders(root)
    jobs, skipped = build_jobs(root, cfg, f)
    variant_filter = args.variant or cfg.get("test_variant", "")
    limit_filter = args.limit or int(cfg.get("test_limit", 0) or 0)
    jobs = apply_job_filters(jobs, variant_filter, limit_filter, args.numbers)
    copy_sources(jobs, f)
    manifest = f["manifest"]/"celeste_variant_image_manifest.csv"
    if args.mode == "classify":
        llm_classify(jobs, cfg, args.config)
    if args.mode == "qc-vision":
        llm_qc(jobs, cfg, args.config)
    if args.mode in ["prompts","full-production"]:
        generate_prompts(jobs, cfg)
    if args.mode == "full-production":
        jobs = production(jobs, cfg, f, args.config)
    if args.mode == "validate-3x4":
        W,H = cfg.get("final_width",1200), cfg.get("final_height",1600)
        for j in jobs:
            ok,note = qc(Path(j["final_output_file"]),W,H)
            j["status"] = "approved" if ok else "rejected"
            j["quality_notes"] = note
    reports(root, jobs, skipped, f, cfg)
    write_csv(jobs, manifest)
    print(f"Mode: {args.mode}")
    print(f"Jobs: {len(jobs)}")
    print(f"Manifest: {manifest}")
    print(f"Reports: {f['reports']}")
    if args.mode == "full-production":
        print(f"Shopify outputs: {f['shopify']}")
        print(f"Ads outputs: {f['ads']}")

if __name__ == "__main__":
    main()
