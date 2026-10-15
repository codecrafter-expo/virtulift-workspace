"""Read back new drafts and prove original email definitions/content unchanged."""
import copy
import json
import re
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
from inventory import ROOT, session, get, pages

def fetch(path,params=None):
    s=session();s.headers['revision']='2026-07-15'
    return get(s,path,params)

def structure(d):
    d=copy.deepcopy(d)
    mapping={a.get('id',a.get('temporary_id')):str(i) for i,a in enumerate(d['actions'])}
    def walk(v):
        if isinstance(v,dict):return {k:walk(x) for k,x in v.items() if k not in ['id','temporary_id','message','status']}
        if isinstance(v,list):return [walk(x) for x in v]
        if isinstance(v,str):return mapping.get(v,v)
        return v
    return walk(d)

def main():
    state=json.loads((ROOT/'klaviyo-receipts.json').read_text(encoding='utf-8'))
    es=json.loads((ROOT/'creative-manifest.json').read_text(encoding='utf-8'))
    report={'templates':[],'flows':[],'originals':[]}
    def normalized(markup):
        soup=BeautifulSoup(markup,'html.parser')
        for style in soup.find_all('style'):style.string=re.sub(r'\s+','',style.get_text())
        return re.sub(r'<!doctype html>\s*', '<!DOCTYPE html>', str(soup), flags=re.I).strip()
    def template_check(e):
        t=fetch('/templates/'+state['templates'][e['key']]['id']+'/')['data']
        assert normalized(t['attributes']['html'])==normalized((ROOT/e['html_file']).read_text(encoding='utf-8')),e['key']
        assert t['attributes']['text']==(ROOT/'emails'/f"{e['key']}.txt").read_text(encoding='utf-8')
        return {'key':e['key'],'id':t['id'],'matches_local':True}
    with ThreadPoolExecutor(max_workers=4) as pool:report['templates']=list(pool.map(template_check,es))
    by_source={e['source_message_id']:e for e in es if e['source_message_id']}
    for fid,receipt in state['flows'].items():
        new=fetch('/flows/'+receipt['id']+'/',{'additional-fields[flow]':'definition'})['data']
        old=json.loads((ROOT/'backup'/f'definition-{fid}.json').read_text(encoding='utf-8'))['data']
        current=fetch('/flows/'+fid+'/',{'additional-fields[flow]':'definition'})['data']
        assert current['attributes']['definition']==old['attributes']['definition'],fid
        assert current['attributes']['status']==old['attributes']['status'],fid
        assert new['attributes']['status']=='draft'
        assert structure(new['attributes']['definition'])==structure(old['attributes']['definition']),fid
        old_messages=[a['data']['message'] for a in old['attributes']['definition']['actions'] if a['type']=='send-email']
        new_actions=[a for a in new['attributes']['definition']['actions'] if a['type']=='send-email']
        assert len(old_messages)==len(new_actions)
        for om,na in zip(old_messages,new_actions):
            e=by_source[om['id']];nm=na['data']['message']
            assert na['data']['status']=='draft'
            assert nm['subject_line']==e['subject'] and nm['preview_text']==e['preheader']
            # Klaviyo clones library templates into flow-owned template IDs.
            owned=fetch('/templates/'+nm['template_id']+'/')['data']['attributes']
            assert normalized(owned['html'])==normalized((ROOT/e['html_file']).read_text(encoding='utf-8')),e['key']
            for field in ['smart_sending_enabled','transactional','additional_filters','add_tracking_params','custom_tracking_params']:
                assert nm[field]==om[field],(fid,field)
        report['flows'].append({'source_id':fid,'draft_id':new['id'],'draft_status_verified':True,'messages':len(new_actions),'timing_triggers_filters_preserved':True})
        report['originals'].append({'id':fid,'definition_unchanged':True,'status_unchanged':True})
        print('Verified flow',fid,'->',new['id'],flush=True)
    def original_template_check(mid):
        old=json.loads((ROOT/'backup'/f'message-template-{mid}.json').read_text(encoding='utf-8'))['data']
        now=fetch('/flow-messages/'+mid+'/template/')['data']
        assert old['id']==now['id'] and old['attributes']['html']==now['attributes']['html'],mid
        return mid
    with ThreadPoolExecutor(max_workers=4) as pool:report['unchanged_original_message_templates']=list(pool.map(original_template_check,by_source))
    assert len(report['templates'])==49 and sum(f['messages'] for f in report['flows'])==32
    (ROOT/'remote-qa.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS: 49 exact template matches, 9 draft flows / 32 draft messages, original definitions and templates unchanged.')

if __name__=='__main__':main()
