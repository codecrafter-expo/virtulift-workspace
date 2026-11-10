"""V10 draft browser integration QA with MOCKED cart transport only.

Loads the real draft PDP/assets as CelesteQAbot. Every cart endpoint is intercepted;
all checkout navigations and unmatched cart writes are blocked. Fixture pricing is
not evidence that a Shopify Function or checkout has actually charged these prices.
"""
from pathlib import Path
from urllib.parse import urlparse
import copy
import json
import re
import sys
import time

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'qa-mocked'
sys.path.insert(0, str(ROOT.parent / 'compact-refinement'))
from qa_refinement import UA, dismiss, main_gallery  # noqa: E402

R = {'mode': 'MOCKED cart transport against real draft UI; not live Shopify pricing validation',
     'checks': [], 'cart_requests': [], 'blocked_requests': [], 'page_errors': [],
     'untagged_store_requests': [], 'captures': [], 'fatal_error': None, 'real_cart_writes_sent': 0}
TOTALS = {1: 6495, 2: 11495, 3: 15995}
ROLES = ['paid', 'free', 'paid2', 'free2', 'paid3', 'free3']


def check(name, success, detail=None):
    R['checks'].append({'name': name, 'passed': bool(success), 'detail': detail})
    print(('PASS: ' if success else 'FAIL: ') + name, flush=True)
    (OUT / 'results.json').write_text(json.dumps(R, indent=2), encoding='utf-8')


class MockCart:
    def __init__(self):
        self.variants = {}
        self.image = None
        self.requests = []
        self.reset()

    def reset(self):
        self.items = [{'key': 'unrelated:keep', 'id': 999, 'variant_id': 999, 'product_id': 999,
                       'quantity': 1, 'price': 2000, 'original_price': 2000, 'final_price': 2000,
                       'line_price': 2000, 'original_line_price': 2000, 'final_line_price': 2000,
                       'product_title': 'QA unrelated item - preserved', 'title': 'QA unrelated item - preserved',
                       'handle': 'qa-unrelated-item', 'variant_title': 'Default', 'properties': {},
                       'options_with_values': [], 'image': None}]
        self.requests = []

    def cart(self):
        return {'token': 'MOCKED-NOT-A-SHOPIFY-CART', 'currency': 'USD', 'items': copy.deepcopy(self.items),
                'item_count': sum(i['quantity'] for i in self.items),
                'total_price': sum(i['final_line_price'] for i in self.items),
                'items_subtotal_price': sum(i['final_line_price'] for i in self.items),
                'original_total_price': sum(i['original_line_price'] for i in self.items),
                'total_discount': sum(i['original_line_price']-i['final_line_price'] for i in self.items),
                'cart_level_discount_applications': [], 'requires_shipping': True, 'attributes': {}, 'note': None}

    def route(self, route):
        req = route.request
        parsed = urlparse(req.url)
        if parsed.hostname in ('celestelamour.com', '5k20rb-1r.myshopify.com'):
            if 'CelesteQAbot' not in req.headers.get('user-agent', ''):
                R['untagged_store_requests'].append(parsed.path)
        if re.search(r'/checkouts?(?:[/.]|$)', parsed.path):
            R['blocked_requests'].append({'path': parsed.path, 'method': req.method, 'resource_type':req.resource_type})
            route.abort('blockedbyclient')
            return
        if re.search(r'/cart(?:[/.]|$)', parsed.path) and parsed.path.endswith('.js'):
            body = req.post_data_json if req.post_data else None
            call = {'path': parsed.path, 'method': req.method, 'body': body}
            self.requests.append(call)
            R['cart_requests'].append(copy.deepcopy(call))
            if parsed.path.endswith('/cart/add.js'):
                assert req.method == 'POST' and isinstance(body.get('items'), list), 'Unexpected add format'
                items = body['items']
                n = len(items) // 2
                assert n in TOTALS and len(items) == n*2
                added = []
                for slot, item in enumerate(items):
                    v = self.variants[str(item['id'])]
                    prop = item['properties']
                    assert item['quantity'] == 1 and int(prop['_clx_v10_slot']) == slot
                    cents = 0 if slot % 2 else TOTALS[n] // n + (1 if slot//2 < TOTALS[n] % n else 0)
                    line = {'key': str(item['id']) + ':' + prop['_clx_v10_bundle'] + ':' + str(slot),
                            'id': item['id'], 'variant_id': item['id'], 'product_id': 8057659490355,
                            'quantity': 1, 'price': 6495, 'original_price': 6495, 'final_price': cents,
                            'line_price': 6495, 'original_line_price': 6495, 'final_line_price': cents,
                            'product_title': 'UltraSculpt High-Waisted Tummy Control Leggings V10.0',
                            'title': 'UltraSculpt High-Waisted Tummy Control Leggings V10.0',
                            'handle': 'ultrasculpt-high-waisted-tummy-control-leggings-v10-0',
                            'variant_title': ' / '.join(v['options']), 'properties': prop,
                            'options_with_values': [{'name': name, 'value': value} for name, value in zip(['Color', 'Length', 'Size'], v['options'])],
                            'image': self.image}
                    self.items.append(line)
                    added.append(line)
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'items': added}))
            elif parsed.path.endswith('/cart/update.js'):
                if body and 'updates' in body:
                    for key, value in body['updates'].items():
                        assert value == 0 and key != 'unrelated:keep', 'Unexpected unrelated cart change'
                        self.items = [i for i in self.items if i['key'] != key]
                route.fulfill(status=200, content_type='application/json', body=json.dumps(self.cart()))
            elif parsed.path.endswith('/cart.js'):
                route.fulfill(status=200, content_type='application/json', body=json.dumps(self.cart()))
            else:
                R['blocked_requests'].append(call)
                route.abort('blockedbyclient')
            return
        if re.search(r'/cart(?:[/.]|$)', parsed.path) and req.method not in ('GET', 'HEAD', 'OPTIONS'):
            R['blocked_requests'].append({'path': parsed.path, 'method': req.method})
            route.abort('blockedbyclient')
            return
        route.continue_()


