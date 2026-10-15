"""Read back the standalone draft, check public links and save Klaviyo's preview."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from inventory import session, get

def normalized(markup):
    soup = BeautifulSoup(markup, 'html.parser')
    for style in soup.find_all('style'):
        style.string = re.sub(r'\s+', '', style.get_text())
    return re.sub(r'<!doctype html>\s*', '<!DOCTYPE html>', str(soup), flags=re.I).strip()

def main():
    receipt = json.loads((ROOT/'receipt.json').read_text(encoding='utf-8'))
    s = session()
    s.headers['revision'] = '2026-07-15'
    a = get(s, '/templates/'+receipt['id']+'/')['data']['attributes']
    local = (ROOT/'welcome04.html').read_text(encoding='utf-8')
    assert normalized(a['html']) == normalized(local)
    assert a['text'] == (ROOT/'welcome04.txt').read_text(encoding='utf-8')
    soup = BeautifulSoup(local, 'html.parser')
    http = requests.Session()
    http.headers['User-Agent'] = 'CelesteEmailQA (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
    results = []
    for url in sorted({a['href'] for a in soup.find_all('a') if a['href'].startswith('https://')}):
        r = http.get(url, timeout=40)
        assert r.status_code == 200, (url, r.status_code)
        results.append({'url':url,'status':r.status_code})
    screenshot = a.get('screenshot_url')
    saved = False
    if screenshot:
        host = urlparse(screenshot).hostname
        assert host.endswith('.amazonaws.com') or host.endswith('.klaviyo.com'), host
        r = http.get(screenshot, timeout=60)
        assert r.ok and r.headers.get('Content-Type','').startswith('image/')
        (ROOT/'welcome04-klaviyo-preview.png').write_bytes(r.content)
        saved = True
    report = {'template_id':receipt['id'],'remote_html_matches':True,'remote_text_matches':True,
              'bytes':len(local.encode()),'images_with_alt':len(soup.find_all('img')),
              'public_links':results,'klaviyo_preview_saved':saved,
              'scope':'Standalone review draft; no flow activation or email send.',
              'limitations':['Browser and Klaviyo render checks only; no inbox-client delivery test.','Checkout offer redemption not exercised.']}
    (ROOT/'qa.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'template_id':receipt['id'],'remote_match':True,'links_passed':len(results),'preview_saved':saved}))

if __name__ == '__main__':
    main()
