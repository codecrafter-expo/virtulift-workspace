# -*- coding: utf-8 -*-
"""
Push the cross-sell rail build to the LIVE theme. Owner approved 2026-10-06.

Files, in the order they must go:
  1. assets/hl-quick.js                  (already live - a concurrent session's push_live.py
                                          sent it on 2026-10-06; written only if it differs)
  2. assets/hl-pdp-parity.css            the card's real type controller
  3. sections/pdp-cross-sell-tabs.liquid markup + section CSS
  --- let the section schema compile ---
  4. templates/product.buy-2-get-1-free.json
  5. templates/product.tc-pack.json      settings only, MERGED into whatever live holds

Sections before templates, because Shopify silently drops template settings whose section
schema it has not finished compiling (cart.json lost 5 settings that way on 2026-10-05).

DRIFT GATE. For each asset, live must currently match either the pinned pre-patch baseline or
the patched output. Anything else means a third party changed the file since this build started
and the push is refused rather than clobbering it.

    python golive_xsell.py --check     # drift report only, writes nothing
    python golive_xsell.py             # push
    python golive_xsell.py --restore   # put live-backup-xsell/ back
"""
import io, json, os, sys, time, hashlib, urllib.request, urllib.parse

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ASSETS = [
    # (theme key,                            baseline,                           patched)
    ('assets/hl-quick.js',                   'xsell-base/assets/hl-quick.js',     'new/assets/hl-quick.js'),
    ('assets/hl-pdp-parity.css',             'xsell-base/assets/hl-pdp-parity.css', 'new/assets/hl-pdp-parity.css'),
    ('sections/pdp-cross-sell-tabs.liquid',  'live/sections/pdp-cross-sell-tabs.liquid', 'new/sections/pdp-cross-sell-tabs.liquid'),
    # the PDP's whole stylesheet - only the two mobile .pdp-size-chart-table rules change
    ('snippets/celeste-pdp-new-styles.liquid', 'xsell-base/snippets/celeste-pdp-new-styles.liquid', 'new/snippets/celeste-pdp-new-styles.liquid'),
    # the quantity-break / "Choose your offer" widget - markup, CSS and JS in one file.
    # Source of truth is Desktop/celeste-qty-break/theme/snippets/; xsell-base holds the
    # pre-patch copy taken from it, which matched live byte-for-byte.
    ('snippets/clx-qty-break.liquid', 'xsell-base/snippets/clx-qty-break.liquid', 'new/snippets/clx-qty-break.liquid'),
]
TEMPLATES = ['templates/product.buy-2-get-1-free.json', 'templates/product.tc-pack.json']
SECTION_TYPE = 'pdp-cross-sell-tabs'
SETTINGS = {
    'card_title_font_size': 12,
    'card_price_font_size': 12,
    'card_promo_font_size': 10.5,
    'sale_price_color': '#666666',
    'compare_at_price_color': '#666666',
    'swatch_limit': 4,
    'swatch_limit_mobile': 3,
}
BACKUP = 'live-backup-xsell'
# What THIS script last wrote to live. Without it the gate has only two states - baseline and
# the current build - so the moment a second change is built on top of a shipped one, our own
# previous deploy looks like a third-party edit and every later push is refused. push_live.py
# learned the same lesson; this is its deployed/ snapshot under another name.
DEPLOYED = 'deployed-xsell'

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


def rd(p):
    return io.open(p, encoding='utf-8', newline='').read()


def wrf(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, 'w', encoding='utf-8', newline='').write(s)


def get(tid, key):
    return call('GET', '%s/themes/%s/assets.json?asset[key]=%s'
                % (API, tid, urllib.parse.quote(key)))['asset']['value']


def put(tid, key, value):
    call('PUT', '%s/themes/%s/assets.json' % (API, tid),
         {'asset': {'key': key, 'value': value}})


live = [t for t in call('GET', '%s/themes.json' % API)['themes'] if t['role'] == 'main'][0]
TID = live['id']
print('LIVE theme: %s  %s\n' % (TID, live['name']))

mode = 'check' if '--check' in sys.argv else ('restore' if '--restore' in sys.argv else 'push')

# ----------------------------------------------------------------- restore
if mode == 'restore':
    n = 0
    for key in [a[0] for a in ASSETS] + TEMPLATES:
        p = os.path.join(BACKUP, key)
        if not os.path.exists(p):
            print('  no backup for %s' % key)
            continue
        put(TID, key, rd(p))
        time.sleep(1.2)
        print('  restored %s' % key)
        n += 1
    print('\n%d file(s) restored.' % n)
    sys.exit(0)

