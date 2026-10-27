/* Exercise the supplier-combination gate as it is actually shipped, for both offers.
 *
 * The gate decides what a shopper can click, so a mistake in it either lets through a
 * colour mix the supplier cannot box, or paints the rails into a corner where nothing is
 * selectable. Both are silent on the page. These run the real `remainderFor` text lifted
 * out of dist/snippets/clx-pdp-quad-script.liquid, plus a replay of the choose/auto-fill
 * rule around it, against the packs that are on the product.
 *
 *   node test_gate.js
 */
'use strict';
const fs = require('fs');
const path = require('path');

const SNIPPET = path.join(__dirname, 'dist', 'snippets', 'clx-pdp-quad-script.liquid');
const src = fs.readFileSync(SNIPPET, 'utf8');
const GATE = JSON.parse(fs.readFileSync(
  path.join(__dirname, 'data', 'allowed-colour-sets.json'), 'utf8'));
const PALETTE = GATE.palette;

/* Pull the shipped function out by name rather than retyping it, so this test fails if
 * the real one is edited to something that no longer behaves. */
function lift(name) {
  const at = src.indexOf('function ' + name + '(');
  if (at < 0) throw new Error('cannot find function ' + name + ' in the snippet');
  let i = src.indexOf('{', at), depth = 0, end = -1;
  for (let j = i; j < src.length; j++) {
    if (src[j] === '{') depth++;
    else if (src[j] === '}') { depth--; if (depth === 0) { end = j + 1; break; } }
  }
  if (end < 0) throw new Error('unbalanced braces in ' + name);
  return src.slice(at, end);
}
const REMAINDER_SRC = lift('remainderFor');

let fails = 0;
function ok(name, cond, extra) {
  if (!cond) fails++;
  console.log((cond ? '  PASS  ' : '  FAIL  ') + name + (extra ? '  ' + extra : ''));
}

/* One gate instance: the offer's sets, narrowed to a Length the way applyLength() does. */
function makeGate(offerKey, picks, length) {
  const off = GATE.offers[offerKey];
  const live = off.sets.filter(s =>
    !(s.lengths && s.lengths.length && length && s.lengths.indexOf(length) < 0));
  const SETS = live.map(s => s.colours.slice().sort());
  const PACKS = live.slice();
  const remainderFor = new Function('SETS', 'PACKS',
    REMAINDER_SRC + '; return remainderFor;')(SETS, PACKS);
  const ROLES = Array.from({length: picks}, (_, i) => i ? 'pick' + (i + 1) : 'paid');
  return {SETS, PACKS, remainderFor, ROLES, offerKey};
}

/* ---- the page's own rule: keep the rails before the one touched, refill the rest ---- */
function chooseFrom(g, state, ri, colour) {
  const prefix = [];
  for (let i = 0; i < ri; i++) if (state[g.ROLES[i]]) prefix.push(state[g.ROLES[i]]);
  prefix.push(colour);
  const hit = g.remainderFor(prefix);
  if (!hit) return null;
  const next = Object.assign({}, state);
  next[g.ROLES[ri]] = colour;
  hit.rest.forEach((c, k) => { if (g.ROLES[ri + 1 + k]) next[g.ROLES[ri + 1 + k]] = c; });
  return next;
}
const asSet = (g, st) => g.ROLES.map(r => st[r]).slice().sort();
function isAllowed(g, st) {
  const s = asSet(g, st);
  return g.SETS.some(t => t.length === s.length && t.every((v, i) => v === s[i]));
}
/* Exactly what paintGate() shows on rail ri. */
function shownAt(g, st, ri) {
  const prefix = [];
  for (let i = 0; i < ri; i++) if (st[g.ROLES[i]]) prefix.push(st[g.ROLES[i]]);
  return PALETTE.filter(c => !!g.remainderFor(prefix.concat([c])));
}

