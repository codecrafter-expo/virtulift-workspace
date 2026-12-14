import json, os
import sheet4
gs = json.load(open('groups_0.66.json'))
os.makedirs('sheets4', exist_ok=True)
tot = 0
for vid in sorted(gs):
    ps = sheet4.build(vid, 'groups_0.66.json', os.path.join('sheets4', vid))
    tot += len(ps)
    print(vid, len(gs[vid]), 'groups', len(ps), 'pages', flush=True)
print('SHEETS4DONE pages', tot)
