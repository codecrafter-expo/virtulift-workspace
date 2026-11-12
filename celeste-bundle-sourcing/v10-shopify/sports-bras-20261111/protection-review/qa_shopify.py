"""Real Shopify draft QA, never a checkout/order test.

Run ONLY after the draft deployment is confirmed. Every viewport receives a new
isolated, bot-labelled browser context. Native /cart.js is the price authority.
HTTP 429 stops the run; no retry loop is used, including for cart additions.
"""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parent
THEME_ID = 147176914995
PROTECTION_PRODUCT_ID = 8066080047155
PROTECTION_VARIANT_ID = 45331661324339
PROTECTION_CENTS = 299
BASE_CENTS = 11495
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 '
      '(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
DEFAULT_URL = ('https://celestelamour.com/products/'
               'ultrasculpt-high-waisted-tummy-control-leggings-v10-0'
               '?preview_theme_id=147176914995')


class RateLimited(RuntimeError):
    pass


def money(cents):
    return f'${cents / 100:,.2f}'


def guard(log):
    if log['rateLimited']:
        raise RateLimited('HTTP 429 observed; stopped without a retry.')


def native_request(page, path, method='GET', log=None, cleanup=False):
    assert (path, method) in [('cart.js', 'GET'), ('cart/clear.js', 'POST')]
    if log and not cleanup:
        guard(log)
    response = page.evaluate('''async ({path, method}) => {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 20000);
      try {
        const root = window.Shopify?.routes?.root || '/';
        const response = await fetch(root + path, {method,
          credentials:'same-origin', headers:{Accept:'application/json'},
          signal:controller.signal});
        const text = await response.text();
        let data = null; try { data = JSON.parse(text); } catch (_) {}
        return {status:response.status, ok:response.ok, data};
      } finally { clearTimeout(timer); }
    }''', {'path': path, 'method': method})
    if response['status'] == 429 and not cleanup:
        raise RateLimited('Native cart request returned HTTP 429; no retry.')
    return response


def native_cart(page, log):
    response = native_request(page, 'cart.js', log=log)
    assert response['ok'] and isinstance(response['data'], dict), response
    return response['data']


def compact_cart(cart):
    return {key: cart.get(key) for key in ['total_price', 'item_count', 'currency']} | {
        'items': [{key: line.get(key) for key in ['key', 'product_id', 'variant_id',
                   'quantity', 'original_price', 'final_price', 'final_line_price',
                   'requires_shipping', 'properties']} for line in cart.get('items', [])]}


def wait_cart_ui(page, selector, checked, cents, log):
    guard(log)
    page.wait_for_function('''({selector, checked, total}) => {
      const input = document.querySelector(selector);
      const amount = document.querySelector('[data-sb-total]');
      if (!input || !amount) return false;
      const selected = input.matches('[role="switch"]')
        ? input.getAttribute('aria-checked') === 'true' : input.checked;
      return selected === checked && !input.disabled && amount.textContent.trim() === total;
    }''', arg={'selector': selector, 'checked': checked, 'total': money(cents)})
    guard(log)


def set_protection(page, selector, selected, log):
    guard(log)
    toggle = page.locator(selector)
    assert toggle.count() == 1, f'Expected one protection control, got {toggle.count()}'
    if toggle.get_attribute('role') == 'switch':
        if (toggle.get_attribute('aria-checked') == 'true') != selected:
            toggle.click()
    else:
        toggle.set_checked(selected)


def assert_native_state(cart, expected_protection, expected_total):
    lines = [line for line in cart['items'] if line['variant_id'] == PROTECTION_VARIANT_ID]
    assert len(lines) == int(expected_protection), compact_cart(cart)
    if expected_protection:
        line = lines[0]
        assert line['product_id'] == PROTECTION_PRODUCT_ID
        assert line['quantity'] == 1, 'Protection must never duplicate or multiply'
        assert line['final_line_price'] == PROTECTION_CENTS
        assert line['requires_shipping'] is False, 'Protection must be nonphysical'
    assert cart['total_price'] == expected_total, compact_cart(cart)
    return lines


