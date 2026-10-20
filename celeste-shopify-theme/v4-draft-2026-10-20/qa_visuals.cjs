const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require('C:/Users/keita/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const qaUa = require('C:/Users/keita/OneDrive/Desktop/celeste-qa-ua');
qaUa.install(chromium);
const root = __dirname;
const out = path.join(root, 'qa');
const expected = JSON.parse(fs.readFileSync(path.join(root, 'customer-proof/proof-candidates.json'), 'utf8')).selected;
const url = fs.readFileSync(path.join(out, 'preview-url.txt'), 'utf8').trim();
const report = { themeId: 146535022643, views: [], pageErrors: [], cartRequests: [] };
(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  try {
    for (const viewport of [{ width: 1440, height: 1000 }, { width: 390, height: 844 }]) {
      const context = await browser.newContext({ viewport, userAgent: qaUa.tag('Mozilla/5.0 Chrome/130.0.0.0 Safari/537.36') });
      const page = await context.newPage();
      page.on('pageerror', error => report.pageErrors.push({ width: viewport.width, message: error.message }));
      page.on('request', request => {
        if (/\/cart\/(?:add|change|update|clear)/.test(request.url()) && request.method() !== 'GET')
          report.cartRequests.push({ path: new URL(request.url()).pathname, body: request.postData() });
      });
      await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
      await page.waitForSelector('[data-v4-gallery][data-gallery-ready="true"]', { timeout: 30000 });
      await page.waitForTimeout(1800);
      for (let pass = 0; pass < 2; pass++) {
        for (const frame of page.frames()) {
          const hide = frame.getByRole('button', { name: 'Hide bar', exact: true });
          if (await hide.isVisible().catch(() => false))
            await hide.evaluate(button => button.click()).catch(() => {});
        }
        await page.waitForTimeout(800);
        const decline = page.getByRole('button', { name: 'Decline', exact: true });
        if (await decline.isVisible().catch(() => false))
          await decline.evaluate(button => button.click()).catch(() => {});
        await page.waitForTimeout(500);
      }
      await page.waitForSelector('[data-v4-gallery][data-gallery-ready="true"]');
      const themeId = await page.evaluate(() => window.Shopify?.theme?.id);
      assert.equal(themeId, 146535022643, 'Correct unpublished theme must render');
      const gallery = page.locator('[data-v4-gallery]');
      const galleryState = () => gallery.locator('[data-v4-gallery-image]').evaluateAll(nodes =>
        nodes.map(n => ({ visible: !!n.getClientRects().length, width: n.clientWidth, height: n.clientHeight })));
      const initial = await galleryState();
      assert.equal(initial.filter(n => n.visible).length, viewport.width < 1024 ? 1 : 2);
      if (viewport.width < 1024) {
        assert.ok(Math.abs(initial[0].width - initial[0].height) < 2, 'Square mobile gallery');
        await gallery.locator('[data-v4-gallery-select="1"]').click();
        assert.equal(await gallery.locator('[data-v4-gallery-select="1"]').getAttribute('aria-pressed'), 'true');
        await gallery.locator('[data-v4-gallery-select="1"]').press('Home');
      }
      const choices = page.locator('[data-v4-size]');
      await choices.nth(0).selectOption('M');
      await choices.nth(1).selectOption('L');
      await page.getByRole('button', { name: 'Pair 2, Carbon', exact: true }).click();
      assert.deepEqual(await choices.evaluateAll(nodes => nodes.map(n => n.value)), ['M', 'L']);
      assert.ok((await gallery.locator('img').first().getAttribute('src')).includes('celeste-v4-everyday'));
      assert.equal(await page.locator('[data-v4-color] img').count(), 0, 'No old variant product photos');
      await page.locator('[data-v4-review]').click();
      assert.match(await page.locator('[data-v4-status]').innerText(), /Nothing has been added/);
      const proof = page.locator('[data-v4-module="supplier-reviews"]');
      const quotes = await proof.locator('blockquote p').allTextContents();
      assert.deepEqual(quotes, expected.map(n => n.excerpt));
      const links = await proof.locator('figcaption a').evaluateAll(nodes => nodes.map(n => ({ url: n.href, rel: n.rel })));
      for (let i = 0; i < expected.length; i++) {
        assert.ok(links[i].url.includes(expected[i].reviewId));
        assert.ok(links[i].rel.includes('noopener'));
      }
      const modules = ['supplier-reviews', 'pockets', 'offer-close'];
      for (const module of modules) {
        const target = page.locator(`[data-v4-module="${module}"]`);
        await target.scrollIntoViewIfNeeded();
        await page.waitForTimeout(500);
        await target.locator('img').evaluateAll(async images => { await Promise.all(images.map(i => i.decode().catch(() => {}))); });
      }
      const images = await page.locator('[data-v4-gallery] img, [data-v4-story] img').evaluateAll(nodes =>
        nodes.filter(i => i.getClientRects().length).map(i => ({ src: i.currentSrc, width: i.naturalWidth, height: i.naturalHeight, complete: i.complete })));
      assert.ok(images.every(i => i.width > 0 && i.complete), 'All visible new images load');
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 2);
      assert.equal(overflow, false);
      assert.equal(await page.locator('[data-v4-story] details').count(), 13);
      await page.locator('[data-v4-story] a[data-v4-choose]').last().click();
      assert.deepEqual(await choices.evaluateAll(nodes => nodes.map(n => n.value)), ['M', 'L']);
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.waitForTimeout(400);
      await page.screenshot({ path: path.join(out, `v4-visuals-${viewport.width}-top.png`) });
      await page.screenshot({ path: path.join(out, `v4-visuals-${viewport.width}-full.png`), fullPage: true });
      await proof.evaluate(node => window.scrollTo(0, node.getBoundingClientRect().top + scrollY - 200));
      await page.waitForTimeout(300);
      await page.screenshot({ path: path.join(out, `v4-visuals-${viewport.width}-proof.png`) });
      report.views.push({ width: viewport.width, themeId, gallery: initial, quotes, sourceLinks: links, images, overflow, pairSizes: ['M', 'L'], previewOnly: true });
      await context.close();
    }
  } finally {
    await browser.close();
    fs.writeFileSync(path.join(out, 'visuals-summary.json'), JSON.stringify(report, null, 2));
  }
  assert.deepEqual(report.pageErrors, []);
  assert.ok(report.cartRequests.every(r => r.path === '/cart/update.js' && Object.keys(JSON.parse(r.body || '{}')).every(k => k === 'attributes')), 'No product/cart-line mutations');
  console.log(JSON.stringify({ views: report.views.map(v => ({ width: v.width, quotes: v.quotes.length, images: v.images.length, overflow: v.overflow, previewOnly: v.previewOnly })), pageErrors: report.pageErrors, attributionOnlyCartRequests: report.cartRequests.length }));
})().catch(error => { console.error(error.stack); process.exitCode = 1; });
