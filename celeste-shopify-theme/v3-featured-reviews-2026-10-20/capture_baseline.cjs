const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('C:/Users/keita/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const qaUa = require('C:/Users/keita/OneDrive/Desktop/celeste-qa-ua');
qaUa.install(chromium);
const out = path.join(__dirname, 'qa');
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, userAgent: qaUa.tag('Mozilla/5.0 Chrome/130.0.0.0 Safari/537.36') });
    const page = await context.newPage();
    await page.goto('https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0?preview_theme_id=146535022643', { waitUntil: 'domcontentloaded', timeout: 90000 });
    await page.waitForTimeout(2500);
    const summary = await page.evaluate(() => ({
      theme: window.Shopify?.theme,
      title: document.title,
      reviews: [...document.querySelectorAll('.celeste-reviews')].map(el => ({
        id: el.id,
        attributes: Object.fromEntries([...el.attributes].filter(a => a.name.startsWith('data-')).map(a => [a.name, a.value])),
        excerpt: el.innerText.slice(0, 500),
        cards: el.querySelectorAll('.cr-review-card').length
      })),
      headings: [...document.querySelectorAll('h1,h2')].map(el => el.textContent.trim())
    }));
    fs.writeFileSync(path.join(out, 'baseline-preview.json'), JSON.stringify(summary, null, 2));
    fs.writeFileSync(path.join(out, 'baseline-preview.html'), await page.content());
    console.log(JSON.stringify(summary, null, 2));
    await context.close();
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exit(1); });