function exercise(label, g) {
  console.log('\n--- ' + label + ' (' + g.SETS.length + ' sets, ' + g.ROLES.length + ' picks) ---');

  ok('sets exist', g.SETS.length > 0);
  ok('every set is ' + g.ROLES.length + ' pairs', g.SETS.every(s => s.length === g.ROLES.length));
  const stray = [...new Set(g.SETS.flat())].filter(c => !PALETTE.includes(c));
  ok('every set colour is in the palette', stray.length === 0, JSON.stringify(stray));

  // opening state, as reseed() computes it
  const open = chooseFrom(g, {}, 0, shownAt(g, {}, 0)[0]);
  ok('opens on a real pack', open !== null && isAllowed(g, open),
     JSON.stringify(asSet(g, open || {})));

  // every reachable state is a shippable pack, and nothing offered is then refused
  let states = [open], seen = new Set([asSet(g, open).join('|')]), bad = [];
  for (let d = 0; d < 3; d++) {
    const next = [];
    for (const st of states) {
      for (let ri = 0; ri < g.ROLES.length; ri++) {
        for (const c of shownAt(g, st, ri)) {
          const got = chooseFrom(g, st, ri, c);
          if (!got) { bad.push('rail ' + (ri + 1) + ' offered ' + c + ' then refused it'); continue; }
          if (!isAllowed(g, got)) bad.push(g.ROLES[ri] + '=' + c + ' -> ' + asSet(g, got).join('/'));
          const k = asSet(g, got).join('|');
          if (!seen.has(k)) { seen.add(k); next.push(got); }
        }
      }
    }
    states = next;
  }
  ok('every state reachable in 3 picks is a shippable pack', bad.length === 0,
     bad.slice(0, 3).join(' ; '));

  // no rail can ever be left empty - with hiding, an empty rail is an invisible dead end
  const dead = [];
  for (const st of [open, ...states.slice(0, 80)]) {
    for (let ri = 0; ri < g.ROLES.length; ri++) {
      if (shownAt(g, st, ri).length === 0) dead.push(asSet(g, st).join('/') + ' rail ' + (ri + 1));
    }
  }
  ok('no rail is ever left with nothing shown', dead.length === 0, dead.slice(0, 3).join(' ; '));

  // the shopper can reach every pack the owner listed
  const missing = g.SETS.map(s => s.join('|')).filter(k => !seen.has(k));
  ok('all ' + g.SETS.length + ' packs are reachable', missing.length === 0, missing.join(' ; '));

  // order-independence: the supplier does not care which rail a colour landed on
  if (g.ROLES.length >= 2) {
    const probe = g.SETS[g.SETS.length - 1];
    const a = g.remainderFor([probe[0], probe[1]]);
    const b = g.remainderFor([probe[1], probe[0]]);
    ok('a pack is matched regardless of rail order',
       !!a && !!b && a.rest.slice().sort().join('|') === b.rest.slice().sort().join('|'));
  }

  // the gate actually refuses things
  ok('an all-one-colour mix outside the packs is refused',
     PALETTE.some(c => !g.remainderFor(Array(g.ROLES.length).fill(c))));

  return {shown1: shownAt(g, {}, 0), seen};
}

// ---------------------------------------------------------------- Buy 1 Get 1, Leafigure
const b1Full = makeGate('b1g1f', 2, 'Full Length');
const r1 = exercise('b1g1f / Full Length (Leafigure Regular)', b1Full);
ok('six colours are offered', r1.shown1.length === 6, r1.shown1.join(', '));

/* The point of swapping Evening Red out for Teal: every colour on this page has a solid
 * 2-pack, so a shopper can take two matching pairs of any of them. Evening Red could only
 * ever arrive beside Black, because Leafigure sells no solid Red. */
const noPair = r1.shown1.filter(c => !b1Full.SETS.some(s => s[0] === c && s[1] === c));
ok('every colour offered can be had as a matching pair', noPair.length === 0,
   noPair.join(', '));
