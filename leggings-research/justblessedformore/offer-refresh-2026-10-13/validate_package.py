"""Offline integrity checks; reports secret patterns by filename, never value."""
import csv
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parent
manifest=json.loads((ROOT/'review-manifest.json').read_text(encoding='utf-8'))
jobs=json.loads((ROOT/'jobs.json').read_text(encoding='utf-8'))
assert len(manifest)==len(jobs)==30
for row,job in zip(manifest,jobs):
    assert row['original_copy']=={'primary':job['original_primary'],'headline':job['original_headline'],'description':job['original_description']}
    for field in ('original','output'):
        if row[field]:
            p=ROOT/row[field]
            assert p.is_file(),p
            assert hashlib.sha256(p.read_bytes()).hexdigest()==row[field+'_sha256']
    adapted=json.dumps(row['adapted_copy'],ensure_ascii=False)
    assert not re.search(r'FALLSALE|QM20|15FANKA|10\+ colors|maternity|36.hour|Tessa J',adapted,re.I),row['key']
assert len(list(csv.DictReader((ROOT/'ad-copy.csv').open(encoding='utf-8-sig'))))==30

class CheckHTML(HTMLParser):
    images=0
    articles=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='article': self.articles+=1
        if tag=='img':
            self.images+=1
            assert (ROOT/a['src']).is_file(),a['src']
        if tag=='script': assert 'src' not in a
parser=CheckHTML()
parser.feed((ROOT/'GALLERY.html').read_text(encoding='utf-8'))
assert parser.articles==30 and parser.images==58
allowed=['build_gallery.py','review_sheets.py','validate_package.py','jobs.json','OFFER.md','STATUS.md','GALLERY.html','review-manifest.json','ad-copy.csv']
files=[ROOT/name for name in allowed]+sorted((ROOT/'generation-records').glob('*.json'))
badnames=[];suspects=[]
for p in files:
    if re.search(r'(^\.env($|\.)|\.(pem|key)$|token.*\.json$|^credentials.*\.json$)',p.name,re.I):badnames.append(p.name)
    content=p.read_text(encoding='utf-8-sig')
    if re.search(r'(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|shp(?:at|ca|pa|ss)_[a-f0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)',content):suspects.append(p.name)
assert not badnames and not suspects, {'blocked_names':badnames,'potential_secret_files':suspects}
(ROOT/'backup-files.txt').write_text('\n'.join(p.relative_to(ROOT).as_posix() for p in files)+'\n',encoding='utf-8')
print(json.dumps({'originals':30,'generated_files':28,'gallery_image_links':parser.images,'copy_rows':30,'source_copy_unchanged':True,'backup_file_count':len(files),'secret_scan':'passed','browser_preview':'not performed: file URL blocked by browser policy'}))
