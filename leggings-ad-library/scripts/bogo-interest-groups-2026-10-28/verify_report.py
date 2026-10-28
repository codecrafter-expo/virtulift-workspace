import csv,json,hashlib,zipfile
from pathlib import Path
from bs4 import BeautifulSoup
OUT=Path(__file__).resolve().parent
rows=list(csv.DictReader((OUT/'all-group-copy-pairings.csv').open(encoding='utf-8-sig',newline='')))
assert len(rows)==450
assert len({(r['ad_id'],r['copy_option']) for r in rows})==150
original=list(csv.DictReader((OUT/'all-150-copy-pairings.csv').open(encoding='utf-8-sig',newline='')))
assert len(original)==150
ranked=json.loads((OUT/'ranked-audiences.json').read_text(encoding='utf-8'))
assert [g['test_rank'] for g in ranked]==list(range(1,31))
assert len({g['id'] for g in ranked})==30
assert all(g['estimate']['data']['estimate_ready'] and g['estimate']['data']['users_lower_bound']>=1000000 for g in ranked)
bundles=json.loads((OUT/'creative-bundles.json').read_text(encoding='utf-8'))
assert len(bundles)==90
source=json.loads((OUT.parents[1]/'.foreplay-build/data/library.json').read_text(encoding='utf-8'))
source={a['id']:a for a in source['ads'] if a.get('adSet')=='BOGO'}
for b in bundles:
    a=source[b['ad_id']]
    assert [c['copy'] for c in b['copies']]==[a['versions'][0]['copy']]+[c['copy'] for c in a['copyVariations']]
soup=BeautifulSoup((OUT/'index.html').read_text(encoding='utf-8'),'html.parser')
assert len(soup.select('section.group'))==30
assert len(soup.select('article'))==90
assert len(soup.select('video'))==23
for im in soup.select('img'):assert (OUT/im['src']).is_file()
ids={e['id'] for e in soup.select('[id]')}
for a in soup.select('a[href^="#"]'):assert a['href'][1:] in ids
videos=json.loads((OUT/'video-audience-mapping.json').read_text(encoding='utf-8'))
assert len(videos)==23 and len({v['path'] for v in videos})==23
for v in videos:
    p=Path(v['path']);assert p.is_file()
    assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256'], 'Video changed during review: '+v['file_name']
with zipfile.ZipFile(OUT/'bogo-30-interest-groups.zip') as z:
    assert z.testzip() is None
    assert len([n for n in z.namelist() if n.endswith('.png')])==90
    assert 'video-audience-mapping.csv' in z.namelist()
print('PASS: ranked 1–30, 30 valid large-audience estimates, 450 unchanged-copy assignments, 23 mapped videos, all image references and anchors resolve, original video hashes unchanged, ZIP intact.')
