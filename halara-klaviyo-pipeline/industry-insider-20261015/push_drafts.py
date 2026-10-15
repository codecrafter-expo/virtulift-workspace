"""Create new draft-only email artifacts. Never updates an original or sends mail."""
import argparse
import copy
import json
import time
from inventory import ROOT, BASE, session, get, pages

STATE=ROOT/'klaviyo-receipts.json'
def save(state): STATE.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
def post(s,path,body):
    assert path in ['/templates/','/flows/','/template-render/']
    for attempt in range(5):
        r=s.post(BASE+path,json=body,timeout=60)
        if r.status_code==429:
            time.sleep(min(float(r.headers.get('Retry-After',3)),30));continue
        if not r.ok:
            # Validation responses contain no credentials. Store for repair, print only concise detail.
            (ROOT/'last-api-validation.json').write_text(r.text,encoding='utf-8')
            details=[x.get('detail','') for x in r.json().get('errors',[])]
            raise RuntimeError(f'{path} HTTP {r.status_code}: {details}')
        return r.json()
    raise RuntimeError('Rate limited')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--templates-only',action='store_true');ap.add_argument('--limit',type=int);args=ap.parse_args()
    es=json.loads((ROOT/'creative-manifest.json').read_text(encoding='utf-8'))
    state=json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {'templates':{},'flows':{}}
    s=session();s.headers['revision']='2026-07-15'
    originals=json.loads((ROOT/'backup/flows.json').read_text(encoding='utf-8'))
    actual=pages(s,'/flows/')
    assert {f['id'] for f in originals}.issubset({f['id'] for f in actual}), 'Wrong account or source inventory changed'
    existing=pages(s,'/templates/')
    by_name={t['attributes']['name']:t['id'] for t in existing}
    for e in es[:args.limit] if args.limit else es:
        if e['key'] in state['templates']:continue
        markup=(ROOT/e['html_file']).read_text(encoding='utf-8')
        plain=(ROOT/'emails'/f"{e['key']}.txt").read_text(encoding='utf-8')
        assert e['name'].startswith('DRAFT · Celeste · II 2026-10 · ')
        if e['name'] in by_name:
            tid=by_name[e['name']]
        else:
            result=post(s,'/templates/',{'data':{'type':'template','attributes':{'name':e['name'],'editor_type':'CODE','html':markup,'text':plain}}})
            tid=result['data']['id']
        state['templates'][e['key']]={'id':tid,'name':e['name'],'sha256':e['sha256']};save(state)
        print('Template',e['key'],tid,flush=True)
    if args.templates_only or args.limit:return
    assert len(state['templates'])==49
    by_source={e['source_message_id']:e for e in es if e['source_message_id']}
    for f in originals:
        fid=f['id']
        if fid=='TpYBLV' or fid in state['flows']:continue
        name='DRAFT · Celeste · Industry Insider · '+f['attributes']['name'].replace("Celeste L'Amour · ",'').replace(' (API v2)','').replace(' (API)','')+' · 2026-10 FINAL'
        found=[a for a in actual if a['attributes']['name']==name]
        if found:
            assert found[0]['attributes']['status']=='draft'
            state['flows'][fid]={'id':found[0]['id'],'name':name,'status':'draft'};save(state);continue
        original=json.loads((ROOT/'backup'/f'definition-{fid}.json').read_text(encoding='utf-8'))
        definition=copy.deepcopy(original['data']['attributes']['definition'])
        for action in definition['actions']:
            action['temporary_id']=action.pop('id')
            if action['type']=='send-email':
                message=action['data']['message'];e=by_source[message.pop('id')]
                message.update({'name':e['group']+' · '+e['key'],'subject_line':e['subject'],'preview_text':e['preheader'],'template_id':state['templates'][e['key']]['id']})
                message['from_email']='Administrator@celestelamour.com'
                message['from_label']='Celeste L’Amour'
                action['data']['status']='draft'
        assert all(a['data'].get('status','draft')=='draft' for a in definition['actions'])
        payload={'data':{'type':'flow','attributes':{'name':name,'definition':definition}}}
        (ROOT/'backup'/f'draft-payload-{fid}.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
        result=post(s,'/flows/',payload)
        new=result['data'];assert new['attributes']['status']=='draft'
        state['flows'][fid]={'id':new['id'],'name':name,'status':'draft'};save(state)
        print('Draft flow',fid,'->',new['id'],flush=True)
    print('Complete:',len(state['templates']),'templates;',len(state['flows']),'draft email flows')

if __name__=='__main__':main()