ok('Teal is one of them', r1.shown1.includes('Teal'));
ok('Evening Red is not on this page - Leafigure has no solid Red',
   !r1.shown1.includes('Evening Red'));
ok('Hot Fudge pairs with Black or itself',
   shownAt(b1Full, {paid: 'Hot Fudge'}, 1).sort().join(',') === 'Black,Hot Fudge',
   shownAt(b1Full, {paid: 'Hot Fudge'}, 1).join(', '));

const b1Capri = makeGate('b1g1f', 2, '7/8 Length');
const r2 = exercise('b1g1f / 7/8 Length (Leafigure Capri)', b1Capri);
ok('the Capri cut offers fewer colours than the Regular cut',
   r2.shown1.length < r1.shown1.length, r2.shown1.join(', '));
ok('Teal and Hot Fudge are absent on 7/8 - no Capri pack has them',
   !r2.shown1.includes('Teal') && !r2.shown1.includes('Hot Fudge'));

// ---------------------------------------------------------------- Buy 2 Get 2, CAMPSNAIL
const b2 = makeGate('b2g2f', 4, 'Full Length');
const r3 = exercise('b2g2f (CAMPSNAIL Two Pockets)', b2);
ok('Hot Fudge is not offered - no pocket 4-pack contains Coffee',
   !r3.shown1.includes('Hot Fudge'), r3.shown1.join(', '));
ok('the other five are offered', r3.shown1.length === 5, r3.shown1.join(', '));
ok('b2g2f ignores Length - CAMPSNAIL has no length dimension',
   makeGate('b2g2f', 4, '7/8 Length').SETS.length === b2.SETS.length);

// ------------------------------------------------- the two offers share one palette
const b1Colours = new Set(GATE.offers.b1g1f.sets.flatMap(s => s.colours));
const b2Colours = new Set(GATE.offers.b2g2f.sets.flatMap(s => s.colours));
console.log('\n--- across the two offers ---');
/* The two products carry different six-colour lists on purpose: Teal where the other has
 * Evening Red. Four colours are shared; each offer has what only its own supplier sells. */
const shared = [...b1Colours].filter(c => b2Colours.has(c)).sort();
ok('four colours are common to both offers', shared.length === 4, shared.join(', '));
ok('Teal is exclusive to the 2-pack offer',
   b1Colours.has('Teal') && !b2Colours.has('Teal'));
ok('Evening Red is exclusive to the 4-pack offer',
   b2Colours.has('Evening Red') && !b1Colours.has('Evening Red'));
ok('Hot Fudge is exclusive to the 2-pack offer',
   b1Colours.has('Hot Fudge') && !b2Colours.has('Hot Fudge'));
ok('the palette is exactly the union of the two offers',
   new Set([...b1Colours, ...b2Colours]).size === PALETTE.length,
   [...new Set([...b1Colours, ...b2Colours])].sort().join(', '));
ok('neither page shows more than six colours',
   b1Colours.size <= 6 && b2Colours.size <= 6,
   'b1g1f ' + b1Colours.size + ', b2g2f ' + b2Colours.size);

// ------------------------------------------------- every set names a buyable ASIN
console.log('\n--- fulfilment ---');
let noAsin = [];
for (const [key, off] of Object.entries(GATE.offers)) {
  for (const s of off.sets) {
    if (!s.asins || !Object.keys(s.asins).length) noAsin.push(key + ' ' + s.supplier_pack);
  }
}
ok('every pack carries at least one ASIN', noAsin.length === 0, noAsin.join(' ; '));
const sizes = GATE.size_map;
ok('XS and 4XL are recorded as unsuppliable',
   sizes.XS === null && sizes['4XL'] === null);
ok('S-M, L-XL and XX-L cover S through 2XL',
   ['S', 'M', 'L', 'XL', '2XL'].every(k => !!sizes[k]));

console.log('\n' + (fails ? fails + ' FAILURE(S)' : 'all gate checks passed'));
process.exit(fails ? 1 : 0);
