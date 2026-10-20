"""Build the exact V3-only review section and preserve all existing template sections."""
from pathlib import Path
from datetime import datetime
import hashlib
import html
import json
import re

ROOT = Path(__file__).resolve().parent
shortlist = json.loads((ROOT / "evidence/featured-review-shortlist.json").read_text(encoding="utf-8"))
media = json.loads((ROOT / "imagery/shopify-media.json").read_text(encoding="utf-8"))
images = {r["reviewId"]: r for r in media["files"]}
reviews = shortlist["reviews"]
assert len(reviews) == 30 and len({r["reviewId"] for r in reviews}) == 30
assert len({r["photo"]["sha256"] for r in reviews}) == 30
cards = []
for row in reviews:
    image = images[row["reviewId"]]
    assert image["fileStatus"] == "READY"
    assert row["quoteWordCount"] <= 25 and len(row["quote"].split()) <= 25
    assert row["sourceAsins"] == ["B0CKZ4ZWYG"]
    assert row["reviewId"] in row["photo"]["reviewIds"]
    assert hashlib.sha256(Path(row["photo"]["localFile"]).read_bytes()).hexdigest() == row["photo"]["sha256"]
    assert not re.search(r"SINOPHANT|Halara|Celeste|IUGA|GYM PEOPLE", row["quote"], re.I)
    variant = row["variantText"].replace("Fit Type:", "").replace("Size:", " · Size: ").replace("Color:", " · ").strip()
    date_label = re.sub(r"^Reviewed in .+? on ", "", row["dateText"])
    date_iso = datetime.strptime(date_label, "%B %d, %Y").date().isoformat()
    author, quote, variant, date_label = map(html.escape, (row["author"], row["quote"], variant, date_label))
    photo_alt = html.escape(f"Customer photo accompanying {row['author']}'s review")
    src = html.escape(image["image"]["url"])
    source = html.escape(row["sourceUrl"], quote=True)
    caption = html.escape(f"{row['author']} · {variant}", quote=True)
    cards.append(f'''<article class="clx-v3-featured__card" data-featured-review data-review-id="{row["reviewId"]}" data-featured-rank="{row["rank"]}">
  <button class="clx-v3-featured__photo" type="button" data-featured-photo data-full-src="{src}" data-photo-alt="{photo_alt}" data-photo-caption="{caption}" aria-label="Enlarge photo from {author}" aria-haspopup="dialog">
    <img src="{src}&amp;width=560" srcset="{src}&amp;width=360 360w, {src}&amp;width=560 560w, {src}&amp;width=900 900w" sizes="(max-width: 640px) 92vw, (max-width: 990px) 45vw, 360px" width="{image["image"]["width"]}" height="{image["image"]["height"]}" alt="{photo_alt}" loading="lazy" decoding="async">
    <span class="clx-v3-featured__photo-hint">View photo</span>
  </button>
  <div class="clx-v3-featured__body">
    <p class="clx-v3-featured__stars" role="img" aria-label="{row["rating"]} out of 5 stars"><span aria-hidden="true">{"★" * row["rating"]}</span></p>
    <blockquote class="clx-v3-featured__quote">“{quote}”</blockquote>
    <p class="clx-v3-featured__author">{author}</p>
    <time class="clx-v3-featured__date" datetime="{date_iso}">{date_label}</time>
    <p class="clx-v3-featured__variant">{variant}</p>
    <a class="clx-v3-featured__source" href="{source}" target="_blank" rel="noopener noreferrer">Read original review<span class="clx-v3-featured__sr-only"> from {author} (opens in a new tab)</span></a>
  </div>
</article>''')
card_html = "\n".join(cards)
snippet = ROOT / "after/snippets/clx-v3-featured-review-cards.liquid"
snippet.parent.mkdir(parents=True, exist_ok=True)
snippet.write_text(card_html + "\n", encoding="utf-8", newline="\n")
section_path = ROOT / "after/sections/clx-v3-featured-reviews.liquid"
section = section_path.read_text(encoding="utf-8")
section_path.write_text(section, encoding="utf-8", newline="\n")
js_path = ROOT / "after/assets/clx-v3-featured-reviews.js"
js = js_path.read_text(encoding="utf-8")
js_path.write_text(js, encoding="utf-8", newline="\n")
css = (ROOT / "after/assets/clx-v3-featured-reviews.css").read_text(encoding="utf-8")
compiled = section.replace("{{ 'clx-v3-featured-reviews.css' | asset_url | stylesheet_tag }}", "<style>\n" + css + "\n</style>")
compiled = compiled.replace('<script src="{{ \'clx-v3-featured-reviews.js\' | asset_url }}" defer></script>', "")
compiled = compiled.replace("{% render 'clx-v3-featured-review-cards' %}", card_html)
# Inline initialization runs after the section DOM exists.
compiled = compiled.replace("  </section>\n{% endif %}", "  </section>\n<script>\n" + js + "\n</script>\n{% endif %}")
assert "asset_url" not in compiled and "render 'clx-v3-featured" not in compiled
assert "supplier" not in compiled.lower()
json.loads(re.search(r"{% schema %}([\s\S]+?){% endschema %}", compiled).group(1))
deploy = ROOT / "deploy"
(deploy / "sections").mkdir(parents=True, exist_ok=True)
(deploy / "sections/clx-v3-featured-reviews.liquid").write_text(compiled, encoding="utf-8", newline="\n")
template_filename = "templates/product.square-hero-v3.json"
template_text = (ROOT / "before/live" / template_filename).read_text(encoding="utf-8")
template = json.loads(re.sub(r"^\s*/\*[\s\S]*?\*/", "", template_text))
section_id = "clx_v3_featured_reviews"
assert section_id not in template["sections"]
review_id = next(k for k, v in template["sections"].items() if v["type"] == "celeste-product-reviews" and k in template["order"])
template["sections"][section_id] = {
    "type": "clx-v3-featured-reviews",
    "settings": {"heading": "Customer photos & reviews"},
}
template["order"].insert(template["order"].index(review_id), section_id)
(deploy / "templates").mkdir(parents=True, exist_ok=True)
(deploy / template_filename).write_text(json.dumps(template, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
files = [{"filename": f.relative_to(deploy).as_posix(), "bytes": f.stat().st_size,
          "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "md5": hashlib.md5(f.read_bytes()).hexdigest()}
         for f in sorted(deploy.rglob("*")) if f.is_file()]
manifest = {"productId": "8021469331507", "reviewCount": 30, "photoCount": 30, "playableVideoCount": 0,
            "sectionId": section_id, "beforeLegacyReviewSection": review_id, "files": files}
(ROOT / "build-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
patch_text = (ROOT / "template-patch.txt").read_text(encoding="utf-8")
transfer = """<!doctype html><html><head><meta charset="utf-8"><title>V3 review section - editor handoff</title>
<style>body{font:16px system-ui;padding:24px;max-width:1200px;margin:auto}textarea{width:100%;height:360px;font:12px monospace}h1{color:#344b29}</style>
</head><body><h1>V3 review section — editor handoff</h1>
<p>Add the section below, then apply only the minimal template patch. Preserve any newer live-template changes.</p>
<h2>sections/clx-v3-featured-reviews.liquid</h2><textarea readonly aria-label="Featured review section">"""
transfer += html.escape(compiled) + '</textarea><h2>Minimal V3 template patch</h2><pre>'
transfer += html.escape(patch_text) + '</pre></body></html>\n'
(ROOT / "editor-transfer.html").write_text(transfer, encoding="utf-8", newline="\n")
print(json.dumps(manifest, indent=2))
