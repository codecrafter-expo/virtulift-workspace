const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const read = name => JSON.parse(fs.readFileSync(path.join(__dirname, name), 'utf8').replace(/^\uFEFF/, ''));
const audit = read('variant-audit.json');
const reviewed = read('closest-options-18-rows-NOT-AN-IMPORT.json');
const approval = read('approval-2026-10-24.json');
const labelApproval = read('label-based-options-2026-10-24.json');
const pendingGarments = read('remaining-six-trouser-options-REVIEW-ONLY.json');
const pendingByPair = new Map(pendingGarments.offers.map(offer => [`${offer.store_color}|${offer.store_size}`, offer]));
assert.equal(pendingGarments.approval_status, 'PENDING_GARMENT_AND_COLOR_APPROVAL');
assert.equal(pendingByPair.size, 3);
for (const offer of pendingGarments.offers) {
  assert(offer.in_stock && offer.item_price_usd <= pendingGarments.amazon_item_price_cap_usd);
  assert.equal(offer.supplier_size, '4X-Large');
  assert.equal(offer.store_size, '4XL');
}
const labelByPair = new Map(labelApproval.offers.map(offer => [`${offer.store_color}|${offer.store_size}`, offer]));
assert.equal(labelByPair.size, labelApproval.offers.length);
for (const offer of labelApproval.offers) {
  assert(offer.in_stock && offer.side_pockets && offer.item_price_usd <= labelApproval.amazon_item_price_cap_usd);
  assert.equal(offer.supplier_size, offer.store_size === '3XL' ? '3X-Large' : '4X-Large');
  assert.deepEqual(audit.filter(row => row.color === offer.store_color && row.size === offer.store_size).map(row => row.length).sort(), ['7/8 Length', 'Full Length']);
}
const approvedById = new Map(reviewed.map(row => [row.shopify_variant_id, row]));
const checks = new Map(approval.primary_offer_checks.map(row => [row.asin_from_offer_url, row]));
const rows = audit.map(row => {
  const review = approvedById.get(row.shopify_variant_id);
  const base = {shopify_variant_id: row.shopify_variant_id, shopify_sku: row.shopify_sku, color: row.color, size: row.size, length: row.length, connection_status: 'NOT_SAVED', monitoring_gate: 'NO_VERIFIED_OFF_THROUGHOUT_CONNECTION_PATH'};
  if (review) {
    const choice = review.options[0];
    const offerId = new URL(choice.source_offer_url).pathname.split('/').pop();
    const check = checks.get(offerId);
    assert(check && check.item_price_usd <= approval.amazon_item_price_cap_usd && check.in_stock);
    return {...base, sourcing_status: 'APPROVED_ALTERNATIVE', approval_record: 'approval-2026-10-24.json', selected_option: choice, current_amazon_readback: check, backup_options: review.options.slice(1), exact_autods_buy_id_verified: false, historical_caveats_note: 'Selected and backup option notes are preserved from the pre-approval review. Current approval status is defined by sourcing_status and approval_record.'};
  }
  if (row.price_status === 'ITEM_PRICE_AT_OR_BELOW_8_99') {
    return {...base, sourcing_status: 'PRIOR_CANDIDATE', historical_candidate: row, rechecked_this_turn: false};
  }
  const labelChoice = labelByPair.get(`${row.color}|${row.size}`);
  if (labelChoice) {
    return {...base, sourcing_status: 'APPROVED_LABEL_MATCH', approval_record: 'label-based-options-2026-10-24.json', selected_option: labelChoice, exact_autods_buy_id_verified: false, measurement_fit_verified: false, fit_rule: labelApproval.size_rule, supplier_length: labelApproval.supplier_length};
  }
  assert(['3XL', '4XL'].includes(row.size) && row.color !== 'Black');
  const pendingChoice = pendingByPair.get(`${row.color}|${row.size}`);
  assert(pendingChoice, 'Every current gap must have its review-only trouser alternative');
  return {...base, sourcing_status: 'PENDING_GARMENT_APPROVAL', selected_option: null, review_only_option: pendingChoice, review_record: 'remaining-six-trouser-options-REVIEW-ONLY.json', construction_caveat: pendingGarments.construction, exact_autods_buy_id_verified: false};
});
assert.equal(rows.length, 96);
assert.equal(new Set(rows.map(row => row.shopify_variant_id)).size, 96);
const counts = Object.fromEntries(['PRIOR_CANDIDATE', 'APPROVED_ALTERNATIVE', 'APPROVED_LABEL_MATCH', 'PENDING_GARMENT_APPROVAL'].map(status => [status, rows.filter(row => row.sourcing_status === status).length]));
assert.deepEqual(counts, {PRIOR_CANDIDATE: 58, APPROVED_ALTERNATIVE: 18, APPROVED_LABEL_MATCH: 14, PENDING_GARMENT_APPROVAL: 6});
for (const {color, size} of labelApproval.remaining_color_size_pairs) {
  assert.deepEqual(rows.filter(row => row.color === color && row.size === size && row.sourcing_status === 'PENDING_GARMENT_APPROVAL').map(row => row.length).sort(), ['7/8 Length', 'Full Length']);
}
const output = {product_id: '8021469331507', not_an_import_file: true, counts, saved_autods_mappings: 0, price_warning: 'Prices are dated observations, not a guaranteed future purchase ceiling.', rows};
fs.writeFileSync(path.join(__dirname, 'approved-plan-96-NOT-AN-IMPORT.json'), JSON.stringify(output, null, 2) + '\n');
// Preserve remaining-20 as the pre-waiver snapshot; this is the current gap list.
fs.writeFileSync(path.join(__dirname, 'remaining-current-NOT-AN-IMPORT.json'), JSON.stringify(rows.filter(row => row.sourcing_status === 'PENDING_GARMENT_APPROVAL'), null, 2) + '\n');
console.log(JSON.stringify({counts, unique_variant_ids: rows.length, saved_autods_mappings: 0}, null, 2));