def select_tier(page, n):
    dismiss(page)
    page.locator(f'label.v10-offer-option:has(input[value="{n}"])').click()
    page.wait_for_timeout(150)


def selected(page, n, fixture):
    colours = [page.locator(f'[data-clx-picked="{role}"]:visible').inner_text().strip() for role in ROLES[:n*2]]
    fit = page.locator('.clx-v10 .pdp-option-selector.active').evaluate_all('es=>Object.fromEntries(es.map(e=>[e.dataset.optionPosition,e.dataset.optionValue]))')
    expect = []
    for colour in colours:
        matches = [v for v in fixture.variants.values() if v.get('option1') == colour and v.get('option2') == fit.get('2') and v.get('option3') == fit.get('3')]
        assert len(matches) == 1, 'Selected colour/fit did not resolve to exactly one variant'
        expect.append(matches[0]['id'])
    return colours, fit, expect


def capture(page, name):
    page.add_style_tag(content='#PBarNextFrame,#shopify-preview-bar,shopify-preview-bar,iframe#preview-bar-iframe{visibility:hidden!important}')
    page.evaluate('''()=>{let e=document.getElementById('mocked-qa-label');if(!e){e=document.createElement('div');e.id='mocked-qa-label';e.textContent='QA: MOCKED CART — NOT LIVE PRICING';e.style.cssText='position:fixed;top:0;left:0;right:0;z-index:2147483647;background:#fff4ce;color:#632;font:700 11px Arial;text-align:center;padding:3px;pointer-events:none';document.body.append(e)}}''')
    page.screenshot(path=str(OUT/name))
    R['captures'].append(name)


