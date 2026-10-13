"""Build an offline review gallery without research API calls or source mutation."""
import csv
import hashlib
import html
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OFFER = 'Buy 1, Get 1 Free — 2 pairs $49.95 — free shipping.'
LANDING = 'https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo'
HERO_COPY = {
 'hero-01': ('Everyday pocket leggings, designed to look as good as they feel.', 'Leggings for Anything'),
 'hero-02': ('Train in comfort with UltraSculpt Pocket Leggings. A supportive high-rise waist and practical side pockets move with you through your day.\n\nFeaturing:\n☁️ High-rise waistband\n☁️ Side pockets for essentials\n☁️ Fitted, non-flared legs\n\nShop UltraSculpt 🛍️', 'UltraSculpt Pocket Leggings'),
 'hero-03': ('UltraSculpt is here! These soft pocket leggings pair a supportive high-rise fit with everyday comfort 🤩', 'Meet UltraSculpt Pocket Leggings'),
 'hero-04': ('Looking for an amazing outfit? Check out these UltraSculpt pocket leggings!', 'ULTRASCULPT LEGGINGS'),
 'hero-05': ('😍 Offerta speciale 😍 Leggings sportivi UltraSculpt con tasche\n🚚 Spedizione gratuita\nCompra 1, ricevi 1 gratis: 2 paia a $49.95.', 'Leggings sportivi UltraSculpt con tasche'),
 'hero-06': ('UltraSculpt Pocket Leggings', 'Pocket Leggings — Celeste L’Amour'),
 'hero-07': ('MEET ULTRASCULPT ✨\n\nYour everyday pocket leggings are here.\n\n〰️ Soft feel\n〰️ Supportive high-rise fit\n〰️ Side pockets\n〰️ Comfortable waistband', 'MEET YOUR EVERYDAY POCKET LEGGINGS ✨'),
 'hero-08': ('UltraSculpt Pocket Leggings\n'+OFFER+'\n✅ 6 colors to match your mood\n✅ High-waist, fitted legs\n✅ Side pockets for essentials\n👉 Find your pair! 🛒', 'Buy 1, Get 1 Free'),
 'hero-09': ('UltraSculpt Pocket Leggings ❤\n'+OFFER+'\nHigh-rise waistband ✅\nSide pockets ✅\nEveryday comfort ✅\nFor workouts, walks and everyday plans. #OOTD #Leggings', '2 pairs $49.95 · Free shipping'),
 'hero-10': ('The pocket leggings you’ll want to come back to.', 'Shop Leggings'),
 'hero-11': ('Designed for everyday comfort, a supportive high-rise waistband and side pockets for your essentials. Shop UltraSculpt pocket leggings.', 'Your Everyday Pocket Leggings'),
 'hero-12': ('Meet your everyday pocket leggings.\nComfort for workouts, walks and everything in between.\n✔️ SUPPORTIVE HIGH-RISE WAIST\n✔️ SIDE POCKETS\n✔️ COMFORTABLE FIT\n\nShop Celeste L’Amour.', 'UltraSculpt Pocket Leggings'),
 'hero-13': ('A legging with side pockets for your essentials and a supportive high-rise fit for everyday plans.', 'INTRODUCING ULTRASCULPT POCKET LEGGINGS'),
 'hero-14': ('UltraSculpt Pocket Leggings: a refresh for your everyday wardrobe.\n\nNew to Celeste L’Amour? Meet the details:\n✔ High-rise waistband\n✔ Side pockets\n✔ Soft feel', 'Pocket Leggings, Anyone?'),
 'hero-15': ('Buy 1, Get 1 Free — 2 pairs $49.95, with free shipping.\nMake room in your wardrobe for UltraSculpt pocket leggings.', 'Meet Your Everyday Pocket Leggings'),
}
ISSUES = {
 'hero-03': ('blocked', 'No output. Image tool rejected this reference repeatedly in the prior session.'),
 'hero-05': ('blocked', 'No output. Image tool rejected this reference repeatedly in the prior session.'),
 'hero-11': ('needs-correction', 'Regular waistband and original body shape could not both be matched reliably. Latest draft is retained for comparison, not approved.'),
 'hero-14': ('needs-correction', 'Generated draft changed the original floral top to white. Two attempts to restore it were rejected by the image tool.'),
 'fb-13': ('needs-review', 'Label corrected to FITTED LEGGINGS, but the central floating pair still has a wider ankle opening than the product reference. Needs a closer silhouette correction.'),
}

