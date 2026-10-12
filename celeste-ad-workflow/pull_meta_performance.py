"""Read-only Meta brief research. Credentials stay in the existing local configuration."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
config = {}
for line in (ROOT.parent / 'BrandSearch-pipeline' / '.env').read_text(encoding='utf-8-sig').splitlines():
    if '=' in line and not line.lstrip().startswith('#'):
        k, v = line.split('=', 1)
        config[k.strip()] = v.strip().strip('\"').strip("'")
account = config['META_AD_ACCOUNT_ID']
account = account if account.startswith('act_') else 'act_' + account
base = 'https://graph.facebook.com/' + config.get('GRAPH_VERSION', 'v21.0')
headers = {'Authorization': 'Bearer ' + config['META_ACCESS_TOKEN']}

def get(path, params):
    try:
        response = requests.get(base + '/' + path, params=params, headers=headers, timeout=60)
    except requests.RequestException:
        raise RuntimeError('Meta network request failed; URL and credentials suppressed') from None
    body = response.json()
    if response.status_code != 200:
        error = body.get('error', {})
        raise RuntimeError('Meta API error code %s: %s' % (error.get('code'), error.get('message', '')[:300]))
    return body

def pages(path, params):
    result = []
    while True:
        body = get(path, params)
        result.extend(body.get('data', []))
        if not body.get('paging', {}).get('next'):
            return result
        cursor = body.get('paging', {}).get('cursors', {}).get('after')
        if not cursor:
            raise RuntimeError('Pagination incomplete: missing cursor')
        params = dict(params, after=cursor)

window = {'since': '2026-08-22', 'until': '2026-10-12'}
fields = 'spend,impressions,reach,frequency,clicks,inline_link_clicks,actions,action_values,purchase_roas'
def insights(level='account', **extra):
    ids = {'campaign': ',campaign_id,campaign_name', 'ad': ',campaign_id,campaign_name,adset_id,adset_name,ad_id,ad_name'}.get(level, '')
    return pages(account + '/insights', dict(level=level, fields=fields+ids, time_range=json.dumps(window), limit=500, action_report_time='impression', use_unified_attribution_setting='true', **extra))

out = {'fetched_at_utc': datetime.now(timezone.utc).isoformat(), 'window': window,
       'method': 'Meta Graph API GET only; ad-set unified attribution; impression-time reporting; final date partial',
       'account': get(account, {'fields':'id,name,currency,timezone_name,account_status'})}
jobs = {'total': lambda: insights(), 'daily': lambda: insights(time_increment=1),
        'campaigns': lambda: insights('campaign'), 'ads': lambda: insights('ad'),
        'age_gender': lambda: insights(breakdowns='age,gender'),
        'adsets': lambda: pages(account+'/adsets', {'fields':'id,name,campaign_id,status,effective_status,optimization_goal,attribution_spec,daily_budget,targeting', 'limit':100})}
with ThreadPoolExecutor(max_workers=3) as pool:
    futures = {k: pool.submit(fn) for k, fn in jobs.items()}
    for key, future in futures.items():
        try:
            out[key] = future.result()
            print(key, 'rows', len(out[key]), flush=True)
        except Exception as exc:
            out[key] = {'error': str(exc)}
            print(key, 'failed', str(exc), flush=True)
(ROOT/'sources'/'meta-performance-2026-08-22_to_2026-10-12.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
print(json.dumps({'account':out['account'], 'total':out['total']}), flush=True)
