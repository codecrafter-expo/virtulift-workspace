import csv, sys, re
sys.stdout.reconfigure(encoding='utf-8')
md = open('review_insights/REVIEW_INSIGHTS.md', encoding='utf-8').read()
rows = {r['review_id']: r for r in csv.DictReader(open('review_insights/data/reviews_all.csv', encoding='utf-8'))}
print('total rows', len(rows))
# section map for each id
sec = None
for line in md.splitlines():
    m = re.match(r'#+\s*(\d[a-d]?)', line)
    if m: sec = m.group(1)
    for rid in re.findall(r'\b1\d{9}\b', line):
        r = rows.get(rid)
        if not r:
            print('MISSING', rid, sec); continue
        theme = line.split('|')[1].strip()[:40] if line.startswith('|') else line[:60]
        print(f"{sec:3} {rid} {r['segment']:11} {r['stars']}* {r['style_name'][:28]:28} | {theme} || {(r['title']+' / '+r['text'])[:160]!r}")
# quoted strings
print('\nQUOTED:')
for q in re.findall(r'"([^"]+)"', md):
    print(len(q.split()), q)
# non-English heuristic
es = sum(1 for r in rows.values() if re.search(r'\b(muy|talla|pero|las|los|para|calidad)\b', r['text'], re.I))
print('spanish-ish', es)
