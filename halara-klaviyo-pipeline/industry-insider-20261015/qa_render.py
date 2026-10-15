"""Render drafts with synthetic events; sends no email."""
import json
from inventory import ROOT, session
from push_drafts import post

def main():
    s=session();s.headers['revision']='2026-07-15'
    es=json.loads((ROOT/'creative-manifest.json').read_text(encoding='utf-8'))
    state=json.loads((ROOT/'klaviyo-receipts.json').read_text(encoding='utf-8'))
    out=ROOT/'rendered';out.mkdir(exist_ok=True)
    sample={'Name':'Sculpt Scrunch Pocket Legging','Product Name':'Sculpt Scrunch Pocket Legging','Variant Name':'Black / M','URL':'https://celestelamour.com/collections/leggings','ImageURL':'','extra':{'checkout_url':'https://celestelamour.com/collections/leggings','line_items':[{'product':{'title':'Sculpt Scrunch Pocket Legging','images':[]},'variant_title':'Black / M','quantity':1},{'product':{'title':'Second sample item','images':[]},'variant_title':'Green / L','quantity':2}]}}
    report=[]
    for e in es:
        if e['key'] not in state['templates']:continue
        for variant in (['sample','empty'] if e['dynamic'] else ['sample']):
            body={'data':{'type':'template','id':state['templates'][e['key']]['id'],'attributes':{'context':{'event':sample if variant=='sample' else {},'person':{'first_name':'Preview'},'organization':{'name':'Celeste L’Amour','full_address':'Sample address — preview only'}}}}}
            result=post(s,'/template-render/',body)
            attrs=result['data']['attributes'];markup=attrs['html']
            assert '{{' not in markup and '{%' not in markup, e['key']
            assert 'FRE100' not in markup
            if e['dynamic']=='checkout' and variant=='sample':assert 'Second sample item' in markup
            (out/f"{e['key']}-{variant}.html").write_text(markup,encoding='utf-8')
            report.append({'key':e['key'],'variant':variant,'rendered':True,'bytes':len(markup.encode())})
            print('Rendered',e['key'],variant,flush=True)
    (ROOT/'render-qa.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

if __name__=='__main__':main()
