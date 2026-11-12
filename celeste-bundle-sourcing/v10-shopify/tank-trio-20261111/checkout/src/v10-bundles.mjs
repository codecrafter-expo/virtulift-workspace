// V10 is an isolated fixed-price bundle. Never accept a price from line properties.
export const V10_PRODUCT = 'gid://shopify/Product/8057659490355';
const BASE_USD = 64.95;
const TOTAL_USD = [64.95, 114.95, 159.95];
const ZERO_DECIMAL = new Set(['BIF','CLP','DJF','GNF','JPY','KMF','KRW','MGA','PYG','RWF','UGX','VND','VUV','XAF','XOF','XPF']);
const THREE_DECIMAL = new Set(['BHD','IQD','JOD','KWD','LYD','OMR','TND']);
const attr = (line, key) => line[key]?.value;

export function v10Bundles(input) {
  const remainingLines = [], groups = new Map(), candidates = [];
  for (const line of input.cart?.lines || []) {
    if (line.merchandise?.product?.id !== V10_PRODUCT) {
      remainingLines.push(line);
      continue;
    }
    // Every V10 line is removed from legacy discount processing, including
    // malformed, unmarked, incomplete, or quantity-edited bundles.
    const group = attr(line, 'v10Bundle');
    if (typeof group !== 'string' || !/^[A-Za-z0-9_-]{1,128}$/.test(group)) continue;
    const bucket = groups.get(group) || [];
    bucket.push(line);
    groups.set(group, bucket);
  }
  if (!input.discount?.discountClasses?.includes('PRODUCT')) return { candidates, remainingLines };
  const rate = Number(input.presentmentCurrencyRate);
  if (!Number.isFinite(rate) || rate <= 0) return { candidates, remainingLines };

  for (const lines of groups.values()) {
    const tierValue = attr(lines[0], 'v10Tier');
    if (!['1','2','3'].includes(tierValue)) continue;
    const tier = Number(tierValue), count = tier * 2;
    if (lines.length !== count) continue;
    const currency = lines[0].cost?.amountPerQuantity?.currencyCode;
    if (typeof currency !== 'string' || !/^[A-Z]{3}$/.test(currency)) continue;
    const decimals = ZERO_DECIMAL.has(currency) ? 0 : THREE_DECIMAL.has(currency) ? 3 : 2;
    const factor = 10 ** decimals;
    const expectedBase = Math.round(BASE_USD * rate * factor);
    const targetTotal = Math.round(TOTAL_USD[tier - 1] * rate * factor);
    if (!Number.isSafeInteger(expectedBase) || expectedBase <= 0 || !Number.isSafeInteger(targetTotal) || targetTotal <= 0) continue;

    const slots = new Map(), ids = new Set();
    let valid = true;
    for (const line of lines) {
      const slotValue = attr(line, 'v10Slot');
      const amount = Number(line.cost?.amountPerQuantity?.amount);
      const unit = Math.round(amount * factor);
      if (line.merchandise?.__typename !== 'ProductVariant' || line.quantity !== 1 ||
          attr(line, 'v10Tier') !== tierValue || typeof slotValue !== 'string' || !/^[0-5]$/.test(slotValue) ||
          Number(slotValue) >= count || slots.has(Number(slotValue)) ||
          typeof line.id !== 'string' || !line.id || ids.has(line.id) ||
          line.cost?.amountPerQuantity?.currencyCode !== currency ||
          !Number.isFinite(amount) || amount <= 0 || !Number.isSafeInteger(unit) || unit !== expectedBase) {
        valid = false;
        break;
      }
      slots.set(Number(slotValue), { line, unit });
      ids.add(line.id);
    }
    if (!valid || slots.size !== count) continue;

    // Remainder minor units go to earlier paid slots: 57.48 + 57.47, or
    // 53.32 + 53.32 + 53.31 in USD. Odd slots are genuinely free in checkout.
    const paidBase = Math.floor(targetTotal / tier), remainder = targetTotal % tier;
    const pending = [];
    for (let slot = 0; slot < count; slot++) {
      const { line, unit } = slots.get(slot);
      const due = slot % 2 ? 0 : paidBase + (slot / 2 < remainder ? 1 : 0);
      if (due > unit) { valid = false; break; }
      const reduction = unit - due;
      if (reduction > 0) pending.push({
        message: `Buy ${tier}, Get ${tier} Free`,
        targets: [{ cartLine: { id: line.id, quantity: 1 } }],
        value: { fixedAmount: { amount: (reduction / factor).toFixed(decimals), appliesToEachItem: true } },
      });
    }
    if (valid) candidates.push(...pending);
  }
  return { candidates, remainingLines };
}
