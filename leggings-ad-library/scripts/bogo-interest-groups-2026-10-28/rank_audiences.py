"""Editorial test priority from product intent, static/video fit and estimated scale."""
import json
from pathlib import Path
OUT=Path(__file__).resolve().parent
order=[1,2,6,23,5,16,10,24,27,30,25,26,8,3,4,11,9,28,29,15,13,12,14,7,20,21,17,22,18,19]
reasons=[
'Most direct product interest; pocket, waistband, no-scrunch and try-on videos reinforce the static product layouts.',
'Broad but category-specific apparel intent; combines product demonstrations with athletic static imagery.',
'The two-pair offer and premium-look-for-less video hook make this a strong value-apparel test.',
'Many videos focus on shaping and compression, making this a close message fit; priority is conditional on product and claim accuracy.',
'Premium-look comparison video plus polished editorial statics support an affordable-alternative angle.',
'Casual leggings, comfort, mirror styling and color-choice videos fit everyday apparel browsing.',
'Try-ons and outfit/color choices are more prevalent than actual sports demonstrations in the supplied videos.',
'Everyday basics and clear multipair value fit mass-market retail interest.',
'Savings, color variety and expensive-looking basics fit off-price fashion browsing.',
'Direct online fashion interest suits product demonstration and visible value; smallest accepted audience still exceeds 3M.',
'Neutral staples and everyday comfort are well represented across both formats.',
'Stock-up and gift/value hooks fit this retailer interest.',
'Outdoor casual footage and practical pockets support everyday movement better than high-intensity performance claims.',
'Strong yoga static imagery; video fit is indirect through stretch, comfort and waistband demonstrations.',
'Strong studio static imagery; the supplied videos mostly show try-ons rather than Pilates sessions.',
'Large athletic-brand audience; less specific to the comfort/value-led video mix than direct leggings or fashion interests.',
'Clear sale and stock-up hooks, but deal-only interests are less category-specific and can attract low-intent clicks.',
'Editorial, gifting and premium-look content fit; broad department-store shopping reduces specificity.',
'Very large scale but weak leggings specificity; useful exploratory comparison after product audiences.',
'Casual athletic lifestyle fit through comfort and outdoor footage, without brand-purchase assumptions.',
'Functional apparel fit through pockets and stretch; limited actual training footage.',
'Broad sportswear fit, but the supplied video set leans toward casual try-ons rather than sport.',
'Sportswear interest fits workout statics; broad combined brands are a weaker match to the video hooks.',
'Large audience, but fitness interest is not the same as leggings-shopping intent.',
'Stretch/fit demonstrations support a hypothesis; limited actual lifting footage and some source performance claims need proof.',
'Movement statics fit exercise classes; video relevance is indirect.',
'Pockets and movement statics fit, but there is little direct running demonstration and no verified running-performance claim.',
'Movement imagery fits loosely; interest includes dance spectators, reducing buying specificity.',
'Outdoor scenes provide a loose bridge; no technical hiking demonstration in these videos.',
'Largest outdoor pool but weakest product-specific match; use only after stronger apparel audiences.'
]
assert len(order)==len(set(order))==30
groups=json.loads((OUT/'audience-estimates.json').read_text(encoding='utf-8'))
lookup={g['id']:g for g in groups}
reasons_by_id=dict(zip(order,reasons))
reasons_by_id[21]='Video 26 shows actual rebounder exercise and a stay-in-place hook, giving aerobics a direct video match alongside movement statics.'
reasons_by_id[7]='Actual exercise footage in video 26 improves fit, although most videos are try-ons and this audience remains very broad.'
order.remove(21)
order.insert(15,21)
reasons=[reasons_by_id[i] for i in order]
ranked=[]
for rank,(gid,reason) in enumerate(zip(order,reasons),1):
    g=lookup[gid];g['test_rank']=rank;g['ranking_reason']=reason
    g['ranking_basis']='Editorial hypothesis: product intent, sampled-video and static creative fit, then audience scale. Not measured CPA or ROAS.'
    ranked.append(g)
(OUT/'ranked-audiences.json').write_text(json.dumps(ranked,ensure_ascii=False,indent=2),encoding='utf-8')
print('Ranked 30 groups. Stable group IDs retained separately from test rank.')
