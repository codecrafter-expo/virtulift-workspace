const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require('C:/Users/keita/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const qaUa = require('C:/Users/keita/OneDrive/Desktop/celeste-qa-ua');
qaUa.install(chromium);
const live = process.argv.includes('--live');
const themeId = live ? 146022301747 : 146535022643;
const stage = live ? 'public' : 'draft';
const root = __dirname;
const out = path.join(root, 'qa');
const expected = JSON.parse(fs.readFileSync(path.join(root, 'evidence/featured-review-shortlist.json'), 'utf8')).reviews;
const url = 'https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0' +
  (live ? '' : '?preview_theme_id=146535022643');
const report = { stage, themeId, views: [], pageErrors: [], cartRequests: [] };
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  try {
    for (const viewport of [{ width: 1440, height: 1000 }, { width: 390, height: 844 }]) {
      const context = await browser.newContext({ viewport, userAgent: qaUa.tag('Mozilla/5.0 Chrome/130.0.0.0 Safari/537.36') });
      const page = await context.newPage();
      page.on('pageerror', e => report.pageErrors.push({ width: viewport.width, message: e.message }));
      page.on('request', r => {
        if (/\/cart\/(?:add|change|clear|update)/.test(r.url()) && r.method() !== 'GET')
          report.cartRequests.push({ path: new URL(r.url()).pathname, body: r.postData() });
      });
      await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
      const section = page.locator('[data-v3-featured-reviews]');
      await section.waitFor({ state: 'attached', timeout: 30000 });
      await page.waitForFunction(() => document.querySelector('[data-v3-featured-reviews]')?.dataset.featuredReady === 'true');
      assert.equal(await page.evaluate(() => window.Shopify?.theme?.id), themeId);
      await page.waitForTimeout(2000);
      for (const close of await page.locator('.clc-modal__close:visible').all()) {
        await close.evaluate(el => el.click());
      }
      const decline = page.getByRole('button', { name: 'Decline', exact: true });
      if (await decline.isVisible().catch(() => false)) await decline.evaluate(el => el.click()).catch(() => {});
      const cards = section.locator('[data-featured-review]');
      assert.equal(await cards.count(), 30);
      assert.equal(await section.locator('[data-featured-review]:visible').count(), 6);
      assert.deepEqual(await cards.evaluateAll(ns => ns.map(n => n.dataset.reviewId)), expected.map(r => r.reviewId));
      assert.deepEqual(await section.locator('blockquote').allTextContents(), expected.map(r => `“${r.quote}”`));
      assert.deepEqual(await section.locator('.clx-v3-featured__source').evaluateAll(ns => ns.map(n => n.href)), expected.map(r => r.sourceUrl));
      assert.doesNotMatch(await section.innerText(), /supplier|SINOPHANT|verified buyer|verified purchase/i);
      assert.equal(await section.locator('video').count(), 0);
      assert.equal(await section.evaluate(el => !!(el.compareDocumentPosition(document.querySelector('.celeste-reviews')) & Node.DOCUMENT_POSITION_FOLLOWING)), true);
      await section.scrollIntoViewIfNeeded();
      for (let i = 0; i < 6; i++) await cards.nth(i).scrollIntoViewIfNeeded();
      await page.waitForFunction(() => [...document.querySelectorAll('[data-featured-review]:not([hidden]) img')].every(i => i.complete && i.naturalWidth > 0)).catch(async error => {
        const debug = await cards.locator('img').evaluateAll(ns => ns.map(n => ({src:n.src,currentSrc:n.currentSrc,complete:n.complete,width:n.naturalWidth,visible:!!n.getClientRects().length,rect:n.getBoundingClientRect().toJSON(),scrollY:window.scrollY,viewport:[innerWidth,innerHeight],html:n.outerHTML})));
        fs.writeFileSync(path.join(out, `${stage}-image-diagnostic.json`), JSON.stringify(debug, null, 2));
        await page.screenshot({ path: path.join(out, `${stage}-image-diagnostic.png`) });
        throw error;
      });
      await section.evaluate(el => window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 140));
      await page.waitForTimeout(400);
      await page.screenshot({ path: path.join(out, `${stage}-${viewport.width}-reviews.png`) });
      assert.equal(await section.locator('.clx-v3-featured__sr-only').first().evaluate(el => getComputedStyle(el).position), 'absolute');
      const trigger = section.locator('[data-featured-photo]').first();
      await trigger.click();
      assert.equal(await section.locator('dialog').evaluate(el => el.open), true);
      await page.waitForFunction(() => { const i = document.querySelector('[data-featured-full-photo]'); return i.complete && i.naturalWidth > 0; });
      await page.keyboard.press('Tab');
      assert.equal(await section.locator('dialog').evaluate(el => el.contains(document.activeElement)), true);
      await page.keyboard.press('Escape');
      assert.equal(await section.locator('dialog').evaluate(el => el.open), false);
      assert.equal(await trigger.evaluate(el => el === document.activeElement), true);
      const batches = [6];
      while (await section.locator('[data-featured-more]').isVisible()) {
        await section.locator('[data-featured-more]').click();
        batches.push(await section.locator('[data-featured-review]:visible').count());
      }
      assert.deepEqual(batches, [6, 12, 18, 24, 30]);
      for (let i = 0; i < 30; i++) await cards.nth(i).scrollIntoViewIfNeeded();
      await page.waitForFunction(() => [...document.querySelectorAll('[data-featured-review] img')].every(i => i.complete && i.naturalWidth > 0), null, { timeout: 30000 });
      const loaded = await section.locator('[data-featured-review] img').evaluateAll(ns => ns.map(n => ({ src: n.currentSrc, width: n.naturalWidth })));
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
      assert.equal(overflow, false);
      const legacy = await page.locator('.celeste-reviews').innerText();
      assert.match(legacy, /10,837/);
      assert.match(legacy, /4\.6/);
      assert.equal(await page.locator('.celeste-reviews [data-cr-review]').count(), 300);
      report.views.push({ width: viewport.width, featuredCount: 30, photoCount: loaded.length, batches, dialogKeyboardPassed: true, overflow, legacyCountPreserved: true, legacyLoadedReviews: 300, loaded });
      await context.close();
    }
    assert.ok(!report.cartRequests.some(r => /\/cart\/(?:add|change|clear)/.test(r.path)), 'No product cart changes');
    fs.writeFileSync(path.join(out, `${stage}-summary.json`), JSON.stringify(report, null, 2));
    console.log(JSON.stringify({ stage, views: report.views.map(({ loaded, ...v }) => v), pageErrors: report.pageErrors, cartRequests: report.cartRequests.length }));
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exit(1); });
