import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import { arrivalDate } from '../../celeste-checkout-functions/extensions/celeste-delivery-customization/src/delivery-date.js';

const liquid = fs.readFileSync(new URL('./after/sections/clx-square-pdp.liquid', import.meta.url), 'utf8');
const script = liquid.split('<script data-clx-ship-js>')[1].split('  function init(root)')[0]
  .replace('(function () {', '').replace(/\{\{ section.settings.sq_ship_cutoff_hour \| default: 14 \}\}/, '14');
const box = {Intl, Date};
vm.createContext(box);
vm.runInContext(script, box);
const cases = [
  ['2026-10-24T17:59:59Z', '2026-10-24', false],
  ['2026-10-24T18:00:00Z', '2026-10-24', true],
  ['2026-10-25T03:59:00Z', '2026-10-24', true],
  ['2026-10-25T04:00:00Z', '2026-10-25', false],
  ['2026-11-01T18:59:59Z', '2026-11-01', false],
  ['2026-11-01T19:00:00Z', '2026-11-01', true],
  ['2026-12-31T19:00:00Z', '2026-12-31', true],
];
for (const [instant, date, after] of cases) {
  for (const days of [4, 2]) {
    assert.equal(box.shortDate(box.addBusinessDays(new Date(instant), days)), arrivalDate(date, days, after));
  }
}
console.log(`PASS: ${cases.length * 2} product/checkout comparisons; browser TZ=${process.env.TZ}`);
