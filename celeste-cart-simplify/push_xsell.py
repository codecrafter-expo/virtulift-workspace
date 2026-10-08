# -*- coding: utf-8 -*-
"""
Push the cross-sell quick-view build to a STAGING theme.

Refuses any theme whose role is not `unpublished` - see the standing order in
~/.claude memory: never publish or write to a Celeste live theme unasked.

    python push_xsell.py 146180571187          # push
    python push_xsell.py 146180571187 --check  # read back and compare only
"""
import io, json, sys, time, urllib.request, urllib.parse, hashlib
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

FILES = ['assets/hl-quick.js', 'assets/hl-pdp-parity.css', 'sections/pdp-cross-sell-tabs.liquid',
         'snippets/celeste-pdp-new-styles.liquid', 'snippets/clx-qty-break.liquid']

env = {}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env', encoding='utf-8'):
    line = line.strip()
    if line and not line.startswith('#') and '=' in line:
        k, v = line.split('=', 1)
        env[k.strip()] = v.strip()
SHOP, TOKEN = env['SHOPIFY_SHOP'], env['SHOPIFY_ADMIN_TOKEN']
API = 'https://%s/admin/api/2024-10' % SHOP


def call(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method,
                               headers={'X-Shopify-Access-Token': TOKEN,
                                        'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r))


def h(s):
    return hashlib.sha1(s.encode('utf-8')).hexdigest()[:10]


def get_asset(tid, key):
    u = '%s/themes/%s/assets.json?asset[key]=%s' % (API, tid, urllib.parse.quote(key))
    return call('GET', u)['asset'].get('value')


tid = sys.argv[1]
check_only = '--check' in sys.argv

themes = {str(t['id']): t for t in call('GET', '%s/themes.json' % API)['themes']}
t = themes.get(str(tid))
if not t:
    sys.exit('theme %s not found' % tid)
print('target: %s  role=%s  %s' % (t['id'], t['role'], t['name']))
if t['role'] != 'unpublished':
    sys.exit('REFUSED: role is %r, not "unpublished". This script never writes a live theme.' % t['role'])

for key in FILES:
    local = io.open('new/' + key, encoding='utf-8', newline='').read()
    if not check_only:
        call('PUT', '%s/themes/%s/assets.json' % (API, tid),
             {'asset': {'key': key, 'value': local}})
    # Shopify's asset GET lags its PUT - poll rather than trust one read. A single check
    # reported a false mismatch on both the staging and the live push.
    remote, ok = None, False
    for _ in range(8):
        time.sleep(2.0)
        remote = get_asset(tid, key)
        ok = (remote == local)
        if ok or check_only:
            break
    print('  %-42s local=%s remote=%s %s'
          % (key, h(local), h(remote or ''), 'OK' if ok else '*** MISMATCH ***'))
    if not ok and not check_only:
        sys.exit(1)

print('\npreview: https://celestelamour.com/products/'
      'ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=%s' % tid)
