"""Bot-labelled, read-only preview QA for all six color galleries."""
import json
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = 'https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo'
MAPPING = json.loads((ROOT / 'shopify-callouts.json').read_text(encoding='utf-8'))
results = []
(ROOT / 'qa').mkdir(exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True)
    for name, viewport in [('mobile', {'width': 390, 'height': 844}), ('desktop', {'width': 1440, 'height': 1050})]:
        ua = ('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile/15E148 Safari/604.1' if name == 'mobile' else 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/155.0.0.0 Safari/537.36')
        ua += ' (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
        context = browser.new_context(viewport=viewport, is_mobile=name == 'mobile', has_touch=name == 'mobile', user_agent=ua)
        page = context.new_page()
        document_ua = []
        page.on('request', lambda req: document_ua.append(req.all_headers().get('user-agent','')) if req.is_navigation_request() and 'celestelamour.com' in req.url else None)
        page.goto(URL, wait_until='domcontentloaded', timeout=60000)
        page.wait_for_selector('[data-sb-callout-index="0"]', timeout=30000)
        assert document_ua and all('CelesteQAbot' in value for value in document_ua), document_ua
        config = json.loads(page.locator('[data-sb-pdp-config]').text_content())
        assert {c['name'] for c in config['colors']} == set(MAPPING)
        before_price = page.locator('[data-sb-p1-now]').inner_text()
        before_reviews = page.locator('.sb-rate__link').inner_text()
        print(name, page.locator('[data-sb-dot], [data-sb-tab], [data-sb-next]').evaluate_all('(els) => els.map(e => ({tag:e.outerHTML.slice(0,160),visible:!!e.getClientRects().length}))'), flush=True)
        page.screenshot(path=str(ROOT / 'qa' / (name + '-initial.png')))
        for color, files in MAPPING.items():
            page.locator(f'[data-sb-swatch="{color}"]').click()
            page.wait_for_function('(c) => document.querySelector("[data-sb-color-name]").textContent === c', arg=color)
            actual = page.locator('[data-sb-callout-index]').evaluate_all('(images) => images.map(img => ({src:img.getAttribute("src"), alt:img.alt}))')
            assert [i['src'] for i in actual] == [f['url'] for f in files], (color, actual)
            assert all(color in i['alt'] for i in actual)
            for i in range(3):
                # Use the visible navigation for the current responsive layout.
                nav = page.locator('[data-sb-dot]').nth(i + 1)
                if not nav.is_visible():
                    nav = page.locator('[data-sb-tab]').nth(i + 1)
                if nav.is_visible():
                    nav.click()
                else:
                    page.locator('[data-sb-callout-index]').nth(i).scroll_into_view_if_needed()
                page.wait_for_function('(index) => {const img=document.querySelector(`[data-sb-callout-index="${index}"]`); return img.complete && img.naturalWidth > 0;}', arg=i)
            assert page.locator('[data-sb-p1-now]').inner_text() == before_price
            assert page.locator('.sb-rate__link').inner_text() == before_reviews
            results.append({'viewport':name,'color':color,'images':actual,'price':before_price,'reviews':before_reviews,'bot_label':True,'passed':True})
            page.locator('[data-sb-callout-index]').nth(0).scroll_into_view_if_needed()
            page.wait_for_timeout(350)
            page.locator('.sb-gal').screenshot(path=str(ROOT / 'qa' / (name + '-' + color.lower().replace(' ','-') + '.png')))
        # Changing the free pair must not change the primary gallery.
        toggle = page.locator('[data-sb-free-toggle]')
        if toggle.is_visible():
            toggle.click()
            page.locator('[data-sb-free-swatch="Carbon"]').click()
            assert page.locator('[data-sb-callout-index="0"]').get_attribute('src') == MAPPING['Aura Orange'][0]['url']
        context.close()
    browser.close()
(ROOT / 'qa/results.json').write_text(json.dumps(results, indent=2), encoding='utf-8', newline='\n')
print('PASS:', len(results), 'color/viewport combinations;', len(results)*3, 'callout checks; bot headers verified.')
