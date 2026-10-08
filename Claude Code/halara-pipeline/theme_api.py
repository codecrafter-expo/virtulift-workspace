"""Shopify theme asset pull/push over REST Admin API."""
import os, sys, json, time, base64, pathlib, urllib.parse
import requests
import halara_common as hc

SHOP, TOKEN = hc.require_env('SHOPIFY_SHOP', 'SHOPIFY_ADMIN_TOKEN')
VER = os.environ.get('SHOPIFY_API_VERSION', '2024-10')
BASE = f"https://{SHOP}/admin/api/{VER}"
H = {"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"}

def _req(method, path, **kw):
    for attempt in range(6):
        r = requests.request(method, BASE + path, headers=H, timeout=90, **kw)
        if r.status_code == 429:
            time.sleep(float(r.headers.get('Retry-After', 2))); continue
        if r.status_code >= 500:
            time.sleep(2 * (attempt + 1)); continue
        if r.status_code >= 400:
            raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:800]}")
        time.sleep(0.32)
        return r.json()
    raise RuntimeError(f"{method} {path} exhausted retries")

def list_themes():
    return _req('GET', '/themes.json')['themes']

def list_assets(theme_id):
    return _req('GET', f'/themes/{theme_id}/assets.json')['assets']

def get_asset(theme_id, key):
    qs = urllib.parse.urlencode({'asset[key]': key})
    return _req('GET', f'/themes/{theme_id}/assets.json?{qs}')['asset']

def put_asset(theme_id, key, value=None, attachment=None):
    a = {'key': key}
    if attachment is not None: a['attachment'] = attachment
    else: a['value'] = value
    return _req('PUT', f'/themes/{theme_id}/assets.json', data=json.dumps({'asset': a}).encode('utf-8'))['asset']

def delete_asset(theme_id, key):
    qs = urllib.parse.urlencode({'asset[key]': key})
    return _req('DELETE', f'/themes/{theme_id}/assets.json?{qs}')

TEXT_EXT = {'.liquid', '.json', '.js', '.css', '.scss', '.txt', '.md', '.map', '.svg'}

def pull(theme_id, outdir):
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    assets = list_assets(theme_id)
    meta = []
    for i, a in enumerate(assets, 1):
        key = a['key']; ext = pathlib.Path(key).suffix.lower()
        meta.append({'key': key, 'size': a.get('size'), 'updated_at': a.get('updated_at')})
        if ext not in TEXT_EXT:
            continue
        try:
            full = get_asset(theme_id, key)
        except Exception as e:
            print(f"  !! {key}: {e}"); continue
        p = out / key; p.parent.mkdir(parents=True, exist_ok=True)
        if full.get('value') is not None:
            p.write_text(full['value'], encoding='utf-8')
        elif full.get('attachment'):
            p.write_bytes(base64.b64decode(full['attachment']))
        if i % 25 == 0: print(f"  ...{i}/{len(assets)}")
    (out / '_assets_index.json').write_text(json.dumps(meta, indent=1), encoding='utf-8')
    print(f"pulled {len(assets)} asset records -> {out}")
    return meta

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'themes'
    if cmd == 'themes':
        for t in list_themes(): print(f"{t['id']}\t{t['role']:12s}\t{t['name']}")
    elif cmd == 'pull':
        pull(int(sys.argv[2]), sys.argv[3])
    elif cmd == 'ls':
        for a in list_assets(int(sys.argv[2])): print(f"{a.get('size',0):>9}\t{a['key']}")
