import sys,re,json,random,io,contextlib
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\scrunch-loves")
import v2
class _S(io.StringIO):
    def reconfigure(self, **k): pass
with contextlib.redirect_stdout(_S()):
    sys.argv=['x']; import booty
rows=v2.load('scrunch_positive_4_5.csv')
ids=json.load(open(r"_agent_scratch/scrunch-loves/theme_ids.json"))
print({k:len(v) for k,v in ids.items() if k in ('repurchase_multiple_pairs','scrunch_surprise','subtle_scrunch','bum_scrunch_any_mention','booty_shaping_scrunch_praise')})
sub=set(ids['subtle_scrunch']); bo=set(ids['booty_shaping_scrunch_praise']); bm=set(ids['bum_scrunch_any_mention'])
print('subtle in mention',len(sub&bm),'subtle in booty praise',len(sub&bo))
byid={r['review_id']:r for r in rows}
print('--- SURPRISE')
for i in ids['scrunch_surprise']:
    t=v2.txt(byid[i]); m=re.search(booty.SURPRISE,t)
    print(i, byid[i]['style_name'][:20],'|', t[max(0,m.start()-200):m.end()+120].replace('\n',' '))
print('--- REPURCHASE all')
pat=v2.T['repurchase_multiple_pairs'][0] if hasattr(v2,'T') else None
pat=re.compile(v2.THEMES['repurchase_multiple_pairs'][0])
rep=ids['repurchase_multiple_pairs']
random.seed(11)
S=random.sample(rep,40)
for i in S:
    t=v2.txt(byid[i]); m=pat.search(t)
    print(i,'|',t[max(0,m.start()-110):m.end()+70].replace('\n',' ') if m else t[:200])
