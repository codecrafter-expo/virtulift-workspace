const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

(async () => {
  let receiptVersion = 'first', renderedVersion = 'first', tick, offline = false;
  const cleared = [];
  const frame = { isConnected: true, src: '/foreplay/', contentWindow: { location: { hash: '#fb-01' } },
    contentDocument: { querySelector: () => ({ dataset: { libraryVersion: renderedVersion } }) } };
  const context = { window: { scrollTo() {} }, document: { hidden: false, getElementById: () => ({}), querySelector: () => frame },
    setInterval: fn => { tick = fn; return 42; }, clearInterval: id => cleared.push(id), encodeURIComponent,
    fetch: async () => { if (offline) throw Error('offline'); return { ok: true, json: async () => ({ syncedAt: receiptVersion }) }; } };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../foreplay.js'), 'utf8'), context);
  context.window.ForeplayWinners.paint();
  await new Promise(setImmediate);
  assert.equal(frame.src, '/foreplay/', 'No reload for unchanged library');
  receiptVersion = 'second'; await tick();
  assert.equal(frame.src, '/foreplay/?updated=second#fb-01', 'New snapshot reloads automatically and retains the ad anchor');
  renderedVersion = 'second'; frame.src = 'unchanged-marker'; await tick();
  assert.equal(frame.src, 'unchanged-marker', 'No repeated reload once current');
  offline = true; await tick(); assert.equal(frame.src, 'unchanged-marker', 'Keep the loaded library during a network failure');
  frame.isConnected = false; await tick(); assert.ok(cleared.includes(42), 'Stop polling after leaving the tab');
  console.log('PASS: automatic refresh, unchanged behavior, ad anchors, network fallback, and timer cleanup.');
})().catch(error => { console.error(error); process.exitCode = 1; });
