/** Presentation only: one real supplier-pack line becomes 2/4/6 visual rows.
 * Never pass these rows to Shopify APIs, Functions, fulfillment or analytics.
 */
export const PACK_PRODUCTS = Object.freeze({
  '8063828328499': 2, '8063827378227': 4, '8063827443763': 6
});
const LIVE_PAIR_COMPARE = 6495; // Preserve the existing live V10 display reference.

function packImage(value) {
  if (typeof value !== 'string' || value.length > 2048) return '';
  try {
    const url = new URL(value, 'https://celestelamour.com');
    const shop = ['celestelamour.com', '5k20rb-1r.myshopify.com'].includes(url.hostname);
    if (url.protocol !== 'https:' || !(url.hostname === 'cdn.shopify.com' || (shop && url.pathname.startsWith('/cdn/')))) return '';
    return url.href;
  } catch (_) { return ''; }
}

export function packVisualRows(item, read) {
  const fallback = () => [read(item)];
  const count = PACK_PRODUCTS[String(item.product_id)];
  const raw = item.properties?._clx_pack_view;
  if (!count || typeof raw !== 'string' || raw.length > 16000) return fallback();
  let view;
  try { view = JSON.parse(raw); } catch (_) { return fallback(); }
  const quantity = item.quantity;
  if (!view || view.v !== 1 || !Array.isArray(view.pairs) || view.pairs.length !== count ||
      !Number.isInteger(quantity) || quantity < 1 || quantity > 100 ||
      !Number.isInteger(item.final_line_price) || item.final_line_price < 0 ||
      typeof item.key !== 'string' || !item.key) return fallback();
  const nonempty = value => typeof value === 'string' && value.trim().length > 0 && value.length <= 120;
  if (!view.pairs.every(pair => pair && nonempty(pair.colour) && packImage(pair.image))) return fallback();
  const sizeOption = (item.options_with_values || []).find(option => String(option.name).toLowerCase() === 'size');
  const size = sizeOption?.value || view.size;
  if (!nonempty(size) || (sizeOption && view.size !== size)) return fallback();
  const length = typeof view.length === 'string' && view.length.length <= 120 ? view.length : '';
  const tier = count / 2;
  const paidCount = tier * quantity;
  const paidBase = Math.floor(item.final_line_price / paidCount);
  const remainder = item.final_line_price % paidCount;
  const rows = [];
  // Allocate the authoritative line total exactly, including odd-cent rounding.
  // "FREE" describes included pack contents; it is not an added Shopify discount.
  for (let unit = 0, paidIndex = 0; unit < quantity; unit++) {
    for (let slot = 0; slot < count; slot++) {
      const pair = view.pairs[slot], free = slot % 2 === 1;
      const effective = free ? 0 : paidBase + (paidIndex++ < remainder ? 1 : 0);
      const options = [{name: 'Color', value: pair.colour}, {name: 'Size', value: size}];
      if (length) options.push({name: 'Length', value: length});
      const picture = packImage(pair.image);
      const visualItem = {...item, image: picture, options_with_values: options};
      rows.push({item: visualItem, qty: 1, free, pair: String(unit * count + slot + 1).padStart(3, '0'),
        set: 'pack-view:' + item.key, name: 'UltraSculpt Leggings', addon: false,
        compare: LIVE_PAIR_COMPARE, effective, packView: true, packTier: tier,
        packKey: item.key, packUnit: unit, packSlot: slot,
        upsellColour: nonempty(pair.imageColour) ? pair.imageColour : pair.colour});
    }
  }
  return rows;
}

export function packVisualCount(rows) {
  return rows.reduce((sum, row) => sum + row.qty, 0);
}
