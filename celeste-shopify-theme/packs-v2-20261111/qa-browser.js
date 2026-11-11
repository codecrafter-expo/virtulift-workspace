() => {
  const root = document.querySelector('#packs-v2'), results = [];
  const test = (name, pass) => results.push({name, pass: !!pass});
  test('Unpublished theme', Shopify.theme.id === 147201294387 && Shopify.theme.role === 'unpublished');
  test('Separate product', root.dataset.productId === '8065544749107');
  test('Bot-labelled traffic', navigator.userAgent.includes('CelesteQAbot'));
  test('6-pack XL reference state', root.dataset.selectedAsin === 'B0DHGBBJSZ');
  for (const n of [2,3,4,6]) {
    root.querySelector(`.tiers [data-tier="${n}"]`).click();
    const tier = CelestePacksV2.find(t => t.count === n);
    test(`${n}-pack grid`, root.querySelectorAll('.garment').length === n);
    test(`${n}-pack price`, root.querySelector('.total-price').textContent === '$' + tier.price.toFixed(2));
    test(`${n}-pack supplier sizes`, [...root.querySelectorAll('.sizes button')].every(b => !!tier.packs[0].sizes[b.dataset.size]));
    const lastSize = [...root.querySelectorAll('.sizes button')].at(-1); lastSize.click();
    test(`${n}-pack size maps to supplier ASIN`, root.dataset.selectedAsin === tier.packs[0].sizes[lastSize.dataset.size]);
    root.querySelector('[data-colors]').click();
    test(`${n}-pack modal options`, root.querySelectorAll('.color-option').length === tier.packs.length);
    root.querySelector('.color-option[data-pack="1"]').click();
    test(`${n}-pack selection closes modal`, !root.querySelector('.colors-dialog').open && root.dataset.selectedAsin === tier.packs[1].sizes[root.dataset.selectedSize]);
  }
  root.querySelector('.tiers [data-tier="6"]').click();
  root.querySelector('[data-size="X-Large"]').click();
  root.querySelector('[data-preview]').click();
  test('Preview CTA confirms selection', root.querySelector('.selection-feedback').textContent.includes('$159.95'));
  test('No cart form in draft', !root.querySelector('form[action*="cart"]'));
  root.querySelector('[data-size-guide]').click();
  test('Size guide opens', root.querySelector('.size-dialog').open);
  root.querySelector('.size-dialog [data-close]').click();
  test('No page overflow', document.documentElement.scrollWidth <= innerWidth);
  test('No Liquid errors', !document.body.innerText.includes('Liquid error'));
  return {width: innerWidth, results, passed: results.filter(r => r.pass).length, total: results.length};
}