def escaped(value):
    return html.escape('Not supplied by source' if value is None else str(value))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def adapt(job):
    key = job['key']
    if key in HERO_COPY:
        primary, headline = HERO_COPY[key]
    else:
        primary = job['prior_adapted_primary']
        headline = job['prior_adapted_headline']
        for old in ['20% off with code FALLSALE.', 'Get 20% off (code:FALLSALE)', '20% OFF — CODE: FALLSALE', '20% OFF💥[ CODE:FALLSALE ]']:
            primary = primary.replace(old, OFFER)
            headline = headline.replace(old, 'Buy 1, Get 1 Free')
        primary = primary.replace('10+ colors', '6 colors').replace('5+ colors', '6 colors')
    if key != 'hero-05' and '$49.95' not in primary:
        primary += '\n\n' + OFFER
    assert 'FALLSALE' not in primary + headline
    return {'primary': primary, 'headline': headline, 'description': '2 pairs $49.95 · Free shipping', 'destination': LANDING}

def main():
    jobs = json.loads((ROOT/'jobs.json').read_text(encoding='utf-8'))
    rows = []
    for job in jobs:
        original, output = ROOT/job['original'], ROOT/job['output']
        assert original.exists(), original
        state, note = ISSUES.get(job['key'], ('generated', 'Generated draft. Review original and recreation side by side.'))
        if not output.exists() and state != 'blocked':
            state, note = 'missing', 'Generation output is missing.'
        rows.append({
            'key': job['key'], 'category': job['category'], 'brand': job['brand'],
            'color': job['color'], 'status': state, 'note': note,
            'original': job['original'], 'output': job['output'] if output.exists() else None,
            'original_sha256': sha(original), 'output_sha256': sha(output) if output.exists() else None,
            'original_copy': { 'primary': job['original_primary'], 'headline': job['original_headline'], 'description': job['original_description'] },
            'adapted_copy': adapt(job), 'source': job['source'],
        })
    (ROOT/'review-manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    with (ROOT/'ad-copy.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['key','format','reference_brand','status','original_primary','original_headline','original_description','adapted_primary','adapted_headline','adapted_description','destination'])
        for r in rows:
            o,a=r['original_copy'],r['adapted_copy']
            w.writerow([r['key'],r['category'],r['brand'],r['status'],o['primary'],o['headline'],o['description'],a['primary'],a['headline'],a['description'],a['destination']])
    cards=[]
    for r in rows:
        original=f'<a href="{r["original"]}" target="_blank"><img loading="lazy" src="{r["original"]}" alt="Original {r["key"]}"></a>'
        output=f'<a href="{r["output"]}" target="_blank"><img loading="lazy" src="{r["output"]}" alt="Celeste recreation {r["key"]}"></a>' if r['output'] else '<div class="missing">Generation blocked · no output</div>'
        copy=''.join(f'<div><h4>{label}</h4><p><b>Primary</b></p><pre>{escaped(c["primary"])}</pre><p><b>Headline</b></p><pre>{escaped(c["headline"])}</pre><p><b>Description</b></p><pre>{escaped(c["description"])}</pre></div>' for label,c in [('Original copy — archived',r['original_copy']),('Celeste copy — BOGO draft',r['adapted_copy'])])
        url=r['source'].get('foreplay_url') or r['source'].get('url')
        source_link=f'<a href="{escaped(url)}" target="_blank" rel="noreferrer">Source reference</a>' if url else ''
        cards.append(f'<article id="{r["key"]}" data-search="{escaped(r["key"]+" "+r["brand"]+" "+r["category"]).lower()}" data-status="{r["status"]}"><h2>{r["key"]} · {escaped(r["brand"])}</h2><p class="tag {r["status"]}">{escaped(r["status"])} · {escaped(r["note"])}</p><div class="pair"><div><h3>Original reference</h3>{original}</div><div><h3>Celeste recreation · {escaped(r["color"])}</h3>{output}</div></div><details><summary>Original and adapted copy</summary><div class="pair copy">{copy}</div>{source_link}</details></article>')
    counts=Counter(r['status'] for r in rows)
    available=sum(bool(r['output']) for r in rows)
    doc='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Celeste · Offer refresh review</title><style>
    *{box-sizing:border-box}body{margin:0;background:#f6f3ef;color:#252321;font:16px/1.55 system-ui,sans-serif}header,main{max-width:1280px;margin:auto;padding:28px}header{padding-bottom:0}h1{font-size:36px;margin:10px 0}h2{font-size:23px}h3{font-size:15px}a{color:#6f284a}article{background:white;border:1px solid #ded7d0;border-radius:12px;margin:24px 0;padding:22px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:22px}.pair img{width:100%;height:600px;object-fit:contain;background:#f5f5f5}.tag{font-size:14px;background:#f1ede8;padding:10px;border-radius:6px}.blocked,.needs-correction,.needs-review{background:#fff0d9}.missing{height:600px;display:grid;place-items:center;background:#fff0d9}pre{white-space:pre-wrap;font:15px/1.5 system-ui}.controls{position:sticky;top:0;background:#f6f3efee;padding:12px 0;z-index:2;display:flex;gap:12px;flex-wrap:wrap}input,select{font:inherit;padding:10px;border:1px solid #b9b1aa;border-radius:6px}input{flex:1;min-width:200px}summary{cursor:pointer;padding:15px 0;font-weight:600}.small{font-size:14px;color:#655c55}.hidden{display:none}@media(max-width:700px){header,main{padding:16px}.pair{grid-template-columns:1fr}.pair img,.missing{height:auto;max-height:640px;min-height:160px}h1{font-size:28px}}
    </style><header><p>CELESTE L’AMOUR · OCTOBER 13, 2026</p><h1>Originals & BOGO recreations</h1>'''
    doc+=f'<p><b>{available} of 30 images saved.</b> 15 features-and-benefits images; 13 product-hero images. Two generations blocked; three saved drafts have review flags.</p><p>{escaped(OFFER)}</p><p class="small">Reference offer and colors use the saved October 13 preview capture. These are AI-generated drafts, not published ads. Longevity is a research proxy; sales and ROAS were not verified. The inherited features-and-benefits set repeats brands; the 15 hero references represent 15 different brands. Originals and original copy are unchanged.</p><p><a href="ad-copy.csv">Download copy CSV</a> · <a href="review-manifest.json">Status and source manifest</a> · <a href="OFFER.md">Saved offer evidence</a></p><div class="controls"><input id="search" type="search" placeholder="Find a brand, format, or ad number" aria-label="Search ads"><select id="status" aria-label="Filter status"><option value="">All statuses</option><option value="flagged">Needs attention</option><option value="generated">Generated drafts</option><option value="blocked">Blocked</option></select></div></header><main>'+''.join(cards)+'</main>'
    doc+='''<script>function filter(){const q=document.getElementById('search').value.toLowerCase(),s=document.getElementById('status').value;document.querySelectorAll('article').forEach(a=>a.classList.toggle('hidden',!a.dataset.search.includes(q)||(s==='flagged'?a.dataset.status==='generated':s&&a.dataset.status!==s)))}document.getElementById('search').addEventListener('input',filter);document.getElementById('status').addEventListener('change',filter);</script></html>'''
    (ROOT/'GALLERY.html').write_text(doc,encoding='utf-8')
    status=f'''# Offer refresh checkpoint — October 13, 2026

28 of 30 image outputs are present: 15 features-and-benefits and 13 hero images.
Generated with the built-in image_gen tool. Prompt set: jobs.json and generation-records/*.json.
All 30 original images and original copy are preserved. Adapted copy is separate in ad-copy.csv and review-manifest.json.
No research API calls were needed during this continuation. No ads or storefront changes were published.

## Outstanding
- hero-03 (Ryderwear) and hero-05 (FunAvocado): no image; repeated image-tool safety rejection in the previous chat. Reference replacement or another user-authorized production path is needed.
- hero-14 (FIERCEPULSE): draft top differs from original; two correction attempts were rejected in this chat.
- hero-11 (BLANQI): regular waistband and original body shape are not both reliably reproduced; do not mark approved.
- fb-13: central floating leg silhouette still needs a narrower ankle opening.
- The inherited 15 features-and-benefits references contain repeated brands. The latest request specified regenerating that existing gallery, so its sources were preserved. Hero references are 15 distinct brands.
- Earlier social-proof research remains incomplete (not part of this 30-image offer-refresh generation set).

## Validation
- Originals, copy, output hashes and per-item status recorded in review-manifest.json.
- Local gallery uses local assets and provides brand/format/status filtering. Static integrity checks passed; rendered browser QA was not performed because the in-app browser policy blocked the file URL.
- Old offers, codes, competitor testimonials, maternity-specific and medical-work claims were removed from adapted copy; original fields remain unchanged.
- Image QA checked saved outputs, offer text, product colors and silhouettes; remaining issues are explicit above.

The repository intentionally ignores image binaries. Git backup covers the review gallery, copy, prompts, generation records and manifests; deliverable PNGs and source JPGs remain in this local folder.
'''
    (ROOT/'STATUS.md').write_text(status,encoding='utf-8')
    print(json.dumps({'planned':len(rows),'outputs':available,'statuses':dict(counts),'hero_unique_brands':len({r['brand'] for r in rows if r['key'].startswith('hero')})}))

if __name__ == '__main__':
    main()
