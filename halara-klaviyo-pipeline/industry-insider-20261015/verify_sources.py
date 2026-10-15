"""Refresh email destinations using mandatory CelesteQAbot traffic tagging."""
import json
import re
from pathlib import Path
import requests
import yaml
from bs4 import BeautifulSoup
from inventory import ROOT, session, get, save

def main():
    cfg = yaml.safe_load((ROOT.parent / 'links.yaml').read_text(encoding='utf-8'))
    s = requests.Session()
    s.headers['User-Agent'] = 'CelesteEmailQA (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
    results = []
    urls = [cfg['featured_products']['ultrasculpt']['href'], cfg['featured_products']['classic_scrunch']['href'], cfg['collections']['leggings'], cfg['collections']['best_sellers'], cfg['pages']['size_chart'], cfg['pages']['reviews'], cfg['pages']['contact'], cfg['pages']['track_order'],cfg['pages']['story'],cfg['policies']['returns'],'https://celestelamour.com/policies/shipping-policy']
    for ix,url in enumerate(urls):
        r=s.get(url, timeout=35)
        soup=BeautifulSoup(r.text,'html.parser')
        for e in soup(['script','style','nav','header','footer']): e.decompose()
        main=soup.find('main') or soup
        text=main.get_text(' ',strip=True)
        (ROOT/'backup'/f'destination-{ix}.txt').write_text(text,encoding='utf-8')
        results.append({'url':url,'final_url':r.url,'status':r.status_code,'title':soup.title.get_text() if soup.title else '', 'text_file':f'destination-{ix}.txt'})
        if '/products/' in url:
            jr=s.get(url+'.js',timeout=30)
            if jr.ok: save(f'product-{ix}.json',jr.json())
        print(ix,r.status_code,r.url,flush=True)
    for key in ['logo','product','side_green','lifestyle_back','workout']:
        r=s.get(cfg['images'][key],timeout=30)
        results.append({'image':key,'url':cfg['images'][key],'status':r.status_code,'bytes':len(r.content)})
        if r.ok:
            (ROOT/'assets').mkdir(exist_ok=True)
            (ROOT/'assets'/f'{key}.{ "png" if key=="logo" else "jpg"}').write_bytes(r.content)
    save('destination-checks.json',results)
    k=session(); k.headers['revision']='2026-07-15'
    save('sent-campaign-template.json',get(k,'/campaign-messages/01M1DEHM5QKPF5X3EKQ4F8YDPK/template/'))

if __name__=='__main__': main()
