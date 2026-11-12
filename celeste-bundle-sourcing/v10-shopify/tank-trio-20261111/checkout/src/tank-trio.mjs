// Dedicated tank-clone offer: slot 1 paid, slots 2 and 3 free.
// Cart properties identify a candidate group, never its price or product eligibility.
const GROUP = /^[A-Za-z0-9_-]{1,128}$/;
const PRODUCT = /^gid:\/\/shopify\/Product\/\d+$/;
const VARIANT = /^gid:\/\/shopify\/ProductVariant\/\d+$/;
const ZERO_DECIMAL = new Set(['BIF','CLP','DJF','GNF','JPY','KMF','KRW','MGA','PYG','RWF','UGX','VND','VUV','XAF','XOF','XPF']);
const THREE_DECIMAL = new Set(['BHD','IQD','JOD','KWD','LYD','OMR','TND']);
const attr = (line, key) => line[key]?.value;

export function tankTrio(input, config) {
  const remainingLines = [], groups = new Map(), candidates = [];
  const productId = config?.productId;
  if (typeof productId !== 'string' || !PRODUCT.test(productId)) {
    return {candidates, remainingLines: input.cart?.lines || []};
  }
  for (const line of input.cart?.lines || []) {
    if (line.merchandise?.product?.id !== productId) {
      remainingLines.push(line);
      continue;
    }
    // All dedicated-clone lines are isolated from legacy discounts, including
    // incomplete/unmarked/quantity-edited groups and unknown variant IDs.
    const group = attr(line, 'tankTrio');
    if (typeof group !== 'string' || !GROUP.test(group)) continue;
    const bucket = groups.get(group) || [];
    bucket.push(line);
    groups.set(group, bucket);
  }
  if (!input.discount?.discountClasses?.includes('PRODUCT') ||
      config.baseUsdCents !== 3995 || !config.variants || typeof config.variants !== 'object') {
    return {candidates, remainingLines};
  }
  const rate = Number(input.presentmentCurrencyRate);
  if (!Number.isFinite(rate) || rate <= 0) return {candidates, remainingLines};

  for (const lines of groups.values()) {
    if (lines.length !== 3) continue;
    const currency = lines[0].cost?.amountPerQuantity?.currencyCode;
    if (typeof currency !== 'string' || !/^[A-Z]{3}$/.test(currency)) continue;
    const decimals = ZERO_DECIMAL.has(currency) ? 0 : THREE_DECIMAL.has(currency) ? 3 : 2;
    const factor = 10 ** decimals;
    const expectedUnit = Math.round((config.baseUsdCents / 100) * rate * factor);
    if (!Number.isSafeInteger(expectedUnit) || expectedUnit <= 0) continue;
    const slots = new Map(), ids = new Set();
    let size = null, valid = true;
    for (const line of lines) {
      const variantId = line.merchandise?.id;
      const record = typeof variantId === 'string' && VARIANT.test(variantId) &&
        Object.prototype.hasOwnProperty.call(config.variants, variantId) ? config.variants[variantId] : null;
      const slot = attr(line, 'tankSlot');
      const amount = Number(line.cost?.amountPerQuantity?.amount);
      const unit = Math.round(amount * factor);
      if (line.merchandise?.__typename !== 'ProductVariant' || line.quantity !== 1 ||
          !record || typeof record.size !== 'string' || !record.size ||
          typeof record.color !== 'string' || !record.color ||
          typeof slot !== 'string' || !/^[123]$/.test(slot) || slots.has(slot) ||
          typeof line.id !== 'string' || !line.id || ids.has(line.id) ||
          line.cost?.amountPerQuantity?.currencyCode !== currency ||
          !Number.isFinite(amount) || amount <= 0 || !Number.isSafeInteger(unit) || unit !== expectedUnit ||
          (size !== null && record.size !== size)) {
        valid = false;
        break;
      }
      size = record.size;
      slots.set(slot, line);
      ids.add(line.id);
    }
    if (!valid || slots.size !== 3) continue;
    for (const slot of ['2', '3']) {
      candidates.push({
        message: 'Buy 1, Get 2 Free',
        targets: [{cartLine: {id: slots.get(slot).id, quantity: 1}}],
        value: {fixedAmount: {amount: (expectedUnit / factor).toFixed(decimals), appliesToEachItem: true}},
      });
    }
  }
  return {candidates, remainingLines};
}
