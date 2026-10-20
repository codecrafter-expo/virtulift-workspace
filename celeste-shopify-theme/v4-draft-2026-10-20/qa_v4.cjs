const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('C:/Users/keita/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const qaUa = require('C:/Users/keita/OneDrive/Desktop/celeste-qa-ua');
qaUa.install(chromium);
const root = __dirname;
const qa = path.join(root, 'qa');
fs.mkdirSync(qa, { recursive: true });
const url = fs.readFileSync(path.join(qa, 'preview-url.txt'), 'utf8').trim();
const report = { url: 'V4 draft product preview in theme 146535022643', views: [], errors: [], cartWrites: [] };
(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  for (const viewport of [{ width: 1440, height: 1000 }, { width: 390, height: 844 }]) {
    const context = await browser.newContext({ viewport, userAgent: qaUa.tag('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36') });
    const page = await context.newPage();
    const requests = [];
    page.on('pageerror', err => report.errors.push({ width: viewport.width, message: err.message }));
    page.on('request', request => {
      if (/\/cart\/(?:add|change|update|clear)/.test(request.url()) && request.method() !== 'GET') report.cartWrites.push({ method: request.method(), path: new URL(request.url()).pathname, body: request.postData() });
      if (/celestelamour|myshopify|shopifypreview/.test(request.url()) && request.resourceType() === 'document') requests.push({ path: new URL(request.url()).pathname, ua: request.headers()['user-agent'] });
    });
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
    await page.waitForTimeout(3500);
    for (const frame of page.frames()) {
      const hide = frame.getByRole('button', { name: 'Hide bar', exact: true });
      if (await hide.isVisible().catch(()=>false)) await hide.evaluate(button => button.click());
    }
    const decline = page.getByRole('button', { name: 'Decline', exact: true });
    // Shopify's preview iframe can overlap this stock banner; activate its actual button.
    if (await decline.isVisible()) await decline.evaluate(button => button.click());
    await page.screenshot({ path: path.join(qa, `v4-${viewport.width}-top.png`) });
    const view = { width: viewport.width, title: await page.title(), requests, urlPath: new URL(page.url()).pathname };
    view.dom = await page.evaluate(() => ({
      headings: [...document.querySelectorAll('h1,h2')].filter(n=>n.getClientRects().length).map(n=>n.textContent.trim()),
      overflow: document.documentElement.scrollWidth > innerWidth + 2,
      viewport: innerWidth,
      chooser: !!document.querySelector('[data-v4-chooser]'),
      story: !!document.querySelector('[data-v4-story]'),
      liquidError: document.body.innerText.includes('Liquid error'),
      visibleImages: [...document.querySelectorAll('.pdp-media-item')].filter(e=>e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0).length,
      brokenImages: [...document.images].filter(i=>i.getClientRects().length&&i.complete&&!i.naturalWidth).map(i=>i.getAttribute('src'))
    }));
    if (view.dom.chooser) {
      const selects = page.locator('[data-v4-size]');
      await selects.nth(0).selectOption('M');
      await selects.nth(1).selectOption('L');
      await page.getByRole('button', { name: 'Pair 2, Carbon', exact: true }).click();
      await page.locator('[data-v4-review]').click();
      view.selection = {
        sizes: await selects.evaluateAll(nodes => nodes.map(n=>n.value)),
        colors: await page.locator('[data-v4-color-label]').allTextContents(),
        button: await page.locator('[data-v4-review]').innerText(),
        status: await page.locator('[data-v4-status]').innerText()
      };
      await page.locator('#v4-chooser').screenshot({ path: path.join(qa, `v4-${viewport.width}-chooser.png`) });
      const details = page.locator('[data-v4-story] details');
      view.accordionCount = await details.count();
      await details.filter({ hasText: 'Returns & eligibility' }).locator('summary').click();
      view.returnsOpen = await details.filter({ hasText: 'Returns & eligibility' }).getAttribute('open');
      await page.locator('[data-v4-story]').screenshot({ path: path.join(qa, `v4-${viewport.width}-story.png`) });
      await page.locator('[data-v4-story] a[data-v4-choose]').last().click();
      view.preservedSizes = await selects.evaluateAll(nodes=>nodes.map(n=>n.value));
    }
    fs.writeFileSync(path.join(qa, `v4-${viewport.width}.html`), await page.content());
    fs.writeFileSync(path.join(qa, `v4-${viewport.width}-text.txt`), await page.locator('body').innerText());
    report.views.push(view);
    await context.close();
  }
  await browser.close();
  fs.writeFileSync(path.join(qa, 'summary.json'), JSON.stringify(report, null, 2));
  console.log(JSON.stringify(report, null, 2));
})().catch(e => { fs.writeFileSync(path.join(qa, 'error.txt'), e.stack); console.error(e.stack); process.exitCode = 1; });