def snapshot(page):
    return page.evaluate('''() => {
      const panel = document.querySelector('[data-sb-panel]');
      const footer = document.querySelector('[data-sb-foot]');
      const title = document.querySelector('[data-sb-cart-title]');
      const total = document.querySelector('[data-sb-total]');
      const button = document.querySelector('[data-sb-go]');
      const r = element => {const b=element.getBoundingClientRect();
        return {x:b.x,y:b.y,width:b.width,height:b.height,bottom:b.bottom};};
      return {title:title?.innerText, total:total?.textContent.trim(),
        checkoutText:button?.textContent.trim(), checkoutDisabled:button?.disabled,
        viewport:{width:innerWidth,height:innerHeight}, panel:r(panel), footer:r(footer),
        panelOverflow:panel.scrollWidth>panel.clientWidth+1,
        footerOverflow:footer.scrollWidth>footer.clientWidth+1};
    }''')


def add_leggings(page, log):
    guard(log)
    page.locator('label.v10-offer-option:has(input[data-v10-offer-choice="2"])').click()
    page.locator('button[data-v10-preset]').last.click()
    for position, value in [('2', '7/8 Length'), ('3', 'S')]:
        page.locator(f'.clx-v10 .pdp-option-selector[data-option-position="{position}"]'
                     f'[data-option-value="{value}"]:visible').first.click()
    with page.expect_response(lambda r: '/cart/add' in r.url and r.request.method == 'POST') as added:
        page.locator('[data-clx-atc]:visible').first.click()
    assert added.value.status == 200, f'V10 add failed ({added.value.status}); no retry'
    guard(log)
    page.wait_for_selector('[data-sb-cart].is-open')


def capture_pdp_assurances(page, output, width):
    element = page.locator('.v10-atc-assurances').first
    if element.count() == 0:
        return {'present': False, 'checked': False}
    measure = element.evaluate('''el => ({present:true, checked:true,
      items:[...el.children].map(li=>{const b=li.getBoundingClientRect();
        const icon=li.querySelector('svg');return {label:li.innerText,
          x:b.x,y:b.y,width:b.width,height:b.height,
          iconWidth:icon.getBoundingClientRect().width,
          iconColour:getComputedStyle(icon).color}})})''')
    element.screenshot(path=str(output / f'pdp-four-icons-{width}.png'))
    assert len(measure['items']) == 4
    assert len({round(item['y'], 1) for item in measure['items']}) == 1
    return measure


