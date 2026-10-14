import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const data = JSON.parse(fs.readFileSync(path.join(root, 'data/library.json'), 'utf8'));
assert.equal(data.ads.length, new Set(data.ads.map(a => a.id)).size, 'Unique original records');
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'data/media-manifest.json'), 'utf8'));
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
    if (!version.archived) for (const field of ['primary', 'headline', 'description']) assert.ok(version.copy[field]?.trim(), `Complete version copy: ${ad.id}/${version.id}/${field}`);
    if (!version.archived) assert.ok(!version.copy.primary.includes('FALLSALE'), `Historical offer excluded from latest copy: ${ad.id}`);
  }
  for (const copy of [ad.adaptedCopy, ...ad.cards.flatMap(c => [c.copy, ...c.versions.map(v => v.copy)])]) {
    for (const field of ['primary', 'headline', 'description']) assert.ok(copy?.[field]?.trim(), `Complete ad and carousel copy: ${ad.id}/${field}`);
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
