"""Read-only Klaviyo email inventory. Credentials stay in the existing .env."""
import json
import os
import time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
BASE = 'https://a.klaviyo.com/api'

def session():
    env = {}
    for line in (ROOT.parent / '.env').read_text(encoding='utf-8-sig').splitlines():
        if line.strip() and not line.lstrip().startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            env[key.strip()] = value.strip().strip('\"').strip("'")
    s = requests.Session()
    s.headers.update({'Authorization': 'Klaviyo-API-Key ' + (env.get('KLAVIYO_API_KEY') or os.environ['KLAVIYO_API_KEY']), 'revision': '2024-10-15', 'accept': 'application/vnd.api+json'})
    return s

def get(s, path, params=None):
    url = path if path.startswith(BASE) else BASE + path
    assert url.startswith(BASE + '/')
    for attempt in range(5):
        r = s.get(url, params=params, timeout=40)
        if r.status_code == 429:
            time.sleep(min(float(r.headers.get('Retry-After', 3)), 30))
            continue
        if not r.ok:
            raise RuntimeError(f'Klaviyo GET {path}: HTTP {r.status_code}')
        return r.json()
    raise RuntimeError('Klaviyo rate limit exhausted')

def pages(s, path, params=None):
    out = []
    while path:
        data = get(s, path, params)
        out.extend(data.get('data', []))
        path = data.get('links', {}).get('next')
        params = None
    return out

def save(name, data):
    (ROOT / 'backup').mkdir(exist_ok=True)
    (ROOT / 'backup' / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')

def main():
    s = session()
    flows = pages(s, '/flows/')
    save('flows.json', flows)
    summary = []
    for f in flows:
        fid = f['id']
        actions = pages(s, f'/flows/{fid}/flow-actions/')
        save(f'actions-{fid}.json', actions)
        messages = []
        for a in actions:
            if a['attributes'].get('action_type') != 'SEND_EMAIL':
                continue
            for m in pages(s, f"/flow-actions/{a['id']}/flow-messages/"):
                messages.append(m)
                template = get(s, f"/flow-messages/{m['id']}/template/")
                save(f"message-template-{m['id']}.json", template)
        save(f'messages-{fid}.json', messages)
        summary.append({'id':fid, 'name':f['attributes']['name'], 'status':f['attributes']['status'], 'messages':[{'id':m['id'], **m['attributes']} for m in messages]})
        print(fid, f['attributes']['status'], len(messages), 'email messages', flush=True)
    save('summary.json', summary)
    templates = pages(s, '/templates/')
    save('templates.json', templates)
    campaigns = pages(s, '/campaigns/', {'filter':'equals(messages.channel,"email")'})
    save('campaigns.json', campaigns)
    print('Templates:',len(templates),'Email campaigns:',len(campaigns))

if __name__ == '__main__':
    main()
