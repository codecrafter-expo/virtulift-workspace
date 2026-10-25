const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const before = JSON.parse(fs.readFileSync(path.join(__dirname, 'shopify-before.json'), 'utf8')).data.product;
const source = JSON.parse(fs.readFileSync(path.join(__dirname, '../v3-budget-mapping-2026-10-23/approved-plan-96-NOT-AN-IMPORT.json'), 'utf8'));
assert.equal(before.id, 'gid://shopify/Product/8021462777907');
const rows = before.variants.nodes.map(v => {
  const p = source.rows.find(r => `${r.color} / ${r.length} / ${r.size}` === v.title);
  assert.ok(p, v.title);
  const asin = p.historical_candidate?.prior_candidate_asin || p.selected_option?.source_offer_url?.match(/\/dp\/([A-Z0-9]{10})/)?.[1];
  assert.match(asin || '', /^B[A-Z0-9]{9}$/);
  return {productId:'8021462777907', variantId:v.id, title:v.title, sku:v.sku || `CL-V2-${v.id.split('/').pop()}`, asin, status:'PREPARED_NOT_SAVED'};
});
assert.equal(rows.length, 96);
assert.equal(new Set(rows.map(r => r.sku)).size, 96);
const csv = ['ProductId,BuyId,Supplier,SupplierRegion,VariantSKU', ...rows.map(r => [r.productId,r.asin,'amazon','us',r.sku].join(','))].join('\r\n')+'\r\n';
fs.writeFileSync(path.join(__dirname, 'v2-only-96-mappings.csv'), csv);
fs.writeFileSync(path.join(__dirname, 'v2-mapping-manifest.json'), JSON.stringify({testMonitoringException:true,productId:before.id,savedMappings:0,rows},null,2)+'\n');
console.log(JSON.stringify({rows:rows.length,uniqueSkus:new Set(rows.map(r=>r.sku)).size,productId:before.id,uniqueSupplierChildren:new Set(rows.map(r=>r.asin)).size}));
