'use strict';
// Isolated navigation fixtures; no storefront requests or cart changes.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const base = path.resolve(__dirname, '..');
const tracker = fs.readFileSync(path.join(base, 'last-product-tracker.js'), 'utf8');
const cartReturn = fs.readFileSync(path.join(base, 'cart-return.js'), 'utf8');
const results = [];
function fixture({ pathname = '/cart?view=halara', referrer = '', stored = '', blocked = false, type = 'navigate', useTracker = true } = {}) {
  const data = new Map(stored ? [['clxLastProduct', stored]] : []), handlers = { window: {}, document: {}, back: {} };
  const on = kind => (name, fn) => (handlers[kind][name] ||= []).push(fn);
  const back = { attrs: { href: '/products/fixed-old-product' }, setAttribute(k, v) { this.attrs[k] = v; }, addEventListener: on('back') };
  const window = {
    location: new URL(pathname, 'https://celestelamour.com'),
    sessionStorage: { getItem(k) { if (blocked) throw Error('storage blocked'); return data.get(k); }, setItem(k,v) { if (blocked) throw Error('storage blocked'); data.set(k,v); } },
    addEventListener: on('window'), performance: { getEntriesByType() { return [{ type }]; } }
  };
  const context = { window, document: { referrer, addEventListener: on('document') }, URL, root: { querySelector() { return back; } } };
  vm.createContext(context);
  if (useTracker) vm.runInContext(tracker, context);
  vm.runInContext(cartReturn, context);
  return { window, back, data, fire(kind, name, value = {}) { (handlers[kind][name] || []).forEach(fn => fn(value)); }, context };
}
function test(name, fn) { fn(); results.push({ name, passed: true }); }
test('Product boot remembers its own selected variant and preview query', () => {
  const f = fixture({ pathname: '/products/new-product?variant=42&preview_theme_id=147176914995' });
  assert.equal(f.data.get('clxLastProduct'), '/products/new-product?variant=42&preview_theme_id=147176914995');
});
test('Variant changed with pushState is captured before clicking away', () => {
  const f = fixture({ pathname: '/products/product-a?variant=1' });
  f.window.location = new URL('https://celestelamour.com/products/product-a?variant=2');
  f.fire('document', 'click');
  assert.equal(f.data.get('clxLastProduct'), '/products/product-a?variant=2');
});
test('Pagehide preserves final product URL after a form navigation', () => {
  const f = fixture({ pathname: '/products/product-a?variant=1' });
  f.window.location = new URL('https://celestelamour.com/products/product-a?variant=3');
  f.fire('window', 'pagehide');
  assert.equal(f.data.get('clxLastProduct'), '/products/product-a?variant=3');
});
test('Direct newer product referrer replaces a stale V10 path', () => {
  const f = fixture({ referrer: 'https://celestelamour.com/products/new-tank?variant=9', stored: '/products/old-v10' });
  assert.equal(f.back.attrs.href, '/products/new-tank?variant=9');
});
test('Collection between product and cart retains last actual product', () => {
  const f = fixture({ referrer: 'https://celestelamour.com/collections/all', stored: '/products/new-tank?variant=9' });
  assert.equal(f.back.attrs.href, '/products/new-tank?variant=9');
});
test('Cart reload and checkout referrer do not cause a cart or checkout loop', () => {
  for (const referrer of ['https://celestelamour.com/cart', 'https://celestelamour.com/checkout']) {
    const f = fixture({ referrer, stored: '/products/last-product' });
    assert.equal(f.back.attrs.href, '/products/last-product');
  }
});
test('External referrer cannot overwrite the product history', () => {
  const f = fixture({ referrer: 'https://example.com/products/untrusted', stored: '/products/last-product' });
  assert.equal(f.back.attrs.href, '/products/last-product');
});
test('Unsafe external or non-product storage falls back to browse', () => {
  for (const stored of ['https://example.com/products/a', '//example.com/products/a', 'javascript:alert(1)', '/cart', '/checkout', '/products/', '/products/a/extra']) {
    assert.equal(fixture({ stored }).back.attrs.href, '/collections/all');
  }
});
test('Localized and collection-scoped Shopify product URLs are supported', () => {
  for (const stored of ['/en-us/products/leggings?variant=4', '/collections/leggings/products/style-a', '/en/collections/tops/products/tank']) {
    assert.equal(fixture({ stored }).back.attrs.href, stored);
  }
});
test('Storage blocked still returns to direct product referrer', () => {
  assert.equal(fixture({ blocked: true, referrer: 'https://celestelamour.com/products/source' }).back.attrs.href, '/products/source');
});
test('Storage blocked and no product history uses a neutral fallback', () => {
  assert.equal(fixture({ blocked: true }).back.attrs.href, '/collections/all');
});
test('Browser history navigation favors newer history over old document referrer', () => {
  assert.equal(fixture({ type: 'back_forward', referrer: 'https://celestelamour.com/products/old', stored: '/products/new' }).back.attrs.href, '/products/new');
});
test('BFCache restored cart updates Keep shopping to latest product', () => {
  const f = fixture({ referrer: 'https://celestelamour.com/products/old', stored: '/products/old' });
  f.data.set('clxLastProduct', '/products/new?variant=99');
  f.fire('window', 'pageshow', { persisted: true });
  assert.equal(f.back.attrs.href, '/products/new?variant=99');
});
test('Cart script degrades safely when global tracker is unavailable', () => {
  assert.equal(fixture({ useTracker: false, stored: '/products/fallback' }).back.attrs.href, '/products/fallback');
});
test('Click refreshes a stored product destination', () => {
  const f = fixture({ stored: '/products/first' });
  f.data.set('clxLastProduct', '/products/latest?variant=8');
  f.fire('back', 'click');
  assert.equal(f.back.attrs.href, '/products/latest?variant=8');
});
test('Built theme and cart include the exact reviewed navigation source', () => {
  const normalized = value => value.replace(/\r\n/g, '\n');
  assert.ok(normalized(fs.readFileSync(path.join(base, 'after/assets/theme.js'), 'utf8')).includes(normalized(tracker)));
  assert.ok(normalized(fs.readFileSync(path.join(base, 'after/assets/sb-cart.js'), 'utf8')).includes(normalized(cartReturn)));
});
const report = { passed: results.length, failed: 0, storefrontRequests: 0, type: 'local navigation fixtures', results };
fs.writeFileSync(path.join(__dirname, 'cart-navigation-results.json'), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report, null, 2));
