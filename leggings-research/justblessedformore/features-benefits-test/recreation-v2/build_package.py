from pathlib import Path
import json, re, html, shutil, zipfile, hashlib
from PIL import Image
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
rows=json.loads((BASE/'shortlist.json').read_text(encoding='utf-8'))
out=ROOT/'images'; out.mkdir(exist_ok=True)
gen=Path(r'C:\Users\keita\.codex\generated_images\01a12805-a542-71b0-9fca-68fc257e1a8c')
files=['8dce81f0-6e93-4550-8d4d-f009f6a58588','1e54dca3-07f1-463f-8f92-b284b5eec472','fec5d679-b038-475f-ab7b-c355b925802e','8d011059-38b8-482c-9f97-a4041f142f20','7074393e-f782-4487-9791-0d152ac13464','415f5d17-49fb-4544-9a5a-9dfd565ec9b1','ca0b7274-8046-41a0-a675-ec51f1808690','3c187f64-7dc2-4a2d-934f-6f74b57805c6','9189e1d5-3cec-40a7-a65f-9c57922512bf']
offer='20% off with code FALLSALE.'
primary=[
"Your favourite UltraSculpt leggings just got a glow-up.\n✅ Smoother.\n✅ Supportive fit.\n✅ All-day comfort",
None,
"Breathable fabric🙌",
"Unleash your inner fierceness with our UltraSculpt leggings and leave a lasting impression with every step. 🐍🖤\n\n🧈 Buttery-soft feel\n🏋️‍♀️ Perfect for workouts",
"🤚Wait… leggings that actually move with you when you walk? Sounds simple, but that’s how the comfort begins.",
"Sweat in style with our UltraSculpt High-Rise Pocket Leggings 😍! \nPerformance-driven comfort for your active lifestyle. Get 20% off (code:FALLSALE)🎁 #leggingsforfitness",
None,None,
"High quality and affordable Leggings!!😍\n20% OFF — CODE: FALLSALE\n✅High-rise waistband\n✅Soft stretch fabric\n✅Side pockets\n✅4-way stretch\n✅Ultra-soft, sweat-wicking feel\n#Sport #Workout #OOTD",
"UltraSculpt High-Rise Pocket Leggings\n20% OFF — CODE: FALLSALE\n✅ 10+ colors to match every mood\n✅ High-waist non-flared leg\n✅ Ultra-soft, sweat-wicking feel\n👉 𝗦𝗻𝗮𝗴 𝘆𝗼𝘂𝗿𝘀 𝗻𝗼𝘄!  🛒",
"🛍️𝐄𝐥𝐞𝐯𝐚𝐭𝐞 𝐘𝐨𝐮𝐫 𝐒𝐭𝐲𝐥𝐞 𝐍𝐨𝐰!\n20% OFF — CODE: FALLSALE\n✅ 5+ colors to match every mood\n✅ Available in colors and lengths\n✅ Side pockets and stretch fabric\n👉 𝗦𝗻𝗮𝗴 𝘆𝗼𝘂𝗿𝘀 𝗻𝗼𝘄!  🛒",
"💥Trendy high-rise UltraSculpt Leggings😍\n🎁20% OFF💥[ CODE:FALLSALE ]\n✅High-rise waistband, side pockets\n✅Two length options\n✅Four-way stretch\n✅Moisture-wicking, breathable\n✅Butter-soft, skin-friendly\n✅Fitted, non-flared legs\n🌟Perfect for yoga, workouts, or everyday ease\n#sport #health #gym #Discount",
"😍𝐒𝐭𝐲𝐥𝐢𝐬𝐡 UltraSculpt Pocket Leggings💪\n💥20% OFF — CODE: FALLSALE\n✅Soft stretch fabric, side pockets\n✅High-rise waistband\n✅4-way stretch\n✅High waist support\n✅Moisture-wicking, breathable\n🌟Perfect for yoga, workouts, or everyday ease\n#sport #health #gym #Discount",
None,None]
heads=['Soft fabric. Supportive fit. Your UltraSculpt pocket leggings.','20% OFF — CODE: FALLSALE','UltraSculpt Pocket Leggings','20% OFF — CODE: FALLSALE','I Wear My COMFORT.','High-Rise Pocket Design','20% OFF — CODE: FALLSALE','UltraSculpt Pocket Leggings','💥20% OFF — CODE: FALLSALE','20% OFF — CODE: FALLSALE',None,'💥20% OFF — CODE: FALLSALE','💥20% OFF — CODE: FALLSALE','Elevate your workout wardrobe! 🙈','20% OFF — CODE: FALLSALE']
extras=[
"Keep four callouts verbatim, centered model, dotted rules, sweater and shoes. Remove riding logos/grip panels; replace only leggings with black UltraSculpt.",
"Keep lifted-knee pose and two detail circles. Labels exactly Functional Pockets and Elastic Fabric. Actual taupe non-flared product.",
"Keep four sticker positions and close crop. Super stretchy, High waist, Soft sculpting retained. Ventilated fabric becomes Breathable fabric. Actual gray-purple smooth fabric; remove medallion.",
"Keep mint-blue background and labels. HIGH-WAISTED and FOUR-WAY STRETCH unchanged; SQUAT-PROOF becomes SIDE POCKETS; SUSTAINABLY HANDMADE becomes SOFT AND BREATHABLE. Black plain leggings.",
"Keep CONFIDENCE, LINES UP. and layout. WAIST WRAP becomes HIGH-RISE WAIST; BODY-SCULPT LINES becomes SHAPING SUPPORT. Plain Night's Purple garment; decorative lines stay outside garment.",
"Replace MOOSLOVER with CELESTE L’AMOUR. Keep sentence. Plain black leggings with open-top SIDE pockets, no rear flap pockets or scrunch. Right inset shows actual side pocket.",
"Keep both models, bras, poses and pink background. Plain black leggings. Five check bars: High-waisted; Buttery soft; 4-way stretch; Moisture-wicking; Side pockets.",
"Keep pink-yellow background, model and icon positions. Black leggings. Labels: 4-way stretch fabric; Moisture-wicking fabric; Side pockets; High-rise; Soft and sleek.",
"Keep five-panel layout. Navy fitted leggings. Title ULTRASCULPT LEGGINGS WITH POCKETS. Offer 20% OFF CODE: FALLSALE. Tiles SIDE POCKETS; FOUR-WAY STRETCH; HIGH-WAISTED; SOFT, SHAPING FABRIC."]
master="Edit reference image 1 with maximum fidelity. Preserve composition, body type and natural proportions, model pose, identity, other clothing, background, light, typography and panel positions. Reference image 2 is only the actual UltraSculpt product/color reference. Replace every legging view with smooth matte stretch fabric, wide flat high-rise waistband, curved seam below waistband, curved open-top outer thigh pockets, fitted NON-FLARED ankle legs. No slimming, enlargement, cargo flaps, scrunch, riding grip panels, leather or resistance bands. Only replace brand, product, offer and unsupported feature text as specified. Do not invent reviews or performance claims. "
def clean(s): return html.unescape(re.sub(r'<br\s*/?>','\n',s or ''))
records=[]; sections=[]
for i,r in enumerate(rows):
 n=i+1
 if n==5:
  meta=json.loads((ROOT/'generation-05-lines.json').read_text())
  src=Path(re.search(r'as (C:\\.*?\.png) by default',meta['output_hint']).group(1))
  prompt=meta['prompt']; prompt_kind='Saved revision prompt: user requested contour graphics directly on waistband and both legs.'
 elif n<=9:
  src=gen/('exec-'+files[i]+'.png')
  prompt=master+extras[i]
  prompt_kind='Reusable reconstruction of the edit brief; not a verbatim generation log.'
 else:
  meta=json.loads((ROOT/('generation-11-final.json' if n==11 else f'generation-{n}.json')).read_text())
  src=Path(re.search(r'as (C:\\.*?\.png) by default',meta['output_hint']).group(1))
  prompt=meta['prompt']; prompt_kind='Saved generation prompt.'
  if n==11: prompt=json.loads((ROOT/'generation-11.json').read_text())['prompt']+'\n\nFinal correction:\n'+prompt
 dst=out/f'{n:02d}-ultrasculpt.png'; shutil.copy2(src,dst)
 with Image.open(dst) as im: dims=list(im.size); im.verify()
 p=primary[i]
 if p is None:
  p=clean(r['source_primary'])
  p=p.replace('Simple Seamed Flared Leg Yoga Legging','UltraSculpt High-Rise Pocket Leggings').replace('Happy Birthday leggings','UltraSculpt leggings').replace('Cartoonized Leggings','UltraSculpt Leggings')
 if 'FALLSALE' not in p: p+='\n\n'+offer
 headline=heads[i] or clean(r['source_headline'])
 note='Source wording retained where compatible; product names, offer and unsupported claims replaced or removed. Missing original descriptions remain unavailable.'
 if n==5: note+=' Resistance/calorie-burn premise required a comfort rewrite.'
 if n==10: note+=' Middle inset changed to side-pocket demonstration after image-tool rejection.'
 rec={'rank':n,'brand':r['brand'],'source_id':r['id'],'foreplay_url':r['foreplay_url'],'days_observed':r['days'],'winner_evidence':'Longevity proxy only; no verified spend, ROAS, CPA or sales.','image':str(dst.relative_to(ROOT)).replace('\\','/'),'dimensions':dims,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'source_primary_raw':r['source_primary'],'source_headline_raw':r['source_headline'],'source_description_raw':r['source_link_description'],'adapted_primary':p,'adapted_headline':headline,'adapted_description':offer,'description_note':'New offer line, not a recovered competitor description.','prompt':prompt,'prompt_note':prompt_kind,'change_note':note}
 records.append(rec)
 e=html.escape
 sections.append(f"""<article id="ad-{n}"><h2>{n:02d} · {e(r['brand'])} · {e(r['layout'])}</h2><div class="pair"><figure><figcaption>Original reference</figcaption><img loading="lazy" src="../{r['local_image']}"></figure><figure><figcaption>UltraSculpt edit · <a download href="{rec['image']}">Download PNG</a></figcaption><img loading="lazy" src="{rec['image']}"></figure></div><p>{e(note)}</p><div class="pair"><section><h3>Original copy</h3><pre>{e(clean(r['source_primary']))}</pre><b>Headline</b><pre>{e(clean(r['source_headline']) or 'Not supplied')}</pre><b>Description</b><p>{e(clean(r['source_link_description']) or 'Not supplied by source')}</p></section><section><h3>Product + offer adaptation</h3><button onclick="navigator.clipboard.writeText(this.nextElementSibling.innerText)">Copy primary text</button><pre>{e(p)}</pre><b>Headline</b><pre>{e(headline)}</pre><b>Description — new offer line</b><pre>{e(offer)}</pre></section></div><details><summary>Edit prompt</summary><p>{e(prompt_kind)}</p><pre>{e(prompt)}</pre></details><p><a href="{r['foreplay_url']}">Foreplay source</a> · {r['days']} observed days; longevity is a proxy, not verified profitability.</p></article>""")
