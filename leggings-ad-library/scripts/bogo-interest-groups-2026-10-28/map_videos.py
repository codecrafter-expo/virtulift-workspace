"""Audience fit from eight sampled frames per render and saved source transcripts."""
import csv,json
from pathlib import Path
OUT=Path(__file__).resolve().parent
# Video identifiers are original filename prefixes, not the audience test rank.
notes={
2:('Booty-band placement tutorial',23,[1,2],'Visible band demonstration; source explains BBL/lift effect. Hold for exact product-construction match and claim review.'),
4:('Premium look for less: partner conversation',6,[5,24,27,9],'Source says under $25 versus $100. Confirm final spoken price and clarify $49.95 total for the two-pair offer.'),
5:('Waistband, pockets and lifting-band demonstration',23,[1,2],'Source claims booty band, instant hourglass and front-seam benefits; exact garment match and claims need review.'),
6:('Long-form lifting-band demonstration',23,[1,10],'Source includes lifting-band and cellulite claims. Product mismatch/claim hold; 90-second format also needs a purposeful edit.'),
7:('Extended try-on and fit demonstration',1,[23,10],'Source discusses scrunch/band and specific sizing; do not transfer those claims to a different garment. 271-second render is long for an initial cold test.'),
8:('Outdoor everyday fit and fall color',8,[1,25,24,18,19],'Casual outdoor footage, not a hiking demonstration. Source includes under-$25 and TikTok-cart language; reconcile offer and CTA.'),
9:('No-scrunch lifting and pocket explanation',23,[1,2],'Visible overlay says over 50% off; source describes an under-seat band. Reconcile offer and exact construction.'),
21:('Basic leggings: no scrunch or booty band',1,[2,8,25,3,4],'Closest plain-legging message; confirm exact color, garment and compression statements. Source includes a historical-sale claim.'),
22:('Price-drop and smooth-front fit',23,[1,6,24],'Body-focused source language and $25 claim need revision/review; visible price-drop overlay needs current offer support.'),
23:('Regular black leggings without scrunch or band',1,[2,16,25,3,4],'Strong plain-product demonstration. Source orange-cart CTA needs a Meta destination; check actual garment match.'),
24:('Sale, color and lifting fit',6,[9,23,27],'Source says under $25, more than 50% off and multiple lengths. Check construction, pricing and available variants.'),
25:('Waistband snap, compression and pockets',2,[1,23,13,7,20,3,4,11,12,14],'Strong functional demonstration; source compression/front-seam/restock claims still need product support.'),
26:('Rebounder workout: waistband stays in place',21,[7,2,11,12,13,14,15,17,22],'Actual exercise footage and visible stay-in-place comment. Saved transcript is empty: audio content unverified; no proof of silence. Fitness match is strongest here.'),
27:('Mirror try-on: stretch and no scrunch',1,[23,16,10],'Source says ten times smaller and gives size-down advice. Remove/review transformation wording and confirm sizing applicability.'),
28:('Partner compliment and another color',10,[6,16,24,25,26,27,28,29,30],'Good repeat-pair/color hook. Confirm current sale and garment match; no BOGO rewrite was made.'),
31:('Premium-looking basics, pockets and lengths',5,[1,8,2,30,15],'Source claims non-see-through, pet-hair repellence and multiple lengths. Those features must match the advertised garment.'),
32:('Compression and sale-price try-on',23,[1,6,9],'Source says $50 reduced to $30 and uses body-transformation language; inconsistent with current BOGO copy.'),
34:('Calling a friend about the sale',9,[6,26,28,27],'Visible under-$25 overlay plus source holiday and cellulite claims; offer and claim review needed.'),
35:('No-scrunch daily comfort and waistband fit',1,[23,10,24],'Visible hold-everything-in hook; source addresses moms and fit. Use product-interest targeting, not inferred health/body traits.'),
36:('Casual black-legging movement and outfit',16,[10,2,24,25],'Observed walk/turn/waistband visuals. Saved transcript is empty; audio content remains unverified.'),
38:('Mirror fit with C-section caption',1,[10],'Caption explicitly makes a C-section suitability claim. Hold that claim for substantiation; do not create medical-history targeting. Music transcript is not used as advertising copy.'),
39:('In-store compliment and soft-legging recommendation',10,[16,23,29,30],'Source refers to TikTok Shop and lifting technology. Confirm permissions, product construction and CTA for Meta.'),
40:('Everyday leggings, colors and pockets',1,[2,25,27,30,24],'Strong daily-use/color story. Confirm stock-up, fit, product and sizing claims.'),
}
inventory=json.loads((OUT/'video-inventory.json').read_text(encoding='utf-8'))
assert set(notes)=={v['rank'] for v in inventory}
groups=json.loads((OUT/'ranked-audiences.json').read_text(encoding='utf-8'))
lookup={g['id']:g for g in groups}
out=[]
for v in inventory:
    title,primary,secondary,review=notes[v['rank']]
    out.append(dict(v,title=title,primary_group_id=primary,primary_group=lookup[primary]['name'],secondary_group_ids=secondary,review_note=review,review_method='Eight sampled frames across the current render plus saved source transcript where nonempty. No full final-render audio review or frame-by-frame release QA.',transcript_status='empty source transcript; final audio unverified' if v['rank'] in [26,36] else 'saved source transcript; may precede final cuts'))
(OUT/'video-audience-mapping.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'video-audience-mapping.csv').open('w',newline='',encoding='utf-8-sig') as f:
    fields=['video_number','file_name','path','duration_seconds','title','primary_group_id','primary_group','primary_group_test_rank','secondary_groups','review_note','review_method']
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
    for v in out:w.writerow({'video_number':v['rank'],**{k:v[k] for k in ['file_name','path','duration_seconds','title','primary_group_id','primary_group','review_note','review_method']},'primary_group_test_rank':lookup[v['primary_group_id']]['test_rank'],'secondary_groups':' | '.join(lookup[g]['name'] for g in v['secondary_group_ids'])})
print('Mapped all 23 supplied videos; exact filenames and hashes preserved.')
