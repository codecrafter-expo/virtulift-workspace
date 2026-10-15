"""Update only this rebuild's verified draft library and flow-owned templates."""
import json
from inventory import ROOT, BASE, session, get
from push_drafts import save

def main():
    s=session();s.headers['revision']='2026-07-15'
    state=json.loads((ROOT/'klaviyo-receipts.json').read_text(encoding='utf-8'))
    es=json.loads((ROOT/'creative-manifest.json').read_text(encoding='utf-8'))
    by_key={e['key']:e for e in es};targets={}
    source_templates={json.loads(p.read_text(encoding='utf-8'))['data']['id'] for p in (ROOT/'backup').glob('message-template-*.json')}
    for key,t in state['templates'].items():
        live=get(s,'/templates/'+t['id']+'/')['data']
        assert live['attributes']['name']==by_key[key]['name']
        targets[t['id']]=by_key[key]
    # Flow-owned clones reject PATCH; create a fresh draft flow after library revisions.
    assert not (source_templates & set(targets))
    for tid,e in targets.items():
        r=s.patch(BASE+'/templates/'+tid+'/',json={'data':{'type':'template','id':tid,'attributes':{'html':(ROOT/e['html_file']).read_text(encoding='utf-8'),'text':(ROOT/'emails'/f"{e['key']}.txt").read_text(encoding='utf-8')}}},timeout=40)
        assert r.ok,(tid,r.status_code)
        print('Updated draft',e['key'],tid,flush=True)
    for key,t in state['templates'].items():t['sha256']=by_key[key]['sha256']
    save(state)

if __name__=='__main__':main()