(ROOT/'creative-package.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'PROMPTS.md').write_text('# UltraSculpt image edit prompts\n\nBuilt-in image generation. First reference = original ad; second = actual product reference. Edits preserve composition and body type as closely as possible; generated pixels are not identical.\n\n'+'\n\n'.join(f"## {r['rank']:02d}\n\n{r['prompt_note']}\n\n{r['prompt']}" for r in records),encoding='utf-8')
(ROOT/'COPY.md').write_text('# Original and adapted copy\n\nOriginal raw text is preserved in creative-package.json. Descriptions were not supplied by the source; adapted descriptions are new offer lines. Offer observed on landing page October 10, 2026: 20% off with FALLSALE.\n\n'+'\n\n'.join(f"## {r['rank']:02d} {r['brand']}\n\nOriginal:\n\n{clean(r['source_primary_raw'])}\n\nAdapted:\n\n{r['adapted_primary']}\n\nHeadline: {r['adapted_headline']}\n\nDescription: {r['adapted_description']}\n\n{r['change_note']}" for r in records),encoding='utf-8')
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>UltraSculpt · 15 creative edits</title><style>body{font:16px system-ui;background:#f5f3ef;color:#222;max-width:1350px;margin:auto;padding:30px}h1{font-size:40px}article{background:white;padding:24px;margin:30px 0;border-radius:18px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}figure{margin:0}img{width:100%;max-height:700px;object-fit:contain;background:#eee}figcaption{padding:12px 0}pre{white-space:pre-wrap;line-height:1.6;font:inherit;background:#f7f7f7;padding:16px;overflow-wrap:anywhere}a{color:#354ca2}button{padding:8px;cursor:pointer}nav{display:flex;gap:14px;flex-wrap:wrap}@media(max-width:700px){.pair{grid-template-columns:1fr}body{padding:12px}}</style><h1>15 UltraSculpt creative edits</h1><p>Original layouts beside the generated product edits. Fitted, non-flared pocket leggings matched to the supplied landing page. Composition and body types retained as closely as generation permits.</p><p><b>Offer:</b> 20% off · code FALLSALE, observed October 10, 2026. Competitor claims unsupported by this product were replaced. These are review drafts; no campaign was published.</p><nav><a download href="ULTRASCULPT-15-IMAGES.zip">Download all 15 images</a><a href="COPY.md">Copy document</a><a href="PROMPTS.md">All prompts</a></nav>'''
(ROOT/'GALLERY.html').write_text(page+''.join(sections)+'</html>',encoding='utf-8')
with zipfile.ZipFile(ROOT/'ULTRASCULPT-15-IMAGES.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(out.glob('*.png')): z.write(f,'images/'+f.name)
 z.write(ROOT/'COPY.md','COPY.md'); z.write(ROOT/'PROMPTS.md','PROMPTS.md')
assert len(records)==15 and len(list(out.glob('*.png')))==15
print(json.dumps({'images':len(records),'zip_bytes':(ROOT/'ULTRASCULPT-15-IMAGES.zip').stat().st_size,'all_images_verified':True}))

