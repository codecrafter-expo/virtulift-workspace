"""Append 20 distinct hypotheses without changing the original ten groups."""
import json
from research import OUT

items=[
('Nike brand interest',['Nike, Inc.'],[2,24,25],'Sporty model shots and workout outfits suit mainstream athletic-brand interest. This does not establish Nike ownership.',[2,24,25]),
('Adidas brand interest',['Adidas'],[2,11,24],'Athletic styling and movement imagery fit sportswear interest; lead with fit and the two-pair offer.',[2,11,24]),
('Under Armour brand interest',['Under Armour'],[11,17,25],'Pocket details and stretch demonstration fit functional training apparel; do not invent technical performance benefits.',[11,4,13]),
('Puma and Reebok brand interests',['Puma SE','Reebok'],[2,9,24],'Training outfits and energetic group imagery connect with these sportswear brands.',[2,24,11]),
('New Balance brand interest',['New Balance'],[11,20,30],'Everyday movement, outdoor styling and comfortable wardrobe basics fit this athletic lifestyle hypothesis.',[11,30,10]),
('American Eagle and Aerie interests',['American Eagle Outfitters','Aerie (American Eagle Outfitters)'],[3,10,30],'Mirror-selfie styling, color choices and comfortable everyday basics fit casual fashion and leggings shopping.',[10,30,2]),
('Running and jogging',['Running','Jogging'],[11,20,25],'Movement and side-pocket imagery fit running apparel interest. Avoid unsupported claims about bounce, sweat or running performance.',[11,4,13]),
('Hiking and trail interests',['hiking trails','Hiking equipment'],[11,20,29],'Outdoor settings and functional pockets fit casual trail use; these are not technical hiking trousers.',[11,4,13]),
('Outdoor recreation and camping',['Outdoor recreation','Camping'],[20,29,30],'Outdoor lifestyle images and versatile color choices make an adjacent everyday-comfort test; less direct buying intent than leggings.',[30,11,10]),
('Strength and weight training',['Strength training','Weight training'],[8,11,17],'Stretch and fit details connect to training apparel; inherited squat-proof testimonials still require proof.',[11,4,13]),
('Aerobics workouts',['Aerobics'],[16,19,24],'Mat movement and energetic group poses connect to exercise classes; seasonal labels still need the correct event.',[24,16,11]),
('Dance interest',['Dance'],[16,19,24],'Movement-led images fit dance clothing use. The broad Dance interest also includes spectators, so this is exploratory.',[24,11,16]),
('Shapewear category and Spanx',['Foundation garment','Spanx'],[4,17,25],'High-rise construction and fitted silhouettes match shaping-apparel interest. Use garment-fit language, not weight-loss or body-transformation promises.',[4,2,10]),
('Target brand interest',['Target Corporation'],[4,10,30],'Everyday wardrobe staples, pockets and a clear two-pair value offer fit mass-market retail shopping.',[10,30,2]),
('Gap brand interest',['Gap Inc.'],[1,10,30],'Clean editorial styling, neutral colors and everyday basics fit a wardrobe-replenishment hypothesis.',[10,30,1]),
("Kohl's brand interest",["Kohl's"],[10,21,28],'Multi-pair value and gifting layouts fit department-store deal browsing.',[10,21,2]),
('Off-price fashion retailers',['T.J.Maxx','Marshalls'],[7,10,28],'Color selection and visible bundle value match off-price fashion interest. Avoid inherited slimming claims on image 07.',[10,30,2]),
('Department-store fashion interests',['Nordstrom',"Macy's"],[1,6,21],'Editorial styling and gifting connect to fashion-department browsing; validate archive and seasonal claims.',[1,21,10]),
('Online shopping interest',['Online shopping'],[2,10,30],'Clear product, price and color choices work as a broad commerce hypothesis. Large scale comes with weaker category specificity.',[2,10,30]),
('Amazon fashion interest',['Amazon.com/Fashion'],[4,10,30],'Product-first imagery, pockets and multipair value fit online fashion shopping. No Amazon affiliation or provenance is implied.',[4,10,30])
]
groups=json.loads((OUT/'groups.json').read_text(encoding='utf-8'))[:10]
for i,(name,interests,ads,why,best) in enumerate(items,11):
    groups.append({'id':i,'name':name,'interests':interests,'ads':ads,'priority':'Additional test candidate' if i in [11,13,16,17,23,24,30] else 'Later exploration','why':why,'bestCopy':best})
assert len(groups)==30
assert len({tuple(sorted(g['interests'])) for g in groups})==30
(OUT/'groups.json').write_text(json.dumps(groups,ensure_ascii=False,indent=2),encoding='utf-8')
search=json.loads((OUT/'meta-interest-search.json').read_text(encoding='utf-8'))
search.update(json.loads((OUT/'additional-interest-search.json').read_text(encoding='utf-8')))
(OUT/'meta-interest-search.json').write_text(json.dumps(search,indent=2),encoding='utf-8')
print('30 groups; original ten unchanged; 60 additional creative placements.')
