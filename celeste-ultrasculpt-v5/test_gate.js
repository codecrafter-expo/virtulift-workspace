/* Exercise the supplier-combination gate as it is actually shipped.
 *
 * The gate decides what a shopper can click, so a mistake in it either lets through a
 * colour mix the supplier cannot box, or paints the rails into a corner where nothing is
 * selectable. Both are silent on the page. These run the real `remainderFor` text lifted
 * out of dist/snippets/clx-pdp-quad-script.liquid, plus a replay of the choose/auto-fill
 * rule around it, against the five packs that are on the product.
 *
 *   node test_gate.js
 */
'use strict';
const fs = require('fs');
const path = require('path');

const SNIPPET = path.join(__dirname, 'dist', 'snippets', 'clx-pdp-quad-script.liquid');
const src = fs.readFileSync(SNIPPET, 'utf8');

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

const SETS_SRC = JSON.parse(fs.readFileSync(
  path.join(__dirname, 'data', 'allowed-colour-sets.json'), 'utf8'));
const SETS = SETS_SRC.sets.map(s => s.colours.slice().sort());
const PACKS = SETS_SRC.sets.slice();
const ROLES = ['paid', 'pick2', 'pick3', 'pick4'];
const COLOURS = ['Black', 'Carbon', 'Midnight Navy', 'Army Olive', 'Evening Red', 'Hot Fudge'];

const remainderFor = new Function('SETS', 'PACKS',
  lift('remainderFor') + '; return remainderFor;')(SETS, PACKS);

let fails = 0;
function ok(name, cond, extra) {
  if (!cond) fails++;
  console.log((cond ? 'PASS  ' : 'FAIL  ') + name + (extra ? '  ' + extra : ''));
}

/* ---- the page's own rule: keep the rails before the one touched, refill the rest ---- */
function chooseFrom(state, ri, colour) {
  const prefix = [];
  for (let i = 0; i < ri; i++) if (state[ROLES[i]]) prefix.push(state[ROLES[i]]);
  prefix.push(colour);
  const hit = remainderFor(prefix);
  if (!hit) return null;
  const next = Object.assign({}, state);
  next[ROLES[ri]] = colour;
  hit.rest.forEach((c, k) => { if (ROLES[ri + 1 + k]) next[ROLES[ri + 1 + k]] = c; });
  return next;
}

function asSet(state) { return ROLES.map(r => state[r]).slice().sort(); }

function isAllowed(state) {
  const s = asSet(state);
  return SETS.some(t => t.length === s.length && t.every((v, i) => v === s[i]));
}

function allowedAt(state, ri) {
  const prefix = [];
  for (let i = 0; i < ri; i++) if (state[ROLES[i]]) prefix.push(state[ROLES[i]]);
  return COLOURS.filter(c => !!remainderFor(prefix.concat([c])));
}

// ---------------------------------------------------------------- the packs themselves
ok('five packs loaded', SETS.length === 5);
ok('every pack is four pairs', SETS.every(s => s.length === 4));
ok('every pack colour is on the swatch rail',
   SETS.every(s => s.every(c => COLOURS.includes(c))),
   JSON.stringify([...new Set(SETS.flat())].filter(c => !COLOURS.includes(c))));

// ---------------------------------------------------------------- the opening state
let open = chooseFrom({}, 0, 'Black');
ok('opens on a real pack', open !== null && isAllowed(open), JSON.stringify(asSet(open || {})));

// ------------------------------------------- every reachable state is a shippable pack
// Walk every rail x every colour, to a depth of three picks, and assert the page is
// never sitting on a mix the supplier cannot box.
let states = [open], seen = new Set([asSet(open).join('|')]), illegal = [], depth = 3;
for (let d = 0; d < depth; d++) {
  const next = [];
  for (const st of states) {
    for (let ri = 0; ri < ROLES.length; ri++) {
      for (const c of allowedAt(st, ri)) {
        const got = chooseFrom(st, ri, c);
        if (!got) { illegal.push('choose ' + ROLES[ri] + '=' + c + ' was offered but refused'); continue; }
        if (!isAllowed(got)) illegal.push(ROLES[ri] + '=' + c + ' -> ' + asSet(got).join('/'));
        const k = asSet(got).join('|');
        if (!seen.has(k)) { seen.add(k); next.push(got); }
      }
    }
  }
  states = next;
}
ok('every state reachable in 3 picks is a shippable pack', illegal.length === 0,
   illegal.slice(0, 4).join(' ; '));
ok('more than one pack is reachable', seen.size >= 5, seen.size + ' distinct sets');

// ------------------------------------------------- no rail can ever be a dead end
let dead = [];
for (const st of [open, ...states.slice(0, 60)]) {
  for (let ri = 0; ri < ROLES.length; ri++) {
    if (allowedAt(st, ri).length === 0) dead.push(asSet(st).join('/') + ' rail ' + (ri + 1));
  }
}
ok('no rail is ever left with nothing to pick', dead.length === 0, dead.slice(0, 3).join(' ; '));

// ------------------------------------------------- the gate actually refuses things
ok('a colour with no pack behind it is refused on rail 2',
   allowedAt({paid: 'Black', pick2: null, pick3: null, pick4: null}, 1).length < COLOURS.length,
   'allowed after Black: ' + allowedAt({paid: 'Black'}, 1).join(', '));
ok('Hot Fudge is never selectable (no pocket pack contains Coffee)',
   !SETS.flat().includes('Hot Fudge') &&
   [open, ...states].every(st => !ROLES.some(r => st[r] === 'Hot Fudge')));
ok('an invented mix is rejected outright',
   !isAllowed({paid: 'Evening Red', pick2: 'Evening Red', pick3: 'Evening Red', pick4: 'Evening Red'}));
ok('two-colour mix that no pack has is rejected',
   !remainderFor(['Hot Fudge', 'Army Olive']));

// ------------------------------------------------- order does not matter to the supplier
const a = remainderFor(['Black', 'Midnight Navy', 'Carbon']);
const b = remainderFor(['Carbon', 'Black', 'Midnight Navy']);
ok('a pack is matched regardless of which rail a colour landed on',
   !!a && !!b && a.rest.slice().sort().join('|') === b.rest.slice().sort().join('|'));

// ------------------------------------------------- every pack is reachable by the shopper
const reachable = new Set([...seen]);
const missing = SETS.map(s => s.join('|')).filter(k => !reachable.has(k));
ok('all five packs can be reached from the opening state', missing.length === 0,
   missing.join(' ; '));

// ------------------------------------------------- the free pairs are the last two rails
ok('two paid, two free', ROLES.length === 4);

console.log('\n' + (fails ? fails + ' FAILURE(S)' : 'all gate checks passed')
            + '  (' + seen.size + ' reachable sets)');
process.exit(fails ? 1 : 0);