def run_view(browser, args, width, height, output):
    context = browser.new_context(viewport={'width': width, 'height': height},
        user_agent=UA, is_mobile=True, has_touch=True, service_workers='block')
    page = context.new_page()
    page.set_default_timeout(25000)
    log = {'rateLimited': False, 'responses': [], 'pageErrors': [], 'checkoutRequestsBlocked': []}
    result = {'width': width, 'height': height, 'realShopify': True, 'simulated': False,
              'passed': False, 'status': 'running', 'orderPlaced': False, 'themeMutated': False}

    def observe(response):
        parsed = urlparse(response.url)
        if parsed.hostname in ('celestelamour.com', '5k20rb-1r.myshopify.com'):
            if response.status == 429:
                log['rateLimited'] = True
            if parsed.path.startswith('/cart') or response.status >= 400:
                log['responses'].append({'path': parsed.path, 'status': response.status,
                                         'method': response.request.method})

    def prevent_checkout(route):
        # Shopify's read-only /checkouts/internal/preloads.js is page scaffolding,
        # not a checkout navigation or submission. Do not turn it into a false failure.
        path = urlparse(route.request.url).path
        checkout_path = re.search(r'/(checkouts?|wallets)(/|\?|$)', path)
        if checkout_path and (route.request.is_navigation_request()
                              or route.request.method not in ('GET', 'HEAD')):
            log['checkoutRequestsBlocked'].append(urlparse(route.request.url).path)
            route.abort()
        else:
            route.continue_()

    page.on('response', observe)
    page.on('pageerror', lambda error: log['pageErrors'].append(str(error)))
    context.route('**/*', prevent_checkout)
    try:
        print(f'{width}: opening confirmed draft', flush=True)
        response = page.goto(args.url, wait_until='domcontentloaded', timeout=60000)
        guard(log)
        assert response and response.ok, f'PDP returned {response.status if response else None}'
        page.wait_for_selector('[data-clx-atc]')
        theme = page.evaluate('window.Shopify.theme')
        result['theme'] = theme
        assert int(theme['id']) == THEME_ID and theme.get('role') != 'main', 'Refusing wrong/live theme'
        result['protectionConfig'] = page.locator('[data-sb-cart-config]').evaluate(
            '(element)=>JSON.parse(element.textContent).protection || null')
        for selector in ['#shopify-pc__banner__btn-decline:visible',
                         '[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
            page.add_locator_handler(page.locator(selector).first,
                                     lambda loc: loc.evaluate('(element)=>element.click()'))
        cleared = native_request(page, 'cart/clear.js', 'POST', log)
        assert cleared['ok'] and cleared['data']['item_count'] == 0, 'Isolated cart could not be emptied'
        result['pdpAssurances'] = capture_pdp_assurances(page, output, width)
        print(f'{width}: adding one four-legging offer through the UI', flush=True)
        add_leggings(page, log)
        wait_cart_ui(page, args.toggle_selector, True, BASE_CENTS + PROTECTION_CENTS, log)
        initial = native_cart(page, log)
        assert_native_state(initial, True, BASE_CENTS + PROTECTION_CENTS)
        initial_ui = snapshot(page)
        assert re.search(r'\(4\)', initial_ui['title']), 'Bag count must exclude the service'
        assert not initial_ui['panelOverflow'] and not initial_ui['footerOverflow']
        assert not initial_ui['checkoutDisabled']
        result['defaultOn'] = {'cart': compact_cart(initial), 'ui': initial_ui}
        page.screenshot(path=str(output / f'cart-protection-on-{width}.png'))
        page.locator('[data-sb-foot]').screenshot(path=str(output / f'footer-protection-on-{width}.png'))
        # Concurrent refreshes must not duplicate the already-added service.
        page.evaluate('async()=>{await Promise.all([window.SBCart.refresh(),window.SBCart.refresh()]);}')
        guard(log)
        refreshed = native_cart(page, log)
        assert_native_state(refreshed, True, BASE_CENTS + PROTECTION_CENTS)
        result['refreshNoDuplicates'] = True

        print(f'{width}: opting out and checking authoritative total', flush=True)
        set_protection(page, args.toggle_selector, False, log)
        wait_cart_ui(page, args.toggle_selector, False, BASE_CENTS, log)
        off = native_cart(page, log)
        assert_native_state(off, False, BASE_CENTS)
        assert initial['total_price'] - off['total_price'] == PROTECTION_CENTS
        result['optedOut'] = {'cart': compact_cart(off), 'ui': snapshot(page)}
        page.screenshot(path=str(output / f'cart-protection-off-{width}.png'))

        page.reload(wait_until='domcontentloaded')
        guard(log)
        assert int(page.evaluate('window.Shopify.theme.id')) == THEME_ID
        page.wait_for_function('!!window.SBCart')
        page.evaluate('window.SBCart.open()')
        wait_cart_ui(page, args.toggle_selector, False, BASE_CENTS, log)
        reloaded = native_cart(page, log)
        assert_native_state(reloaded, False, BASE_CENTS)
        result['optOutPersistsReload'] = True

        print(f'{width}: opting back in and checking exactly one service line', flush=True)
        set_protection(page, args.toggle_selector, True, log)
        wait_cart_ui(page, args.toggle_selector, True, BASE_CENTS + PROTECTION_CENTS, log)
        on = native_cart(page, log)
        assert_native_state(on, True, BASE_CENTS + PROTECTION_CENTS)
        assert on['total_price'] - reloaded['total_price'] == PROTECTION_CENTS
        assert re.search(r'\(4\)', snapshot(page)['title'])
        result['optedBackIn'] = {'cart': compact_cart(on), 'ui': snapshot(page)}
        assert not log['checkoutRequestsBlocked'], 'Unexpected checkout navigation attempted'
        guard(log)
        result.update({'passed': True, 'status': 'passed'})
    except RateLimited as error:
        result.update({'status': 'blocked', 'error': str(error)})
    except Exception as error:
        result.update({'status': 'blocked' if log['rateLimited'] else 'failed',
                       'error': 'HTTP 429 observed; stopped without a retry.'
                                if log['rateLimited'] else str(error)})
        try:
            page.screenshot(path=str(output / f'failure-{width}.png'))
        except Exception:
            pass
    finally:
        # One cleanup attempt only. This is the sole allowed request after a 429.
        try:
            cleanup = native_request(page, 'cart/clear.js', 'POST', cleanup=True)
            result['cleanupStatus'] = cleanup['status']
            result['cleanupEmpty'] = bool(cleanup['ok'] and cleanup['data']
                                         and cleanup['data'].get('item_count') == 0)
        except Exception as error:
            result['cleanupEmpty'] = False
            result['cleanupError'] = str(error)
        if not result.get('cleanupEmpty'):
            result['passed'] = False
            if result['status'] == 'passed':
                result['status'] = 'failed'
        result['network'] = log
        (output / f'shopify-{width}.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        context.close()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deployed', action='store_true', help='Required: root confirmed draft deployment')
    parser.add_argument('--url', default=DEFAULT_URL)
    parser.add_argument('--toggle-selector', default='[data-sb-protection-toggle]')
    parser.add_argument('--output', default=str(ROOT / 'qa-shopify'))
    parser.add_argument('--channel', default='msedge')
    parser.add_argument('--single-view', action='store_true')
    args = parser.parse_args()
    if not args.deployed:
        parser.error('Do not run before draft deployment is confirmed; then supply --deployed.')
    parsed = urlparse(args.url)
    if parsed.hostname != 'celestelamour.com' or parse_qs(parsed.query).get('preview_theme_id') != [str(THEME_ID)]:
        parser.error('Only the specified unpublished Celeste draft URL is accepted.')
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    results = []
    startup_error = None
    try:
        print('Starting isolated CelesteQAbot browser; launch timeout 30 seconds', flush=True)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel=args.channel, headless=True, timeout=30000)
            try:
                for width, height in ([(393, 852)] if args.single_view else [(393, 852), (430, 932)]):
                    result = run_view(browser, args, width, height, output)
                    results.append(result)
                    if not result['passed']:
                        break
            finally:
                browser.close()
    except Exception as error:
        startup_error = str(error)
    expected = 1 if args.single_view else 2
    passed = len(results) == expected and all(result['passed'] for result in results)
    summary = {'passed': passed, 'status': 'passed' if passed else 'blocked' if not results or any(
        result['status'] == 'blocked' for result in results) else 'failed',
        'realShopify': True, 'simulated': False, 'themeId': THEME_ID,
        'expectedViewports': expected, 'completedViewports': len(results), 'orderPlaced': False,
        'themeMutated': False, 'startupError': startup_error,
        'views': [{'width': result['width'], 'passed': result['passed'], 'status': result['status'],
                   'cleanupEmpty': result.get('cleanupEmpty')} for result in results]}
    (output / 'results.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2), flush=True)
    raise SystemExit(0 if passed else 1)


if __name__ == '__main__':
    main()
