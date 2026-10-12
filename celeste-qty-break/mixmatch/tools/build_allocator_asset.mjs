// Generate the browser copy of the free-item rule from the Function's own source.
//
//     node tools/build_allocator_asset.mjs
//
// The widget loads as a classic script, so it cannot import an ES module directly. Rather than
// hand-maintaining a second copy of the rule - the exact drift this whole exercise exists to
// prevent - the asset is GENERATED from checkout/free_allocator.mjs and must never be edited by
// hand. free_allocator.test.mjs runs the generated file and the module over the same random
// baskets and fails if they ever disagree.
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const SRC = join(ROOT, 'checkout', 'free_allocator.mjs');
const OUT = join(ROOT, 'theme', 'assets', 'clx-free-allocator.js');

const source = readFileSync(SRC, 'utf8');
const body = source.replace(/^export\s+function\s+/gm, 'function ');

const asset = `/* GENERATED from checkout/free_allocator.mjs - do not edit by hand.
   Regenerate: node tools/build_allocator_asset.mjs
   This is the same arithmetic the discount Function runs, so the price the shopper is shown on
   the PDP is the price Shopify will charge. */
(function (root) {
${body.split('\n').map(l => (l ? '  ' + l : l)).join('\n')}
  root.ClxFreeAllocator = { freeUnitCount: freeUnitCount, offerLabel: offerLabel, allocateFree: allocateFree };
})(typeof window !== 'undefined' ? window : globalThis);
`;

mkdirSync(dirname(OUT), {recursive: true});
writeFileSync(OUT, asset, 'utf8');
console.log('wrote %s (%d bytes) from %s', OUT.replace(ROOT, '.'), asset.length, SRC.replace(ROOT, '.'));
