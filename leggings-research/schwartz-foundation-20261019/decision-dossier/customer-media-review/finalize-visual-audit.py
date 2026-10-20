from pathlib import Path
import json
D=Path(__file__).resolve().parent;A=D.parent.parent/'review-archive'
v=json.loads((D/'visual-review.json').read_text());pending=json.loads((D/'final-photo-index.json').read_text())
seen={p['sha256'] for p in v['photos']}
sheet_notes=[
 'Laid-out garments, washing basin, outfit and mirror views, holes/tears and seam close-ups. Images alone do not establish cause or age of damage.',
 'Fit and outfit views, leg-length gathering, waistband and laid-flat garment views, and tape-measure demonstrations. Measurements need their method and review context.',
 'Fabric/tag visibility in bright lighting, holes/tears, standing fit views and light-through-fabric demonstrations. These conditions are not standardized opacity tests.',
 'Fabric surface, seam holes, washing-water views, color comparison, pilling-like surface detail, stretch against light and standing rear view. Cause and duration remain customer reports.',
 'Care-label interior, holes, pocket/garment close-ups, standing fit and light-through-fabric views. No independent compression measurement.',
 'Laid-out garments, care label, seams/holes, fabric against light and outfit views. The photographed 77/23 label is a material/care discrepancy to investigate.',
 'Fabric, holes, standing fits, flat garment, waistband/elastic annotation, calf/leg length and stretch views. A waistband photo does not establish strong shaping force.',
 'Leg fits, blue fabric under light, activity/outfit photos, catalog-style attachment, pocket use and repeated mirror angles. Repeated images are not independent respondents.',
 'Everyday outfit fits, plain and patterned pairs, garment piles, seated/extended-leg views and one extremely small product-style attachment. No long-wear inference.',
 'Packaged and laid-flat garments, seated and gym fits, waistband and leg-length detail, and white/dark color examples. Still images do not establish movement stability.',
 'A thirteen-photo review includes multiple colors/outfits, waistband views and phone-pocket use; additional mirror, flat-garment and leg views. One review remains one source.'
]
special={82:'Full original image inspected separately: L-XL label reads 77% polyester,23% spandex; hand wash cold and hang dry. Review is dated May8,2026, Full Length/L-XL/Black. This conflicts with current seller-listed92/8 and machine-wash instructions; exact garment identity/production history unverified.',118:'Studio/catalog-style blue product image,500x500, attached to a customer review. It is not treated as a self-taken wear photograph.',137:'Tiny43x68 product-style attachment. Viewed, but detail is insufficient for performance conclusions.',27:'Tape measure across a laid-flat waistband; not a standardized worn-fit or compression measurement.',28:'Tape measure across a laid-flat leg; do not infer a universal garment measurement.',56:'Reviewer-annotated color comparison. Lighting, source garment identity and screen reproduction limit color measurement.',164:'Phone shown at a side pocket; a still image does not prove retention while moving.',165:'Second pocket/phone view from the same reviewer; not independent corroboration.'}
for i,p in enumerate(pending):
 if p['sha256'] in seen: continue
 seen.add(p['sha256']);v['photos'].append(dict(p,index=len(v['photos']),file=str(A/p['file']),status='visually_inspected_original_gallery_file_via_contact_sheet',sheet='final-sheets/'+f'{i//16:02}.jpg',finalSheetIndex=i,visibleContent=special.get(i,sheet_notes[i//16]),noteScope='individual exception' if i in special else 'contact-sheet observation; not an individual performance conclusion',limits='No controlled compression, opacity, durability, health or identity inference from a still image. Research-only reuse.'))
v['reviewed']=len(seen);v['scope']='328 original-gallery image files inspected at contact-sheet resolution; material-label exception also inspected at original resolution. Some attachments are tiny or catalog-style. Not a lab test or claim of full fine-print transcription.'
(D/'visual-review.json').write_text(json.dumps(v,indent=2))
m=json.loads((A/'media-download-manifest.json').read_text())
for a in m['assets']:
 if any(p.get('sha256') in seen for p in a.get('versions',[])):
  a['contentViewed']=True;a['visualReviewReference']='../decision-dossier/customer-media-review/visual-review.json';a['visualReviewScope']='contact-sheet inspection; selected label close-up'
(A/'media-download-manifest.json').write_text(json.dumps(m,indent=2))
(D/'visual-findings.md').write_text('''# Customer-media visual audit

All328 saved original-gallery image files were visually inspected:152 in the first pass and176 in the final pass. Their review IDs, source URLs, file hashes, dimensions and inspection scope are retained in visual-review.json. This is visual research, not controlled product testing.

The photographs show ordinary outfit use, standing/seated fits, waistband/pocket detail, phone carrying, garment measurements, reported tears/holes, fabric surfaces and washing-water conditions. Positive fit photos and negative close-ups coexist. Selected reviews contain several images; the images do not become independent customer testimonies.

The most consequential additional finding is R31XS6CEE96END: a photograph of an L-XL label reads77% polyester/23% spandex and hand-wash/hang-dry instructions. The review is dated May8,2026 and labeled Full Length/L-XL/Black. The current listing says92% polyester/8% spandex and machine wash cold. The discrepancy is real in the observed sources; it does not identify its cause or prove every shipped garment differs.

Some attachments are not useful wear evidence. R1LVGUIRDR4PK2 contains a catalog-style500px product image; R1WL203BFT9JV1 contains only a43x68 product-style image. Preserve them as review attachments, not authenticated customer-created demonstrations.

Light-through-fabric, visible tags and damaged-garment photographs are useful contradiction leads when read with their reviews. They do not estimate defect rates, establish damage cause, or replace consistent tests across sizes/colors. Your instructed shaping/opacity assumptions remain the planning basis; conflicting observations remain visible in the evidence.
''',encoding='utf-8')
print({'inspected_unique_hashes':len(seen),'new_inspected':len(pending)})
