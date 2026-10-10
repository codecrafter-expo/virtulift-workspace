"""Build a reviewable Foreplay shortlist without credentials or storefront mutations."""
import csv
import hashlib
import html
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGE = 'https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs'
curation = json.loads((ROOT / 'curation.json').read_text(encoding='utf-8'))
source_path = ROOT / 'selected-source-data.json'
if not source_path.exists():
    source_ads = {}
    for path in sorted(ROOT.glob('foreplay-search-*-media.json')):
        for ad in json.loads(path.read_text(encoding='utf-8')):
            source_ads.setdefault(ad['id'], ad)
    fields = ['id', 'ad_id', 'name', 'description', 'headline', 'cta_title', 'cta_type', 'link_url',
              'live', 'started_running', 'running_duration', 'foreplay_url', 'image',
              'local_image', 'image_sha256', 'display_format', 'publisher_platform', 'product_category']
    selected_source = [{k: source_ads[c['id']].get(k) for k in fields} for c in curation]
    source_path.write_text(json.dumps(selected_source, ensure_ascii=False, indent=2), encoding='utf-8')
source_ads = {a['id']: a for a in json.loads(source_path.read_text(encoding='utf-8'))}
selected = []
for rank, c in enumerate(curation, 1):
    a = source_ads[c['id']]
    selected.append(dict(c, rank=rank, brand=a['name'], ad_id=a['ad_id'],
                         days=a['running_duration']['days'], live=a['live'],
                         started_utc=datetime.fromtimestamp(a['started_running']/1000, timezone.utc).date().isoformat(),
                         source_primary=a['description'], source_headline=a['headline'],
                         source_link_description=None, source_cta=a['cta_type'],
                         foreplay_url=a['foreplay_url'], destination=a['link_url'],
                         image_url=a['image'], local_image=a['local_image'].replace('\\','/'),
                         image_sha256=a['image_sha256']))

assert len(selected) == 15
assert len({a['id'] for a in selected}) == 15
assert len({a['image_sha256'] for a in selected}) == 15
assert all(a['days'] >= 60 for a in selected)
assert len({a['brand'] for a in selected}) == 6
for a in selected:
    path = ROOT / a['local_image']
    if path.exists():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == a['image_sha256']
(ROOT / 'shortlist.json').write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding='utf-8')
with (ROOT / 'shortlist.csv').open('w', newline='', encoding='utf-8-sig') as f:
    writer = csv.DictWriter(f, fieldnames=list(selected[0]))
    writer.writeheader()
    writer.writerows(selected)

