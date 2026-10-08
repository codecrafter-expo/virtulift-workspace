import sys
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')
import final as F
sys.stdout.reconfigure(encoding='utf-8')
ids = {'1142085928','1115243222','1107107375','1112057820','1210360252','1147375940'}
for x in F.r:
    if x['review_id'] in ids:
        t = F.txt(x)
        for th in ['waistband_roll','camel_crotch']:
            m = F.match(th, t)
            print(x['review_id'], th, m.group(0) if m else None, [mm.group(0) for mm in F.COMP[th].finditer(t)])
