import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const data = JSON.parse(fs.readFileSync(path.join(root, 'data/library.json'), 'utf8'));
assert.equal(data.ads.length, new Set(data.ads.map(a => a.id)).size, 'Unique original records');
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'data/media-manifest.json'), 'utf8'));
const policy = JSON.parse(fs.readFileSync(path.join(root, 'copy-policy.json'), 'utf8'));
function checkCopy(copy, expected, id) {
  assert.equal(copy.description, policy.credibility.description, `Owner-supplied credibility: ${id}`);
  assert.deepEqual(copy, expected, `Current copy follows reviewed policy: ${id}`);
  for (const field of ['primary', 'headline', 'description']) assert.equal(typeof copy[field], 'string', `Copy field: ${id}/${field}`);
  const offerText = copy.headline.normalize('NFKC').replace(/[\u{1F000}-\u{1FAFF}\u2600-\u27BF\uFE0F\u200D]/gu, '').replace(/\s+/g, ' ').trim().replace(/^BESTSELLER IS BACK IN STOCK · /, '');
  assert.equal(offerText, policy.offer.headline, `Offer-focused headline without product/brand prefixes: ${id}`);
  const headline = copy.headline.normalize('NFKC').toLowerCase().replaceAll('one', '1').replace(/buy 1,? get 1/, 'buy 1, get 1');
  assert.ok(headline.includes('buy 1, get 1 free') && headline.includes('$49.95') && headline.includes('free shipping'), `Offer in headline: ${id}`);
  assert.ok(!/\$|£|₹|%\s*off|buy\s*\d|free shipping|discount|coupon/i.test(copy.description.normalize('NFKC')), `No offer in description: ${id}`);
}
for (const ad of data.ads) {
  assert.ok(ad.sourceUrl.startsWith('https://app.foreplay.co/'), `Source URL: ${ad.id}`);
  assert.ok(Number.isFinite(ad.days) && ad.days >= 0, `Observed runtime: ${ad.id}`);
  assert.ok(ad.original, `Original media: ${ad.id}`);
  for (const media of [ad.original, ...ad.versions.map(v => v.image), ...ad.cards.flatMap(c => [c.original, c.generated, ...c.versions.map(v => v.image)])].filter(Boolean)) {
    assert.ok(media.startsWith('/media/'), 'Media stays within public assets');
    assert.ok(fs.existsSync(path.join(root, 'public', media)), `Media exists: ${media}`);
    assert.ok(manifest[path.basename(media)], `Media has provenance: ${media}`);
  }
  for (const version of ad.versions) {
    if (!version.archived) checkCopy(version.copy, policy.adaptations[ad.id].copy, `${ad.id}/${version.id}`);
    if (!version.archived) assert.ok(!version.copy.primary.includes('FALLSALE'), `Historical offer excluded from latest copy: ${ad.id}`);
  }
  checkCopy(ad.adaptedCopy, policy.adaptations[ad.id].copy, ad.id);
  for (const card of ad.cards) {
    for (const copy of [card.copy, ...card.versions.map(v => v.copy)]) checkCopy(copy, policy.adaptations[ad.id].cards[card.id], card.id);
  }
}
const fanka = data.ads.find(a => a.id === 'fb-05');
assert.ok(fanka.versions.find(v => v.id === 'oct10')?.prompt.includes('LINE GRAPHICS'), 'User-specified Fanka revision retained');
assert.ok(data.ads.find(a => a.id === '17-01-W1154').status === 'attention', 'Known mismatch remains unfinished');
assert.ok(data.ads.filter(a => a.cards.length).length > 0, 'Carousel card sequences imported');
for (const ad of data.ads.filter(a => a.cards.some(c => !c.generated))) {
  assert.equal(ad.status, 'attention', `Incomplete carousel is not marked complete: ${ad.id}`);
  assert.ok(ad.note.includes('Carousel incomplete:'), `Missing carousel cards are explained: ${ad.id}`);
}
console.log(`PASS: ${data.ads.length} unique ads; all source links, runtimes, media paths, historical versions and known review flags verified.`);

const variationsPolicy = JSON.parse(fs.readFileSync(path.join(root, 'copy-variations-policy.json'), 'utf8'));
const byId = new Map(data.ads.map(a => [a.id, a]));
for (const ad of data.ads) for (const target of [ad, ...ad.cards]) {
  assert.equal(target.copyVariations.length, 4, `Four other-ad options: ${target.id}`);
  const selection = target === ad ? variationsPolicy.foreplay[ad.id] : variationsPolicy.foreplay[ad.id].cards[target.id];
  assert.deepEqual(target.copyVariations.map(v => v.sourceAdId), selection.sourceAds);
  for (const v of target.copyVariations) {
    assert.notEqual(v.sourceAdId, ad.id);
    assert.equal(v.copy.primary, byId.get(v.sourceAdId).adaptedCopy.primary);
    assert.ok(variationsPolicy.offerHeadlines.includes(v.copy.headline));
    assert.ok(variationsPolicy.proofDescriptions.includes(v.copy.description));
  }
}
console.log('PASS: all ads and carousel cards have four reviewed, attributable cross-ad variations.');