intro = '''# UltraSculpt — Features & Benefits test run

Prepared 2026-10-10. **15 distinct image ads across 6 brands**, selected for visible feature/benefit treatment and Foreplay-reported runs of **62–509 days**. These are candidates with longevity signals, not verified profitable winners. Spend, CPA, purchases, CTR and ROAS were not available. `live` and run duration are Foreplay's snapshot, not an independent verification of continuous delivery.

The supplied Celeste UltraSculpt pack page is the target for this test. The parent folder keeps the original Just Blessed For More project name; the drafts below use UltraSculpt and the Celeste destination. No ads were generated, uploaded or launched.

Only **2 of the 15** were marked live in the returned snapshot; the other **13 are historical references**. A 60-day minimum was a research filter, not a validated winning threshold. The ranking prioritizes visible format match and transferability to UltraSculpt, with reported duration as supporting evidence. It is not a performance leaderboard.

## What qualifies

The training video's Features / Benefits example at about 18:00 shows a prominent product with several explicit reasons to buy, using labels, arrows or checkmarks. For this test an image must visibly name multiple product features or benefits. A benefit-rich caption alone does not qualify. This format is useful when a new shopper needs a fast explanation of why the product is worth considering.

The set includes core feature ads and clearly marked offer hybrids. These are 15 separate executions, not 15 unrelated format families. Recolored copies of the same layout were excluded. Some brands repeat because their separate layouts were useful; this is not a representative market survey.

## Research and evidence

- Six searches returned 361 records: broad leggings (40), recent-start leggings (100), leggings pockets (60), leggings features (60), leggings stretch (1), and a second page of recent-start leggings (100).
- Visually reviewed 234 within-batch distinct images from batches 02, 03, 04 and 06. This is a review count, not a globally deduplicated universe. Batch 01's old/organic results and the isolated batch 05 result were not used in the shortlist.
- The 15 selections have different source IDs and image SHA-256 hashes. Manual review also removed obvious recolor/template duplicates. Examples: Yeoreo blue/brown versions of the same diagram, repeated cargo collages, and repeated FIERCEPULSE icon templates.
- The API's Features_and_Benefits score was zero even for clear matches. Classification here is based on actual downloaded creative inspection.
- 361 API credits used with the supplied key; the final search reported 9,639 remaining. No paid creative generation was used.
- Foreplay's `description` field contains the **primary ad text**. It is not a separate Meta link description. The selected responses did not provide a usable separate description; that field is marked unavailable throughout. Missing headlines are likewise preserved, not inferred from image text.
- Downloaded reference images are for review. Recreation briefs use fresh target-product imagery and Celeste wording, preserving useful composition and feature structure.

## Target-page feature map

The page was fetched successfully with the required CelesteQAbot User-Agent. This verifies what the HTML states, not independent product performance or rendered checkout offers.

| Page feature | Customer benefit used in drafts | How to show it |
|---|---|---|
| High rise / tummy-control waistband | Supportive fit | Accurate waist close-up |
| Side pockets | Keep everyday essentials close | Real pocket holding an appropriately sized item |
| Four-way stretch | Freedom of movement | Authentic fabric or movement demonstration |
| Soft and sleek fabric | Everyday comfort | Close fabric detail and natural worn pose |
| Breathable / moisture-wicking | Comfort during activity | Short factual label; avoid sweat-proof guarantees |
| Compression for shaping | Shaped, supported fit | Natural fit photo; no body transformation |

The page also states 68% nylon / 32% elastane. Competitor claims about squat-proofness, UPF, sustainability, no front seam, hidden scrunch, cargo pockets, special resistance fabric, thermal lining or medical/weight-loss effects are not established for this product and are not transferred. The page source contains multiple promotional widgets; price, discounts and savings need rendered offer/cart verification before use. This test therefore uses feature-led drafts without prices or promotions.

## First three to recreate

1. **Pomme four-callout hero (#1):** strongest feature match and longest reported run. Start with a front-facing full-body target-product photo and four balanced callouts.
2. **Mooslover pocket/stretch circles (#2):** most concrete demonstration. Show a real pocket and a real stretch detail around one hero.
3. **Pomme close-up stickers (#3):** a visibly different, informal presentation of the same feature set. Use a tight waist/hip crop with small white labels.

To compare layouts, keep destination, audience, offer, placement mix and initially the same primary text/headline constant. The per-reference copy below is an optional second-stage variation, not an instruction to launch 15 simultaneous tests. No budget, duration or success threshold is assumed without the account's economics and baseline. Evaluate purchase CPA/ROAS after adequate delivery; clicks alone do not establish a winner.

Suggested common primary text: **Meet UltraSculpt: a supportive high-rise fit, four-way stretch and side pockets for your everyday essentials. Soft, breathable comfort for workouts, walks and whatever comes next.**

Common headline: **Support, Stretch & Pockets**. Draft link description: **Discover UltraSculpt pocket leggings.** CTA: **Shop Now**.

The three production briefs are in FIRST_TEST_BRIEFS.md. Each card below preserves source copy separately from the proposed Celeste copy.

## Ranked references
'''
intro += '\nTarget: ' + PAGE + '\n\n'
md = [intro, '| # | Brand | Reported days | Foreplay live | Layout |\n|---|---|---:|---|---|']
for a in selected:
    md.append(f"| {a['rank']} | [{a['brand']}]({a['foreplay_url']}) | {a['days']} | {a['live']} | {a['layout']} |")
def val(x):
    return str(x) if x not in (None, '') else 'Not returned by Foreplay'
def quote(x):
    return '\n'.join('> '+line for line in val(x).splitlines())
for a in selected:
    md.append(f"\n## {a['rank']:02d}. {a['brand']} — {a['layout']}\n\n[Open Foreplay]({a['foreplay_url']}) · [Original image]({a['image_url']})\n\n![Reference {a['rank']}]({a['local_image']})\n\n**Evidence:** {a['days']} reported days; live={a['live']}; started {a['started_utc']} UTC; Meta ad ID {a['ad_id']}.\n\n**Classification:** {a['format']}. Target fit: {a['fit']}.\n\n**Visible callouts:** {a['visible']}\n\n**Why it qualifies:** {a['why']}\n\n**Recreation direction:** {a['adapt']}\n\n**Original primary text** (Foreplay `description`):\n\n{quote(a['source_primary'])}\n\n**Original headline:** {val(a['source_headline'])}\n\n**Original link description:** Not returned by Foreplay. **Original CTA:** {val(a['source_cta'])}.\n\n**Celeste draft — image text:** {a['overlay']}\n\n**Celeste draft — primary text:** {a['draft_primary']}\n\n**Celeste draft — headline:** {a['draft_headline']}\n\n**Celeste draft — link description:** {a['draft_description']}\n")
