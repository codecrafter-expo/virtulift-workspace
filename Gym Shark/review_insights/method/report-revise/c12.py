import csv,sys,re
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
for r in R:
    if r['review_id']=='1185798860': print(r['style_name'], r['stars'], len(r['text']))
SP=re.compile(r"\b(las|los|muy|pero|calidad|tela|talla|porque|también|están|queda|quedan|mucho|bonitos?|cómodos?|para|esta|son|hermosos?)\b",re.I)
EN=re.compile(r"\b(the|and|they|these|very|but|with|for|my)\b",re.I)
c=[r for r in R if len(SP.findall(r['title']+' '+r['text']))>=2 and len(SP.findall(r['title']+' '+r['text']))>len(EN.findall(r['title']+' '+r['text']))]
print('spanish-like',len(c))
OT=re.compile(r"\b(und|nicht|sehr|sind|leggings sind|mais|très|pas|elles|molto|sono|zijn|niet|heel)\b",re.I)
o=[r for r in R if len(OT.findall(r['title']+' '+r['text']))>=2 and len(OT.findall(r['title']+' '+r['text']))>len(EN.findall(r['title']+' '+r['text']))]
print('other-lang-like',len(o))
for r in (c+o)[:8]: print(r['review_id'], (r['title']+' | '+r['text'])[:80])
