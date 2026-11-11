(function(){
/**
 * Staged fixed-pack resolver. Pure: no network, DOM, filesystem or clock reads.
 * No production rows/IDs are bundled. The caller supplies a reviewed catalog.
 */
const PRICE_CENTS = Object.freeze({1: 6495, 2: 11495, 3: 15995});
const fail = (code, message) => ({ok: false, code, message});
const text = value => typeof value === 'string' && value.trim().length > 0;
function sameColours(a, b, count) {
  if (!Array.isArray(a) || !Array.isArray(b) || a.length !== count || b.length !== count ||
      !a.every(text) || !b.every(text)) return false;
  const expected = b.slice().sort();
  return a.slice().sort().every((colour, index) => colour === expected[index]);
}
const id = value => typeof value === 'string' && /^[1-9]\d*$/.test(value) &&
  Number.isSafeInteger(Number(value));

function colourSummary(colours) {
  const counts = new Map();
  colours.forEach(colour => counts.set(colour, (counts.get(colour) || 0) + 1));
  return [...counts].map(([colour, count]) => count > 1 ? `${count} × ${colour}` : colour).join(' / ');
}

/**
 * @param {{presetId:string,tier:1|2|3,colours:string[],supplierSize:string,
 *          supplierLength:string,currency:string,attemptId:string}} selection
 * @param {{schemaVersion:1,enabled:boolean,rows:Array}} catalog
 * @returns {{ok:false,code:string,message:string}|{ok:true,item:object,route:object,expectedTotalCents:number}}
 */
function resolveSupplierPack(selection, catalog) {
  if (!catalog || catalog.schemaVersion !== 1 || catalog.enabled !== true || !Array.isArray(catalog.rows)) {
    return fail('NOT_READY', 'This supplier pack is not ready to order yet.');
  }
  if (!selection || !text(selection.presetId)) return fail('PRESET_REQUIRED', 'Please select a ready-made bundle.');
  if (![1, 2, 3].includes(selection.tier)) return fail('OFFER_REQUIRED', 'Please select an offer.');
  if (selection.currency !== 'USD') return fail('CURRENCY_UNSUPPORTED', 'These pack prices are available in USD.');
  if (!text(selection.supplierSize)) return fail('SIZE_REQUIRED', 'Please select an available pack size.');
  if (!text(selection.supplierLength)) return fail('LENGTH_REQUIRED', 'Please select an available pack length.');
  if (!text(selection.attemptId) || !/^[A-Za-z0-9_-]{8,128}$/.test(selection.attemptId)) {
    return fail('ATTEMPT_REQUIRED', 'Please retry after refreshing the bundle selection.');
  }
  const candidates = catalog.rows.filter(row => row && row.presetId === selection.presetId && row.tier === selection.tier);
  if (!candidates.length) return fail('PRESET_UNAVAILABLE', 'This bundle is not available for the selected offer.');
  const contents = candidates.filter(row => row.garments === selection.tier * 2 &&
    sameColours(row.storeColours, selection.colours, row.garments));
  if (!contents.length) return fail('CONTENTS_MISMATCH', 'Choose a ready-made bundle; these colours do not match its contents.');
  // UI uses literal supplier options: no implicit S/M or full-length/7/8 conversion.
  const fit = contents.filter(row => row.supplier?.size === selection.supplierSize &&
    row.supplier?.length === selection.supplierLength);
  if (!fit.length) return fail('FIT_UNAVAILABLE', 'This exact size and length is not available in the selected pack.');
  if (fit.length !== 1) return fail('AMBIGUOUS_ROUTE', 'This pack needs a supplier-mapping review before ordering.');
  const row = fit[0];
  if (row.mappedToAutoDS !== true) {
    return fail('MAPPING_INCOMPLETE', 'This pack is not ready to order yet. Please choose another available bundle.');
  }
  const source = row.supplier;
  if (source.name !== 'Amazon US' || source.region !== 'US' || source.quantity !== 1 ||
      !/^[A-Z0-9]{10}$/.test(source.childAsin || '') || source.childVerified !== true) {
    return fail('SOURCE_INVALID', 'The exact supplier pack could not be confirmed.');
  }
  // Source-stock checks belong to fulfillment operations. No hardcoded timestamp
  // can silently disable the storefront. The cart adapter verifies server state.
  const variant = row.shopify;
  if (!variant || !id(variant.variantId) || !id(variant.productId) || !text(variant.sku) ||
      variant.available !== true || variant.ordinaryPack !== true || variant.discountIsolationVerified !== true ||
      variant.productId === '8057659490355') {
    return fail('VARIANT_UNAVAILABLE', 'The pack variant is not ready to add to your bag.');
  }
  if (variant.currency !== 'USD' || variant.priceCents !== PRICE_CENTS[selection.tier]) {
    return fail('PRICE_MISMATCH', 'The pack price needs to be refreshed before ordering.');
  }
  // View metadata describes this one real item. It never creates component items.
  const view = row.presentation;
  if (!view || view.v !== 1 || view.size !== source.size || typeof view.length !== 'string' ||
      (view.length !== '' && view.length !== source.length) ||
      !Array.isArray(view.pairs) || view.pairs.length !== row.garments ||
      view.pairs.some((pair, i) => !pair || pair.colour !== row.storeColours[i] ||
        typeof pair.image !== 'string' || !/^https:\/\/(?:cdn\.shopify\.com\/|celestelamour\.com\/cdn\/)/.test(pair.image))) {
    return fail('PRESENTATION_INCOMPLETE', 'This pack could not load correctly. Please refresh.');
  }
  const label = text(row.label) ? row.label : selection.presetId;
  return {
    ok: true,
    item: {id: Number(variant.variantId), quantity: 1, properties: {
      Bundle: `${label} · ${row.garments} pairs`,
      Colours: colourSummary(row.storeColours),
      Size: source.size,
      Length: source.length,
      _clx_pack_id: row.presetId,
      _clx_pack_attempt: selection.attemptId,
      _clx_pack_garments: String(row.garments),
      _clx_pack_view: JSON.stringify({v:1,size:view.size,length:view.length,pairs:view.pairs.map(pair=>({
        colour:pair.colour,image:pair.image,...(text(pair.imageColour)?{imageColour:pair.imageColour}:{})
      }))})
    }},
    route: {presetId: row.presetId, shopifyProductId: variant.productId,
      shopifyVariantId: variant.variantId, sku: variant.sku,
      supplierChildAsin: source.childAsin,
      supplierUrl: `https://www.amazon.com/dp/${source.childAsin}?th=1&psc=1`,
      supplierQuantity: 1, garments: row.garments},
    expectedTotalCents: PRICE_CENTS[selection.tier]
  };
}

/** Disabled by default; the installed AutoDS mapping must supply real catalog rows. */
const DISABLED_PACK_CATALOG = Object.freeze({schemaVersion: 1, enabled: false, rows: Object.freeze([])});

window.CelesteV10PackResolver={resolveSupplierPack};
})();
