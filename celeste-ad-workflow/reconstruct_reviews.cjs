// Reproduce only the inspected page selection functions, never run the page script.
const fs = require('fs');
const path = require('path');
const root = __dirname;
function hashSeed(value) {
  let h = 2166136261 >>> 0;
  for (const c of value) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0;
  return h;
}
function mulberry32(a) {
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const config = JSON.parse(fs.readFileSync(path.join(root, 'sources/review-config.json'), 'utf8'));
const input = JSON.parse(fs.readFileSync(path.join(root, 'sources/reviews-pool.json'), 'utf8'));
const seen = new Set();
const rows = input.filter(r => {
  r.review_id = String(r.review_id || '').trim();
  if (!r.review_id) throw new Error('Missing ID: implement source stableHash before continuing.');
  if (!String(r.review_body || '').trim() || seen.has(r.review_id)) return false;
  seen.add(r.review_id); return true;
});
rows.sort((a,b) => a.review_id < b.review_id ? -1 : a.review_id > b.review_id ? 1 : 0);
const rng = mulberry32(hashSeed(config['data-reviews-seed']) || 1);
for (let i = rows.length - 1; i > 0; i--) {
  const j = Math.floor(rng() * (i + 1));
  [rows[i], rows[j]] = [rows[j], rows[i]];
}
const selected = rows.slice(0, Number(config['data-reviews-per-product-cap']));
const output = path.join(root, 'sources/product-page-reviews.json');
if (fs.existsSync(output)) {
  const previous = JSON.parse(fs.readFileSync(output, 'utf8'));
  if (previous.map(r=>r.review_id).join() !== selected.map(r=>r.review_id).join())
    throw new Error('Selection changed; review source/config before overwriting.');
}
fs.writeFileSync(output, JSON.stringify(selected, null, 2));
console.log(`Reconstructed ${selected.length} unique page reviews from ${rows.length} records.`);
