"""Save and render exactly one standalone review template. Never modifies flows."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from inventory import session, get, pages
from push_drafts import post
ROOT=Path(__file__).resolve().parent

def main():
    c=json.loads((ROOT/'creative.json').read_text(encoding='utf-8'))
    s=session();s.headers['revision']='2026-07-15'
    saved=ROOT/'receipt.json'
    if saved.exists():
        tid=json.loads(saved.read_text(encoding='utf-8'))['id']
        current=get(s,'/templates/'+tid+'/')['data']
        assert current['attributes']['name']==c['name']
        existing=[current]
    else:
        existing=[t for t in pages(s,'/templates/',{'filter':'equals(name,'+json.dumps(c['name'])+')'}) if t['attributes']['name']==c['name']]
    if existing:
        tid=existing[0]['id']
        from inventory import BASE
        assert get(s,'/templates/'+tid+'/')['data']['attributes']['name']==c['name']
        r=s.patch(BASE+'/templates/'+tid+'/',json={'data':{'type':'template','id':tid,'attributes':{'html':(ROOT/'welcome04.html').read_text(encoding='utf-8'),'text':(ROOT/'welcome04.txt').read_text(encoding='utf-8')}}},timeout=40)
        assert r.ok,r.status_code
    else:
        d=post(s,'/templates/',{'data':{'type':'template','attributes':{'name':c['name'],'editor_type':'CODE','html':(ROOT/'welcome04.html').read_text(encoding='utf-8'),'text':(ROOT/'welcome04.txt').read_text(encoding='utf-8')}}})
        tid=d['data']['id']
        saved.write_text(json.dumps({'id':tid,'name':c['name'],'standalone_template':True,'attached_to_flow':False,'sent':False,'render_passed':False},ensure_ascii=False,indent=2),encoding='utf-8')
    context={'organization':{'name':'Celeste L’Amour','full_address':'Address populated by Klaviyo when sending'},'person':{'first_name':'Preview'}}
    d=post(s,'/template-render/',{'data':{'type':'template','id':tid,'attributes':{'context':context}}})
    markup=d['data']['attributes']['html'];assert '{{' not in markup and '{%' not in markup
    (ROOT/'rendered.html').write_text(markup,encoding='utf-8')
    (ROOT/'receipt.json').write_text(json.dumps({'id':tid,'name':c['name'],'standalone_template':True,'attached_to_flow':False,'sent':False,'render_passed':True},ensure_ascii=False,indent=2),encoding='utf-8')
    print('Saved and rendered single review template:',tid)

if __name__=='__main__':main()
