async () => {
  const checks = [];
  const check = (name, passed) => checks.push({name, passed: Boolean(passed)});
  const pause = () => new Promise(resolve => setTimeout(resolve, 250));
  const q = selector => document.querySelector(selector);
  check('Draft theme identity', Shopify.theme.id === 147191726131 && Shopify.theme.role === 'unpublished');
  q('button.clc-modal__close')?.click();
  for (const tier of [3, 1, 6]) {
    q(`[data-pk-tier][value="${tier}"]`).click(); await pause();
    check(`${tier}-item layout`, tier === 1 ? q('[data-pk-bundle]').hidden : !q('[data-pk-bundle]').hidden && document.querySelectorAll('[data-pk-slot]').length === tier);
  }
  [...document.querySelectorAll('.cl-review-preset')].find(e => e.textContent === 'All Black').click(); await pause();
  check('All Black preset', [...document.querySelectorAll('[data-pk-slot] img')].every(e => e.alt === 'Black'));
  q('.cl-review-preset').click(); await pause();
  q('.pdp-size-option-block [data-option-value="M"]').click(); await pause();
  q('[data-pk-slot="0"]').click(); await pause();
  check('Editor opens', q('[data-pk-overlay]').getAttribute('data-open') === 'true');
  q('[data-pk-overlay] [data-pk-sw="Carbon"]').click(); await pause();
  q('[data-pk-confirm]').click(); await pause();
  check('Editor saves one item', q('.clx-pk__slot-text').textContent.includes('Carbon') && q('[data-pk-overlay]').getAttribute('data-open') === 'false');
  q('[data-pk-slot="0"]').click(); await pause();
  document.dispatchEvent(new KeyboardEvent('keydown', {key:'Escape', bubbles:true})); await pause();
  check('Escape closes editor', q('[data-pk-overlay]').getAttribute('data-open') === 'false');
  const select = q('.cl-review-length select');
  select.value = 'Full Length'; select.dispatchEvent(new Event('change',{bubbles:true})); await pause();
  check('Length selection syncs', q('.pdp-length-option-block .active')?.dataset.optionValue === 'Full Length');
  select.value = '7/8 Length'; select.dispatchEvent(new Event('change',{bubbles:true})); await pause();
  q('.cl-review-preset').click(); await pause();
  q('[data-pk-slot="0"]').click(); await pause(); q('[data-pk-close]').click(); await pause();
  q('.pdp-size-option-block [data-option-value="M"]').click(); await pause();
  check('Shared size updates all six slots', [...document.querySelectorAll('.clx-pk__slot-text')].every(e => e.textContent.includes('M')));
  const originalFetch = window.fetch, intercepted = [];
  window.fetch = function(input, init) {
    const url = typeof input === 'string' ? input : input.url;
    if (/\/cart\/(add|change|update|clear)/.test(url) && String(init?.method || 'GET').toUpperCase() !== 'GET') {
      intercepted.push({url, body: typeof init?.body === 'string' ? init.body : [...init.body.entries()]});
      return Promise.resolve(new Response(JSON.stringify({status:422,description:'Draft QA intercepted; nothing added'}),{status:422,headers:{'Content-Type':'application/json'}}));
    }
    return originalFetch.apply(this, arguments);
  };
  try { q('[data-pk-atc]').click(); await new Promise(resolve => setTimeout(resolve,1500)); }
  finally { window.fetch = originalFetch; }
  const add = intercepted.find(r => r.url.includes('/cart/add'));
  check('Six variants submitted without sending cart mutation', add && Array.isArray(add.body) && add.body.filter(([key]) => /^items\[\d+\]\[id\]$/.test(key)).length === 6);
  check('No Liquid render errors', !document.body.innerText.includes('Liquid error'));
  check('No page overflow', document.documentElement.scrollWidth <= innerWidth);
  const details = q('[class^="ai-accordion-header-"]'); details.click(); await pause();
  check('Product details expand', details.getAttribute('aria-expanded') === 'true'); details.click();
  return {checks, intercepted, passed: checks.every(c => c.passed)};
}
