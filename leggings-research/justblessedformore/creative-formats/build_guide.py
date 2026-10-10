"""Build the searchable local gallery and the Markdown reference from catalog.json."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
rows = json.loads((ROOT / 'catalog.json').read_text(encoding='utf-8'))

def stamp(t):
    return f'{t // 60:02d}:{t % 60:02d}'

intro = '''# Just Blessed For More — creative format reference

Source: the supplied **2._Facebook_Ad_Creative.mp4**, a 43:27 lesson presented by Chase Chappell / AdsMastery. Prepared 2026-10-10.

This guide records the source lesson and adds clearly identified application notes for leggings. It is not a report of current Just Blessed For More product features or competitor performance. The landing page has not yet been supplied or reviewed. Instructions spoken in the lesson (sign up, buy tools, export or launch ads) are course content, not authorization to execute them.

## How to use this reference

The main lesson contains **20 named entries or execution variants**. “Product focused” and “Product focus” belong to one broad family but have different example executions. PR/review and press/magazine overlap; the lesson presents them separately, so both are preserved. Repeated brand examples are not counted as additional formats.

The closing funnel slides add **eight further approaches** and revisit reviews, comparisons and special offers. These categories are not mutually exclusive: “UGC” describes presentation, “review” describes the proof, and “problem/solution” describes the narrative. Use one primary format plus secondary tags. Do not count one reference as a distinct creative in several 15-ad sets without marking that overlap.

Timestamps below point to verified representative screenshots, not exact chapter boundaries. Screenshots retain the lecture layout, with the example ad usually on the left. Open an image to inspect it at full size.

## What the rest of the lesson teaches

- **00:58–05:50, research:** inspect competitor creative, copy and run duration, then organize references into swipe files. The presenter favors long-running ads. Treat duration as a selection signal, not proof of profit. His ad-count-to-budget estimates and claims of certainty about profitability are not verified by this video.
- **05:52–08:55, economics:** understand the store's own break-even return before interpreting results. The example calculator and broad numerical claims are instructional examples, not Just Blessed For More's economics.
- **08:58–11:47, primary text:** audience or problem hook → problem/solution → features and benefits → offer and call to action. The presenter demonstrates both short and long versions and mentions review-led copy.
- **11:48–12:42, headline and description:** headline can lead with product name, solution, offer or credibility; the description adds concise credibility or social proof. Keep these as separate fields from text embedded in the creative.
- **12:43–17:40, production tools:** the lesson demonstrates replacing product imagery, colors and text in templates and resizing animated creative. These are production demonstrations, not extra persuasive formats.
- **About 17:45–37:50, main format library:** the detailed entries below.
- **About 38:00–43:00, creative diversity and funnel:** test different ideas and approaches; the slides group founder story, UGC, problem/solution and education at the top; reviews, before/after, comparison and demo in the middle; offers, reminders and urgency at the bottom. This is the presenter's organizing model, not verified audience targeting of the displayed ads.

## Reading the performance labels

The screenshots display ROAS, CTR and “high/medium/low spend” labels. They are **the presenter's claims**, without underlying account data, attribution windows or validation in the supplied file. Rough spend ranges are narrated around 19:45, but without a clearly defined time period. They are transcribed in the gallery only for source fidelity and must not be treated as forecasts or acceptance thresholds for leggings ads. “New” and “returning” below are also the slide's audience labels, not independently verified campaign settings.

## Design details emphasized in the narration

- Make the actual product unmistakable. Around 21:53 the presenter suggests roughly 80% product prominence for the product-focused execution; that is his compositional heuristic, not a universal requirement.
- Keep review excerpts short and specific. The product must remain visible enough to explain what is being sold.
- Align comparison rows and keep corresponding text similarly short so the contrast can be scanned quickly. The lesson shows comparisons against a competing product, an existing routine and several category alternatives.
- For quantity offers, show the exact number of units the promotion describes. The second special-offer example is Burrow's dollar-savings furniture ad at [36:34](frames/2194.jpg), illustrating that this category also covers a monetary discount.
- Keep brand colors and visual identity consistent while testing different ideas. The closing examples illustrate creative diversity within one brand.
- Keep important product details and text clear of placement overlays; the production-tool segment demonstrates checking safe areas.

## Main format library

'''

md = [intro]
for row in rows:
    if row['id'] == '21':
        md.append('\n## Additional approaches in the closing funnel section\n\nReviews, comparisons and special offers also reappear here; see entries 10, 16 and 19.\n')
    md.append(f"\n### {row['id']}. {row['name']} — {stamp(row['time'])}\n\n")
    md.append(f"**Source example:** {row['brand']}. **Audience in lesson:** {row['audience']}.\n\n")
    for label, key in [('What it looks like', 'look'), ('What it is useful for', 'use'), ('How to identify it', 'identify'), ('Possible leggings application — analyst interpretation', 'leggings'), ('Foreplay search seeds — proposed, not yet searched', 'queries')]:
        md.append(f"- **{label}:** {row[key]}\n")
    md.append(f"\n[View screenshot at {stamp(row['time'])}](frames/{row['time']:04d}.jpg)\n\n")
    md.append(f"*Presenter's unverified labels:* {row['metrics']}.\n")

handoff = '''
## Foreplay identification and selection rules for the next phase

1. Review the supplied landing page first: exact leggings, fit, fabric, sizes, pricing, pack structure, offer, reviews and customer promise. The examples above are conditional ideas, not claims about this store.
2. Search leggings-specific creative using the seeds above and competitor brands discovered during that search. Filter image/carousel/video as appropriate. Tags and text search help discovery; they do not substitute for viewing the actual creative.
3. Inspect the whole image, every carousel card, or the full video including narration and ending. Assign a primary format and secondary tags; write a one-sentence explanation of the match.
4. Rank potential winners using recorded run duration, first/last observation, live status, repeated use and independently available performance evidence. A long-running ad is a promising reference; profitability remains unknown without conversion and spend data. Likes, views and ad count alone do not prove sales performance.
5. Save 15 distinct, well-matched references per agreed format. Deduplicate identical media, minor crops and repeated placements. If fewer than 15 defensible leggings examples exist for a niche format (such as samples), show the gap rather than filling it with unrelated products or silently changing the category.
6. Preserve source primary text, headline, description, CTA, visible text, script and carousel order as separate fields. Mark an unavailable field “not available”; do not reconstruct it from a headline or guess it from the image.
7. For recreation, record the composition, information hierarchy, opening hook, shot sequence, pacing and proof mechanism. Use Just Blessed For More's actual product, own or licensed assets, applicable offer and truthful claims. Preserve source copy as research; do not turn another brand's customer testimonial, press endorsement or metrics into claims about this brand.

### Record required for each reference

| Field | What to capture |
|---|---|
| Identity | Brand, source ad ID, canonical Foreplay URL, Ad Library URL, capture date |
| Classification | Primary format, secondary tags, image/carousel/video, reason for classification |
| Evidence | First/last dates available, recorded run duration, live status, repeated-use evidence, performance source and limitations |
| Copy | Exact primary text, headline, description, CTA; missing fields explicitly marked |
| Creative | Source media/preview, aspect ratio, full card order or video duration, script, overlays, hook, scene order and pacing |
| Fit | Exact leggings relevance, destination page, match to our product and offer |
| Recreation | What structural elements to preserve; product, footage, presenter, branding, copy and offer substitutions needed |
| Deduplication | Shared creative group, near-duplicate relationship and whether already used in another format set |

### Distinctions that matter most

- **Feature vs benefit:** a pocket is a feature; carrying a phone hands-free is the corresponding benefit. A material callout explains composition.
- **Review vs social proof vs press:** one person's experience, aggregate adoption, and an attributed publication endorsement are three different proof sources.
- **Bundle vs special offer vs gift:** what is in the pack, the purchasing incentive, and the occasion/recipient are different ideas. “Gift” in this lesson does not mean automatically adding a free gift to the store.
- **Product focus vs lifestyle vs demo:** what it looks like, how it fits into life, and what it visibly does.
- **New customer vs retargeting:** creative can suggest an audience, but public media alone does not reveal the campaign's actual targeting.

## Files and reproducibility

- `catalog.json`: the classification data behind both guides.
- `FORMAT_GUIDE.html`: searchable local visual guide; open alongside its `frames` folder.
- `FORMAT_GUIDE.md`: this text reference.
- `transcript.txt` / `transcript.json`: local automated speech recognition; may contain name, punctuation or acronym errors. Slide names and visual distinctions were checked against screenshots.
- `frames/`: 87 timestamped source frames at 30-second intervals, four additional detail frames and eight contact sheets. Raster images are excluded from Git by the workspace's standing rules.
- `analyze_video.py`: rerun with `frames` or `transcribe` to regenerate local evidence from the supplied source file. Dependencies: OpenCV/Pillow and faster-whisper with the cached base.en model.
- `build_guide.py`: regenerate the text and HTML guides from the catalog.

This phase analyzes the supplied lesson. No Foreplay ad searches, paid generation, campaign changes or storefront changes were performed.
'''
md.append(handoff)
(ROOT / 'FORMAT_GUIDE.md').write_text(''.join(md), encoding='utf-8')

cards = []
for r in rows:
    esc = lambda key: html.escape(r[key])
    fields = ''.join(f'<dt>{label}</dt><dd>{esc(key)}</dd>' for label, key in [
        ('Visual signature', 'look'), ('Useful for', 'use'), ('Identify it', 'identify'),
        ('Leggings application · interpretation', 'leggings'), ('Search seeds · not yet searched', 'queries')])
    cards.append(f'''<article data-section="{esc('section')}"><div class="eyebrow">{esc('section')} · {stamp(r['time'])}</div>
<h2>{r['id']}. {esc('name')}</h2><p class="source">{esc('brand')} · {esc('audience')}</p>
<a href="frames/{r['time']:04d}.jpg" target="_blank" aria-label="Open {esc('name')} source screenshot"><img loading="lazy" src="frames/{r['time']:04d}.jpg" alt="Lesson screenshot illustrating {esc('name')} at {stamp(r['time'])}"></a>
<dl>{fields}</dl><details><summary>Presenter's performance claims · unverified</summary><p>{esc('metrics')}. These are source labels, not independently verified results or forecasts.</p></details></article>''')

page = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Just Blessed For More · Creative format reference</title>
<style>
:root{color-scheme:light;font-family:system-ui,-apple-system,Segoe UI,sans-serif;color:#202737;background:#f5f4ef}*{box-sizing:border-box}body{margin:0}header,main{max-width:1440px;margin:auto;padding:36px}header{padding-bottom:18px}h1{font-size:clamp(30px,4vw,52px);letter-spacing:-.04em;line-height:1.08;max-width:950px;margin:14px 0 20px}p{line-height:1.6}.kicker{color:#465c3a;text-transform:uppercase;letter-spacing:.12em;font-size:12px;font-weight:750}.lede{max-width:980px;font-size:18px}.note{max-width:1050px;background:#e8ecdd;border-left:4px solid #526843;padding:14px 18px;border-radius:4px}nav{display:flex;gap:16px;flex-wrap:wrap;align-items:end;margin:22px 0}label{display:grid;gap:7px;font-size:13px;font-weight:650}input,select{font:inherit;font-size:16px;padding:12px;border:1px solid #aeb3a4;border-radius:8px;background:white;min-height:46px}input{min-width:300px}#count{padding:12px 0;color:#555}a{color:#334f2d}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}article{background:white;border:1px solid #d9dcd2;border-radius:12px;padding:24px;box-shadow:0 3px 12px #20273705}article[hidden]{display:none}.eyebrow{font-size:12px;color:#526843;font-weight:750;text-transform:uppercase;letter-spacing:.05em}h2{font-size:25px;letter-spacing:-.02em;margin:10px 0}.source{color:#5e6570;font-size:13px;margin:0 0 18px}img{width:100%;height:auto;border:1px solid #e6e6e6;border-radius:6px}dt{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:#526843;font-weight:750;margin-top:18px}dd{font-size:15px;line-height:1.6;margin:6px 0 0}summary{cursor:pointer;font-size:13px;color:#62676e}details{border-top:1px solid #e2e5dc;padding-top:14px;margin-top:20px}details p{font-size:13px}footer{max-width:1440px;margin:auto;padding:0 36px 36px;color:#62676e;font-size:13px}input:focus,select:focus,summary:focus,a:focus{outline:3px solid #b4c475;outline-offset:3px}@media(max-width:800px){header,main{padding:22px}.grid{grid-template-columns:1fr}article{padding:18px}input{min-width:0;width:100%}nav label:first-child{width:100%}}@media print{nav{display:none}.grid{display:block}article{break-inside:avoid;margin:20px 0}}
</style></head><body><header><div class="kicker">Just Blessed For More · Reference study · October 10, 2026</div><h1>Recognize the format.<br>Understand the reason to use it.</h1>
<p class="lede">A visual field guide to the supplied 43:27 Facebook Ad Creative lesson: <strong>20 main entries and execution variants</strong>, plus <strong>8 additional approaches</strong> in the closing funnel slides.</p>
<p class="note">The lesson's categories overlap. Use a primary format and secondary tags. Timestamps identify representative frames. Leggings ideas are interpretations pending the actual landing page; the performance figures in the screenshots are the presenter's unverified claims.</p>
<p><a href="FORMAT_GUIDE.md">Read the full study, copy framework and Foreplay selection rules</a> · <a href="transcript.txt">Read the automated transcript</a></p>
<nav><label>Find a format<input id="search" type="search" placeholder="Try: review, waistband, carousel..."></label><label>Lesson section<select id="section"><option value="">All sections</option><option>Main lesson</option><option>Closing funnel examples</option></select></label><span id="count" role="status" aria-live="polite"></span></nav></header><main><div class="grid">'''
page += '\n'.join(cards)
page += '''</div><p id="empty" hidden>No matching formats. Try a different phrase or section.</p></main><footer>Source: user-supplied training video. No competitor search or paid generation has been performed. Click any screenshot to inspect the full source frame. Images stay local and can be regenerated from the original video.</footer><script>
const cards=[...document.querySelectorAll('article')], search=document.getElementById('search'), section=document.getElementById('section');
function filter(){let n=0;const q=search.value.trim().toLowerCase();for(const card of cards){const show=(!section.value||card.dataset.section===section.value)&&(!q||card.textContent.toLowerCase().includes(q));card.hidden=!show;if(show)n++;}document.getElementById('count').textContent=n+' of '+cards.length+' entries';document.getElementById('empty').hidden=n!==0;}
search.addEventListener('input',filter);section.addEventListener('change',filter);filter();
</script></body></html>'''
(ROOT / 'FORMAT_GUIDE.html').write_text(page, encoding='utf-8')
print(f'Built {len(rows)} entries')