(ROOT / 'REPORT.md').write_text('\n'.join(md), encoding='utf-8')

def esc(x):
    return html.escape(val(x), quote=True)
cards = []
for a in selected:
    cards.append(f'''<article data-brand="{esc(a['brand'])}" data-type="{'hybrid' if 'hybrid' in a['format'] else 'core'}" id="ad-{a['rank']}">
<div class="visual"><a href="{esc(a['image_url'])}" target="_blank" rel="noreferrer"><img src="{esc(a['local_image'])}" onerror="this.onerror=null;this.src='{esc(a['image_url'])}'" alt="{esc(a['brand'])}: {esc(a['layout'])}" loading="lazy"></a></div>
<div class="body"><div class="eyebrow">REFERENCE {a['rank']:02d} · {esc(a['format'])}</div><h2>{esc(a['brand'])}</h2><h3>{esc(a['layout'])}</h3>
<p class="tags"><span>{a['days']} reported days</span><span>Foreplay live: {a['live']}</span><span>Start {a['started_utc']}</span></p>
<p><strong>Visible:</strong> {esc(a['visible'])}</p><p><strong>Why it qualifies:</strong> {esc(a['why'])}</p><p><strong>Recreate:</strong> {esc(a['adapt'])}</p>
<p><a href="{esc(a['foreplay_url'])}" target="_blank" rel="noreferrer">Open in Foreplay ↗</a> · <a href="{esc(a['image_url'])}" target="_blank" rel="noreferrer">Original image ↗</a></p>
<details><summary>Original copy, headline and source details</summary><label>Primary text — original</label><pre>{esc(a['source_primary'])}</pre><label>Headline — original</label><p>{esc(a['source_headline'])}</p><label>Link description — original</label><p>Not returned by Foreplay. No description inferred.</p><p>CTA: {esc(a['source_cta'])} · Meta ad ID: {esc(a['ad_id'])}</p><a href="{esc(a['destination'])}" target="_blank" rel="noreferrer">Original destination ↗</a></details>
<details><summary>Celeste draft copy and overlay</summary><label>Image text</label><p>{esc(a['overlay'])}</p><label>Primary text — draft</label><pre>{esc(a['draft_primary'])}</pre><label>Headline — draft</label><p>{esc(a['draft_headline'])}</p><label>Link description — draft</label><p>{esc(a['draft_description'])}</p></details></div></article>''')
brands=''.join(f'<option>{html.escape(b)}</option>' for b in sorted({a['brand'] for a in selected}))
page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>UltraSculpt | Features & Benefits references</title><style>
:root{font-family:Inter,Arial,sans-serif;color:#182922;background:#f3f2ed}*{box-sizing:border-box}body{margin:0}header,main{max-width:1220px;margin:auto;padding:32px 24px}header{padding-top:60px}h1{font-size:clamp(32px,5vw,56px);line-height:1.05;margin:14px 0 22px;letter-spacing:-2px}p{line-height:1.65}h2{font-size:27px;margin:10px 0}h3{font-size:18px;line-height:1.4;margin:0 0 20px;font-weight:500}.eyebrow{font-size:12px;letter-spacing:1.2px;text-transform:uppercase;color:#517261;font-weight:700}.lede{max-width:900px;font-size:19px}.note{padding:18px 22px;border-left:4px solid #c28d39;background:#fff7e8}.nav{display:flex;gap:16px;flex-wrap:wrap;margin:22px 0}a{color:#17613e;text-underline-offset:3px}.stats{display:flex;gap:12px;flex-wrap:wrap}.stats span,.tags span{background:#e4ece5;padding:8px 12px;border-radius:7px}.filters{display:flex;gap:12px;flex-wrap:wrap;align-items:center;padding:18px 0;position:sticky;top:0;background:#f3f2edf5;z-index:1}select,input{font:inherit;border:1px solid #b8c5bb;border-radius:5px;padding:10px;background:white}article{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.12fr);border:1px solid #d5ddd5;border-radius:12px;overflow:hidden;background:#fff;margin:0 0 28px}.visual{background:#e9e9e5;padding:18px;display:flex;align-items:flex-start;justify-content:center}.visual img{width:100%;height:auto;max-height:720px;object-fit:contain;display:block}.body{padding:26px}.tags{display:flex;gap:6px;flex-wrap:wrap;font-size:12px}.tags span{padding:6px 8px}details{border-top:1px solid #dbe2db;margin-top:16px;padding-top:15px}summary{font-weight:600;cursor:pointer;line-height:1.5}label{display:block;font-weight:700;font-size:13px;margin-top:18px}pre{font:inherit;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere;padding:14px;background:#f4f5f1;border-radius:5px}[hidden]{display:none!important}footer{max-width:1220px;margin:auto;padding:24px;color:#5f6b63}@media(max-width:760px){article{grid-template-columns:1fr}.body{padding:20px}.filters{position:static}header,main{padding:22px 16px}.visual img{max-height:620px}h1{letter-spacing:-1px}}
</style></head><body><header><div class="eyebrow">Celeste L'Amour / UltraSculpt · Research test · 10 October 2026</div><h1>Features shoppers<br>can see. Benefits they can grasp.</h1><p class="lede">15 leggings ads selected from Foreplay, with original creative, source copy and a product-specific adaptation for your UltraSculpt landing page.</p><div class="stats"><span>15 distinct ads</span><span>6 brands</span><span>62–509 reported days</span><span>361 records retrieved</span></div><p class="note"><strong>Longevity signal, not proven profitability.</strong> Foreplay did not provide spend, purchases, CPA, CTR or ROAS. Live status and run days are its reported snapshot. Separate original link descriptions were unavailable.</p><div class="nav"><a href="REPORT.md">Full research report</a><a href="FIRST_TEST_BRIEFS.md">Three first-test briefs</a><a href="shortlist.csv" download>Download CSV</a><a href="shortlist.json">Structured shortlist</a></div><p><strong>Start with #1, #2 and #3:</strong> four-callout hero, pocket/stretch demonstrations, and close-up stickers. Keep the same offer and copy for an initial layout comparison. This is a research package; nothing has been launched.</p><details><summary>Selection rules and target features</summary><p>The training lesson's Features / Benefits format uses a prominent product with explicit labels, arrows, icons or checkmarks. Caption-only benefits, plain product shots, unrelated products and obvious recolors were excluded. Offer hybrids are labelled. Different ads can share a broad layout family.</p><p>Target-page statements support high-rise waist, side pockets, four-way stretch, soft feel, breathable/moisture-wicking fabric and compression for shaping. These are product-page claims, not independent tests. Drafts exclude competitor medical, thermal, squat-proof, sustainability, special-seam and resistance claims. Pricing and promotions were not cart-verified and are omitted.</p><p>The storefront source was fetched using CelesteQAbot. Downloaded reference imagery remains local, with source-image fallback links. The API key is excluded from the report and Git.</p></details></header><main><div class="filters"><label for="brand">Brand</label><select id="brand"><option value="">All brands</option>BRANDS</select><label for="type">Format</label><select id="type"><option value="">Core + hybrids</option><option value="core">Core features / benefits</option><option value="hybrid">Offer hybrids</option></select><span id="count" aria-live="polite">15 references</span></div>CARDS</main><footer>Original copy is preserved for research and clearly separated from Celeste drafts. Use the real UltraSculpt product in production. <a href="https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs">Target landing page ↗</a></footer><script>const b=document.querySelector('#brand'),t=document.querySelector('#type');function filter(){let n=0;document.querySelectorAll('article').forEach(a=>{a.hidden=!!((b.value&&a.dataset.brand!==b.value)||(t.value&&a.dataset.type!==t.value));if(!a.hidden)n++});document.querySelector('#count').textContent=n+' references'}b.addEventListener('change',filter);t.addEventListener('change',filter);</script></body></html>'''
(ROOT/'GALLERY.html').write_text(page.replace('BRANDS',brands).replace('CARDS','\n'.join(cards)),encoding='utf-8')
print('Built 15 references / 6 brands. Missing original headlines:',sum(not a['source_headline'] for a in selected))
print('Live according to Foreplay:',sum(bool(a['live']) for a in selected))
for name in ['selected-source-data.json', 'shortlist.json', 'shortlist.csv', 'REPORT.md', 'GALLERY.html']:
    path = ROOT / name
    path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n').rstrip(b'\n') + b'\n')
