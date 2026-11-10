"""Check whether Shopify permits V10 draft variants in a fresh, bot-labelled cart.

Never places an order; removes only lines created by this probe.
"""
from pathlib import Path
import json
import uuid
import time
import requests

ROOT = Path(__file__).resolve().parents[1]
UA = 'Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
session = requests.Session()
session.headers.update({'User-Agent': UA, 'Accept': 'application/json'})
access = json.loads((ROOT / 'access.private.json').read_text(encoding='utf-8-sig'))
url = access.get('v10_preview_url') or access.get('preview_url') or access.get('url')
group = 'v10qa_' + uuid.uuid4().hex
result = {'product_id': '8057659490355', 'isolated_session': True, 'order_placed': False}

def read_cart():
    # Shopify can intermittently return a non-JSON challenge/error document.
    # Never treat that as a cart or hide the missing verification.
    statuses = []
    for attempt in range(3):
        response = session.get('https://celestelamour.com/cart.js', timeout=30)
        statuses.append(response.status_code)
        try:
            data = response.json()
            if response.ok and isinstance(data.get('items'), list):
                return data
        except (ValueError, AttributeError):
            pass
        time.sleep(0.5 * (attempt + 1))
    raise RuntimeError('Cart read was not JSON; response statuses: ' + str(statuses))
try:
    preview = session.get(url, timeout=60)
    result['preview_status'] = preview.status_code
    items = [{'id': 45292178178099, 'quantity': 1,
              'properties': {'_clx_v10_bundle': group, '_clx_v10_tier': '1',
                             '_clx_v10_slot': str(i), '_sb_set': group,
                             '_sb_pair': str(i + 1)}} for i in range(2)]
    response = session.post('https://celestelamour.com/cart/add.js', json={'items': items}, timeout=40)
    result['add_status'] = response.status_code
    data = response.json()
    result['message'] = {k: data[k] for k in ('status', 'message', 'description') if k in data}
    if response.ok:
        cart = read_cart()
        ours = [i for i in cart['items'] if i.get('properties', {}).get('_clx_v10_bundle') == group]
        result['added_lines'] = len(ours)
        result['added_quantity'] = sum(i['quantity'] for i in ours)
        result['added_total'] = sum(i['final_line_price'] for i in ours)
    else:
        result['cart_add_success'] = False
except Exception as error:
    result['probe_error'] = str(error)
finally:
    try:
        cart = read_cart()
        updates = {i['key']: 0 for i in cart['items']
                   if i.get('properties', {}).get('_clx_v10_bundle') == group}
        if updates:
            session.post('https://celestelamour.com/cart/update.js', json={'updates': updates}, timeout=30).raise_for_status()
        final = read_cart()
        result['own_lines_remaining'] = sum(i['quantity'] for i in final['items']
            if i.get('properties', {}).get('_clx_v10_bundle') == group)
    except Exception as error:
        result['own_lines_remaining'] = None
        result['cleanup_verification_error'] = str(error)
    (Path(__file__).parent / 'draft-availability.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
