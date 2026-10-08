import sys,collections
sys.argv=['x','NOREPORT']
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\scrunch-complaints")
import themes as TH
sys.stdout.reconfigure(encoding='utf-8')
rip=[r for r in TH.neg if TH.SCRE['dur_rip_only'].search(TH.STRIP.sub(' ',TH.txt(r)))]
pill=[r for r in TH.neg if TH.SCRE['dur_pill_only'].search(TH.STRIP.sub(' ',TH.txt(r)))]
print('rip',len(rip),collections.Counter(r['stars'] for r in rip))
print('pill',len(pill),collections.Counter(r['stars'] for r in pill))
