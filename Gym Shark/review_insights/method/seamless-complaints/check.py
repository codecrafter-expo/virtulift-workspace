import sys, random
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')
import final as F
sys.stdout.reconfigure(encoding='utf-8')
themes = sys.argv[1].split(',')
n = int(sys.argv[2]); seed = int(sys.argv[3])
for th in themes:
    ms = []
    for x in F.r:
        t = F.txt(x)
        m = F.match(th, t)
        if m:
            ms.append((x, t, m))
    random.seed(seed)
    print('=====', th, len(ms))
    for x, t, m in random.sample(ms, min(n, len(ms))):
        s = max(0, m.start() - 70); e = min(len(t), m.end() + 60)
        print(f"[{x['review_id']}|{x['style_name'][:14]}|{x['stars']}] <<{m.group(0)[:30]}>> {t[s:e]}")