# ----------------------------------------------------------------- drift gate
plan = []
blocked = False
for key, base_p, new_p in ASSETS:
    now = get(TID, key)
    base, new = rd(base_p), rd(new_p)
    dep_p = os.path.join(DEPLOYED, key)
    dep = rd(dep_p) if os.path.exists(dep_p) else None
    if now == new:
        state, action = 'already the patched build', 'skip'
    elif now == base:
        state, action = 'pre-patch baseline', 'WRITE'
    elif dep is not None and now == dep:
        state, action = 'our own last deploy', 'WRITE'
    else:
        state, action = '*** UNRECOGNISED - third party edit since this build started ***', 'REFUSE'
        blocked = True
    print('  %-40s live=%s base=%s new=%s  %-52s %s'
          % (key, h(now), h(base), h(new), state, action))
    plan.append((key, now, new, action))

if blocked:
    sys.exit('\nREFUSED: at least one live file is neither the baseline nor our build. '
             'Re-pull it, rebase the patch, and re-run.')

if mode == 'check':
    print('\n--check: nothing written.')
    sys.exit(0)

# ----------------------------------------------------------------- backup
for key, now, _new, _a in plan:
    wrf(os.path.join(BACKUP, key), now)
for key in TEMPLATES:
    wrf(os.path.join(BACKUP, key), get(TID, key))
print('\nbacked up %d file(s) to %s/' % (len(plan) + len(TEMPLATES), BACKUP))

# ----------------------------------------------------------------- assets + section
print('\nassets and section:')
for key, _now, new, action in plan:
    if action == 'skip':
        print('  %-40s unchanged' % key)
        continue
    put(TID, key, new)
    # The asset GET lags the PUT - observed on BOTH the staging and the live push: the write
    # had landed and the very next read still returned the previous body. Polling, not a longer
    # fixed sleep: a one-shot check aborted a push that had in fact succeeded, leaving live
    # half-applied (new parity CSS against the old section markup).
    back, ok = None, False
    for attempt in range(8):
        time.sleep(2.0)
        back = get(TID, key)
        if back == new:
            ok = True
            break
    print('  %-40s wrote %s  read back %s  %s (after %ds)'
          % (key, h(new), h(back), 'OK' if ok else '*** MISMATCH ***', (attempt + 1) * 2))
    if not ok:
        sys.exit('ABORT: %s did not read back clean after 16s. Run --restore.' % key)
    wrf(os.path.join(DEPLOYED, key), new)   # remember what we shipped, for the next build's gate

print('\nwaiting 8s for the section schema to compile before touching templates...')
time.sleep(8)

# ----------------------------------------------------------------- templates
print('\ntemplates:')
failed = False
for key in TEMPLATES:
    doc = json.loads(get(TID, key))
    sids = [s for s, v in doc.get('sections', {}).items() if v.get('type') == SECTION_TYPE]
    if not sids:
        print('  %-46s no %s section, skipped' % (key, SECTION_TYPE))
        continue
    existing = doc['sections'][sids[0]].get('settings', {})
    before = len(existing)
    expect = before + len([k for k in SETTINGS if k not in existing])
    # Already applied on an earlier run? Then do not rewrite the file. A no-op PUT still
    # replaces the whole template, which would silently clobber any setting another session
    # changed in the meantime - a real risk here, since a second session edits this store.
    if all(existing.get(k) == v for k, v in SETTINGS.items()):
        print('  %-46s already correct, not rewritten' % key)
        continue
    for sid in sids:
        doc['sections'][sid].setdefault('settings', {}).update(SETTINGS)
    put(TID, key, json.dumps(doc, indent=2, ensure_ascii=False))
    time.sleep(2.0)
    st = json.loads(get(TID, key))['sections'][sids[0]].get('settings', {})
    bad = {k: (v, st.get(k)) for k, v in SETTINGS.items() if st.get(k) != v}
    ok = (len(st) == expect) and not bad
    print('  %-46s settings %d -> %d (expect %d)  %s'
          % (key, before, len(st), expect, 'OK' if ok else '*** FAILED ***'))
    for k, (want, got) in bad.items():
        print('      %-26s want=%r got=%r' % (k, want, got))
    if not ok:
        failed = True

print('\nrollback:  python golive_xsell.py --restore')
sys.exit(1 if failed else 0)