def main():
    OUT.mkdir(exist_ok=True)
    access = json.loads((ROOT.parent/'access.private.json').read_text(encoding='utf-8-sig'))
    url = access.get('v10_preview_url') or access.get('preview_url') or access.get('url')
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)
        for width in ((1440,) if '--desktop-only' in sys.argv else (393, 1440)):
            fixture = MockCart()
            context = browser.new_context(viewport={'width':width,'height':900}, user_agent=UA,
                                          is_mobile=width<768, has_touch=width<768, service_workers='block')
            context.route('**/*', fixture.route)
            context.route('**/shop.app/**', lambda r:r.abort())
            page = context.new_page()
            page.on('pageerror', lambda e:R['page_errors'].append(str(e)))
            page.goto(url, wait_until='domcontentloaded', timeout=90000)
            page.wait_for_selector('[data-v10-preset]', timeout=45000)
            page.wait_for_function('!!window.CelesteV10Cart && !!window.SBCart', timeout=30000)
            page.wait_for_timeout(1500)
            dismiss(page)
            page.add_locator_handler(page.locator('[data-clc-modal][data-open="true"] [data-clc-close]').first, lambda loc:loc.evaluate('(e)=>e.click()'))
            page.add_locator_handler(page.locator('#shopify-pc__banner__btn-decline:visible'), lambda loc:loc.evaluate('(e)=>e.click()'))
            variants = page.locator('.clx-v10 script[id^="ProductJson-"]').evaluate('(e)=>JSON.parse(e.textContent)')
            fixture.variants = {str(v['id']):v for v in variants}
            fixture.image = page.locator('[data-clx-strip="paid"] img').first.get_attribute('src')
            gallery = main_gallery(page)
            check(f'{width}px actual draft variant data loaded', bool(variants), {'count':len(variants)})

            # Exercise missing size through the real CTA, without manually calling client code.
            size_active = page.locator('.clx-v10 .pdp-option-selector.active[data-option-position="3"]')
            check(f'{width}px starts with no preselected size', size_active.count()==0)
            before = len([x for x in fixture.requests if x['path'].endswith('/cart/add.js')])
            page.locator('[data-clx-atc]:visible').first.click()
            page.wait_for_timeout(300)
            after = len([x for x in fixture.requests if x['path'].endswith('/cart/add.js')])
            check(f'{width}px missing size never submits cart', before==after)
            validation = page.locator('[data-v10-cart-message], [data-clx-size-error], .clx-size-error, .pdp-size-error').all_text_contents()
            check(f'{width}px missing size produces customer guidance', any('size' in t.lower() for t in validation), validation)
            for pos,value in [('2','7/8 Length'),('3','M')]:
                page.locator(f'.clx-v10 .pdp-option-selector[data-option-position="{pos}"][data-option-value="{value}"]:visible').first.click()

            for n in (1,2,3):
                for pack in ('mixed','black'):
                    fixture.reset()
                    select_tier(page,n)
                    presets = page.locator('button[data-v10-preset]')
                    (presets.filter(has_text='All Black').first if pack=='black' else presets.first).click()
                    page.wait_for_timeout(150)
                    colours,fit,expected = selected(page,n,fixture)
                    check(f'{width}px tier {n} {pack}: no page overflow', page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
                    before_gallery = main_gallery(page)
                    button = page.locator('[data-clx-atc]:visible').first
                    # A rapid pair of DOM clicks exercises real capture listeners and disabled/pending guards.
                    button.evaluate('(e)=>{e.click();e.click()}')
                    page.wait_for_selector('[data-sb-cart].is-open', timeout=15000)
                    page.wait_for_function('([count])=>document.querySelectorAll("[data-sb-lines] .sb-line").length===count', arg=[n*2+1], timeout=15000)
                    page.wait_for_timeout(350)
                    adds = [x for x in fixture.requests if x['path'].endswith('/cart/add.js')]
                    check(f'{width}px tier {n} {pack}: rapid double click creates one batched add', len(adds)==1)
                    payload = adds[0]['body']['items']
                    check(f'{width}px tier {n} {pack}: every selected colour, length and size maps to correct variant', [x['id'] for x in payload]==expected,
                          {'colours':colours,'fit':fit,'variant_ids':[x['id'] for x in payload]})
                    check(f'{width}px tier {n} {pack}: quantity and private group properties correct',
                          len(payload)==n*2 and all(i['quantity']==1 for i in payload)
                          and [i['properties']['_clx_v10_slot'] for i in payload]==[str(x) for x in range(n*2)]
                          and len({i['properties']['_sb_set'] for i in payload})==1)
                    total = page.locator('[data-sb-total]').inner_text().strip()
                    check(f'{width}px tier {n} {pack}: drawer total includes bundle plus preserved unrelated item', total==f'${(TOTALS[n]+2000)/100:.2f}',total)
                    labels = page.locator('[data-sb-lines] .sb-line__pair').all_text_contents()
                    check(f'{width}px tier {n} {pack}: all bundle rows show correct tier label', labels==[f'Buy {n}, Get {n} FREE']*(n*2),labels)
                    check(f'{width}px tier {n} {pack}: exactly half the bundle lines are FREE',page.locator('[data-sb-lines] .sb-line--free').count()==n)
                    check(f'{width}px tier {n} {pack}: main gallery unchanged',main_gallery(page)==before_gallery)
                    if pack=='mixed': capture(page,f'mocked-cart-{width}-tier-{n}.png')
                    page.locator('[data-sb-remove-set]').last.click()
                    page.wait_for_function('document.querySelectorAll("[data-sb-lines] .sb-line").length===1',timeout=10000)
                    check(f'{width}px tier {n} {pack}: removing any bundle row removes whole group only',
                          len(fixture.items)==1 and fixture.items[0]['key']=='unrelated:keep')
                    check(f'{width}px tier {n} {pack}: removal preserves unrelated item price',page.locator('[data-sb-total]').inner_text().strip()=='$20.00')
                    page.locator('[data-sb-close]').first.click()
                    page.wait_for_timeout(300)
            check(f'{width}px full cart workflow leaves main gallery untouched',main_gallery(page)==gallery)

            # Keep a mocked bundle across a document reload and verify native cart renderer,
            # not a PDP-only DOM adapter, owns all-row group removal.
            fixture.reset()
            select_tier(page,3)
            page.locator('button[data-v10-preset]',has_text='All Black').click()
            page.locator('[data-clx-atc]:visible').first.click()
            page.wait_for_selector('[data-sb-cart].is-open',timeout=15000)
            page.wait_for_function('document.querySelectorAll("[data-sb-lines] .sb-line").length===7')
            page.goto('https://celestelamour.com/cart?view=halara&preview_theme_id=147038044211',wait_until='domcontentloaded',timeout=60000)
            page.wait_for_timeout(3500)
            reload_state = page.evaluate('''()=>({path:location.pathname, sbCart:!!window.SBCart,
                root:document.querySelectorAll('[data-sb-cart]').length,
                pageRoots:document.querySelectorAll('[data-sb-cart-page]').length,
                lines:document.querySelectorAll('[data-sb-lines] .sb-line').length,
                groupButtons:document.querySelectorAll('[data-sb-remove-set]').length,
                scripts:[...document.scripts].filter(s=>/sb-cart|halara|hl-cart/.test(s.src)).map(s=>new URL(s.src).pathname),
                body:document.body.innerText.slice(0,3000)})''')
            R.setdefault('cart_reload_diagnostics',[]).append({'width':width,'state':reload_state})
            capture(page,f'mocked-cart-reload-{width}.png')
            if reload_state['sbCart']:
                check(f'{width}px cart page reload preserves V10 group controls',page.locator('[data-sb-remove-set]').count()==6,reload_state)
            else:
                R.setdefault('unverified',[]).append({'surface':f'{width}px /cart document reload',
                    'reason':'Ajax cart fixture does not populate server Liquid cart.items; actual cart remains empty and the product remains DRAFT. Native SB-cart drawer behavior is exercised above.'})
            if page.locator('[data-sb-remove-set]').count():
                page.locator('[data-sb-remove-set]').last.click()
                page.wait_for_function('document.querySelectorAll("[data-sb-lines] .sb-line").length===1')
                check(f'{width}px cart page removes whole bundle and retains unrelated item',len(fixture.items)==1 and fixture.items[0]['key']=='unrelated:keep')
            context.close()
        browser.close()
    check('All Celeste requests tagged CelesteQAbot',not R['untagged_store_requests'],R['untagged_store_requests'])
    unexpected = [r for r in R['blocked_requests'] if r['method'] not in ('GET','HEAD','OPTIONS') or r.get('resource_type')=='document']
    check('No unexpected cart writes or checkout navigation attempted',not unexpected,unexpected)


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    try: main()
    except Exception as error:
        R['fatal_error']=re.sub(r'https?://[^\s]+','[URL omitted]',str(error))
        print(R['fatal_error'],flush=True)
    finally:
        (OUT/'results.json').write_text(json.dumps(R,indent=2),encoding='utf-8')
        summary={'mode':R['mode'],'passed':sum(x['passed'] for x in R['checks']),
                 'failed':[x['name'] for x in R['checks'] if not x['passed']],
                 'fatal_error':R['fatal_error'],'real_cart_writes_sent':0,
                 'captures':R['captures'],'untagged_store_requests':R['untagged_store_requests'],
                 'unverified':R.get('unverified',[])}
        (OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        print(json.dumps(summary),flush=True)
    if summary['failed'] or summary['fatal_error']:raise SystemExit(1)
