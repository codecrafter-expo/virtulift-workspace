'use strict';
/*
 * Node twin of celeste_qa_ua.py: tag test-browser requests to the Celeste storefront as a bot so
 * Shopify Analytics leaves them out. Shopify reads the User-Agent request header, so only that header
 * is rewritten, and only on store requests; navigator.userAgent and every other site are untouched.
 *
 * Usage, right after Playwright is loaded:
 *   const { chromium } = require('playwright');
 *   require('celeste-qa-ua').install(chromium);
 * or in an .mjs file:
 *   import celesteQaUa from 'celeste-qa-ua';
 *   celesteQaUa.install(chromium);
 *
 * Resolves from any script under C:\Users\keita through the junction
 * C:\Users\keita\node_modules\celeste-qa-ua -> Desktop\celeste-qa-ua.
 */
const TOKEN = '(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)';
const STORE_URL = /^https?:\/\/([^/?#]*\.)?(celestelamour\.com|5k20rb-1r\.myshopify\.com)(:\d+)?([/?#]|$)/i;

function tag(ua) {
  ua = String(ua || '').trim();
  if (ua.includes('CelesteQAbot')) return ua;
  return ua ? `${ua} ${TOKEN}` : `Mozilla/5.0 ${TOKEN}`;
}

function isStore(url) { return STORE_URL.test(String(url || '')); }

function tagHeaders(headers) {
  const h = { ...(headers || {}) };
  const key = Object.keys(h).find(k => k.toLowerCase() === 'user-agent') || 'user-agent';
  h[key] = tag(h[key]);
  return h;
}

function wrap(proto, name, after) {
  const orig = proto[name];
  if (typeof orig !== 'function' || orig.__celesteQaUa) return;
  const w = async function (...args) { const out = await orig.apply(this, args); await after(out); return out; };
  w.__celesteQaUa = true;
  proto[name] = w;
}

// Requests a script's own route handler passes on (route.continue / route.fetch), and context.request calls.
function patchClientClasses() {
  for (const mod of Object.values(require.cache)) {
    const ex = mod && mod.exports;
    if (!ex) continue;
    const R = ex.Route && ex.Route.prototype;
    if (R && typeof R.fallback === 'function' && !R.__celesteQaUa) {
      for (const name of ['continue', 'fetch']) {
        const orig = R[name];
        R[name] = function (options = {}) {
          if (isStore(options.url || this.request().url()))
            options = { ...options, headers: tagHeaders(options.headers || this.request().headers()) };
          return orig.call(this, options);
        };
      }
      R.__celesteQaUa = true;
    }
    const A = ex.APIRequestContext && ex.APIRequestContext.prototype;
    if (A && typeof A.fetch === 'function' && !A.__celesteQaUa) {
      for (const name of ['fetch', 'get', 'post', 'put', 'patch', 'delete', 'head']) {
        const orig = A[name];
        if (typeof orig !== 'function') continue;
        A[name] = function (target, options = {}) {
          const url = typeof target === 'string' ? target : target && target.url && target.url();
          if (isStore(url)) options = { ...options, headers: tagHeaders(options.headers) };
          return orig.call(this, target, options);
        };
      }
      A.__celesteQaUa = true;
    }
  }
}

const done = new WeakSet();
async function apply(context) {
  if (!context || done.has(context)) return context;
  done.add(context);
  await context.route(STORE_URL, route => route.fallback({ headers: tagHeaders(route.request().headers()) }));
  return context;
}

function patchBrowser(browser) {
  const B = Object.getPrototypeOf(browser);
  wrap(B, 'newContext', apply);
  wrap(B, 'newPage', page => apply(page.context()));
  return browser;
}

function install(browserType) {
  patchClientClasses();
  const BT = Object.getPrototypeOf(browserType);
  wrap(BT, 'launch', patchBrowser);
  wrap(BT, 'launchPersistentContext', apply);
  for (const name of ['connectOverCDP', 'connect'])
    wrap(BT, name, async browser => { patchBrowser(browser); for (const c of browser.contexts()) await apply(c); });
  return browserType;
}

module.exports = { install, apply, tag, isStore, TOKEN, STORE_URL };
