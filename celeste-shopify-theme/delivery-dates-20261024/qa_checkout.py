"""Bot-labelled delivery-date QA. Never submits payment or creates an order."""
import argparse
import json
import tempfile
import sys
import re
from datetime import datetime, timezone
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

BASE = 'https://celestelamour.com'
PRODUCT = BASE + '/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0'
ROOT = Path(__file__).resolve().parent
PRIVATE = Path(tempfile.gettempdir()) / 'celeste-delivery-date-qa-20261024'
PRIVATE.mkdir(exist_ok=True)
STATE = PRIVATE / 'state.json'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
parser = argparse.ArgumentParser()
parser.add_argument('phase', choices=['start', 'address', 'verify', 'cleanup'])
parser.add_argument('--address')
parser.add_argument('--city')
parser.add_argument('--zip')
args = parser.parse_args()
sys.stdout.reconfigure(encoding='utf-8')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, channel='chrome')
    context = browser.new_context(user_agent=UA, timezone_id='America/Los_Angeles',
        viewport={'width': 1440, 'height': 1050},
        storage_state=str(STATE) if STATE.exists() else None)
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    if args.phase == 'start':
        page.goto(PRODUCT, wait_until='domcontentloaded')
        page.locator('[data-clx-ship-eta="free"]').wait_for()
        page.wait_for_function("document.querySelector('[data-clx-ship-eta=free]').textContent.includes('Arrives')")
        labels = page.locator('[data-clx-ship]').first.inner_text()
        print('PRODUCT DELIVERY:', labels)
        assert 'Liquid error' not in page.locator('body').inner_text()
        page.locator('[data-clx-ship]').first.screenshot(path=str(PRIVATE / 'product-delivery.png'))
        (PRIVATE / 'product-labels.json').write_text(json.dumps({'labels':labels,'errors':errors}), encoding='utf-8')
        # Dedicated empty test context; no existing customer cart is modified.
        response = context.request.post(BASE + '/cart/add.js', data={'items':[{'id':45111677386803,'quantity':2}]})
        assert response.ok, response.status
        page.goto(BASE + '/checkout', wait_until='domcontentloaded')
        page.locator('main').wait_for()
        page.wait_for_timeout(3000)
    elif args.phase == 'cleanup':
        response = context.request.post(BASE + '/cart/clear.js', data={})
        assert response.ok
        assert context.request.get(BASE + '/cart.js').json()['item_count'] == 0
        print('QA cart cleared; no order submitted.')
    else:
        page.goto((PRIVATE / 'checkout-url.txt').read_text(), wait_until='domcontentloaded')
        page.locator('main').wait_for()
        page.wait_for_timeout(2000)
        if args.phase == 'address':
            assert args.address and args.city and args.zip
            page.locator('input[name="firstName"]:not([data-autofill-honeypot]):visible').fill('QA')
            page.locator('input[name="lastName"]:not([data-autofill-honeypot]):visible').fill('Verification')
            page.locator('input[name="address1"]:not([data-autofill-honeypot]):visible').fill(args.address)
            page.locator('input[name="city"]:not([data-autofill-honeypot]):visible').fill(args.city)
            page.locator('select[name="zone"]:not([data-autofill-honeypot]):visible').select_option('IL')
            page.locator('input[name="postalCode"]:not([data-autofill-honeypot]):visible').fill(args.zip)
            page.locator('input[name="postalCode"]:not([data-autofill-honeypot]):visible').press('Tab')
            page.get_by_text('Free shipping — Arrives', exact=False).first.wait_for(timeout=45000)
            page.wait_for_timeout(2000)
    context.storage_state(path=str(STATE))
    if args.phase != 'cleanup':
        (PRIVATE / 'checkout-url.txt').write_text(page.url, encoding='utf-8')
        if args.phase == 'verify':
            product_page = context.new_page()
            product_page.goto(PRODUCT, wait_until='domcontentloaded')
            product_page.wait_for_function("document.querySelector('[data-clx-ship-eta=free]')?.textContent.includes('Arrives')")
            expected = {key:product_page.locator('[data-clx-ship-eta="' + key + '"]').inner_text()
                        for key in ['free','express']}
            page.get_by_role('radio', name='Express shipping — Arrives', exact=False).check()
            page.wait_for_timeout(1500)
            assert page.get_by_role('radio', name='Express shipping — Arrives', exact=False).is_checked()
            text = page.locator('body').inner_text()
            assert 'Express shipping — ' + expected['express'] in text
            assert 'Free shipping — ' + expected['free'] in text
            assert '$9.99' in text
            page.get_by_role('radio', name='Free shipping — Arrives', exact=False).check()
            page.wait_for_timeout(1000)
            assert page.get_by_role('radio', name='Free shipping — Arrives', exact=False).is_checked()
            qa_dir = ROOT / 'qa'
            qa_dir.mkdir(exist_ok=True)
            page.locator('fieldset#shipping_methods').screenshot(path=str(qa_dir / 'checkout-delivery-desktop.png'))
            product_page.locator('[data-clx-ship]').first.screenshot(path=str(qa_dir / 'product-delivery-desktop.png'))
            page.set_viewport_size({'width':390,'height':844})
            product_page.set_viewport_size({'width':390,'height':844})
            page.locator('fieldset#shipping_methods').screenshot(path=str(qa_dir / 'checkout-delivery-mobile.png'))
            product_page.locator('[data-clx-ship]').first.screenshot(path=str(qa_dir / 'product-delivery-mobile.png'))
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            assert product_page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            summary = {'verified_at_utc':datetime.now(timezone.utc).isoformat(),
                'product_expected':expected,'checkout_match':True,'free_price':0,'express_price':9.99,
                'both_options_selectable':True,'timezone':'America/New_York',
                'browser_timezone':'America/Los_Angeles','mobile_width':390,'mobile_no_horizontal_overflow':True,
                'payment_submitted':False,'qa_user_agent':'CelesteQAbot','checkout_js_errors':errors}
            (qa_dir / 'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
            print('Verified free and express selected independently; prices unchanged.')
        text = page.locator('body').inner_text()
        start = text.find('Shipping method')
        end = text.find('Payment',start)
        print('CHECKOUT SHIPPING:', text[start:end])
        page.screenshot(path=str(PRIVATE / 'checkout.png'), full_page=True)
    context.storage_state(path=str(STATE))
    browser.close()
