const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('C:/Users/keita/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
require('C:/Users/keita/OneDrive/Desktop/celeste-qa-ua').install(chromium);

(async () => {
  const root = path.resolve(__dirname, '..');
  const snippet = fs.readFileSync(path.join(root, 'after/snippets/clx-v4-gallery.liquid'), 'utf8')
    .replace(/\{%- comment -%\}[\s\S]*?\{%- endcomment -%\}/, '')
    .replace(/\{\{ 'clx-v4-gallery.css' \| asset_url \| stylesheet_tag \}\}/, '<link rel="stylesheet" href="../after/assets/clx-v4-gallery.css">')
    .replace(/\{\{ 'clx-v4-gallery.js' \| asset_url \}\}/, '../after/assets/clx-v4-gallery.js')
    .replaceAll('{{ section.id }}', 'component-check')
    .replaceAll('V4_EVERYDAY_IMAGE_URL', '../imagery/generated/celeste-v4-everyday-20261020.png')
    .replaceAll('V4_POCKET_IMAGE_URL', '../imagery/generated/celeste-v4-pocket-detail-20261020.png')
    .replace(/ srcset="[^"]*"/g, '')
    .replace(/https:\/\/cdn\.shopify\.com[^"]*\/celeste-v4-(everyday|pocket-detail)-20261020\.png[^"]*/g, '../imagery/generated/celeste-v4-$1-20261020.png');
  const fixture = path.join(__dirname, 'v4-gallery-component.html');
  fs.writeFileSync(fixture, '<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>body{margin:0}main{max-width:920px;margin:auto}</style></head><body><main>' + snippet + '</main></body></html>');
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  const page = await browser.newPage({
    userAgent: 'Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)',
    viewport: { width: 1440, height: 1000 }
  });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(pathToFileURL(fixture).href);
  await page.locator('[data-v4-gallery][data-gallery-ready=true]').waitFor();
  async function metrics() {
    return page.evaluate(() => ({
      visibleImages: [...document.querySelectorAll('[data-v4-gallery-image]')].filter(el => el.getBoundingClientRect().width > 0).length,
      widths: [...document.querySelectorAll('[data-v4-gallery-image]')].map(el => ({ width: el.getBoundingClientRect().width, height: el.getBoundingClientRect().height })),
      active: document.querySelector('[data-v4-gallery-image].is-active').dataset.v4GalleryImage,
      imageFit: getComputedStyle(document.querySelector('[data-v4-gallery-image] img')).objectFit,
      overflow: document.documentElement.scrollWidth > innerWidth,
      broken: [...document.images].filter(el => el.getBoundingClientRect().width > 0 && (!el.complete || !el.naturalWidth)).length
    }));
  }
  const desktop = await metrics();
  if (desktop.visibleImages !== 2 || desktop.overflow || desktop.broken) throw new Error('Desktop gallery failed');
  await page.setViewportSize({ width: 390, height: 844 });
  const mobileBefore = await metrics();
  await page.locator('[data-v4-gallery-select="1"]').click();
  const mobileAfter = await metrics();
  await page.locator('[data-v4-gallery-select="1"]').press('Home');
  const keyboard = await metrics();
  if (mobileBefore.visibleImages !== 1 || mobileAfter.visibleImages !== 1 || mobileAfter.active !== '1' || keyboard.active !== '0' || mobileBefore.imageFit !== 'contain' || mobileBefore.overflow || errors.length) throw new Error('Mobile gallery failed');
  fs.writeFileSync(path.join(__dirname, 'v4-gallery-component-summary.json'), JSON.stringify({ desktop, mobileBefore, mobileAfter, keyboard, errors }, null, 2));
  console.log(JSON.stringify({ desktopImages: desktop.visibleImages, mobileImages: mobileBefore.visibleImages, switching: mobileAfter.active === '1', keyboard: keyboard.active === '0', errors }));
  await browser.close();
})().catch(error => { console.error(error); process.exitCode = 1; });
