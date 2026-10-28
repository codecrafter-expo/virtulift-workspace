const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

(async () => {
  let receiptVersion = 'first', renderedVersion = 'first', tick, offline = false;
  const cleared = [];
  let contentHeight = 2000, resized, disconnected = 0;
  let messageHandler, placeholderRemoved = false;
  const classes = new Set();
  const main = { getBoundingClientRect: () => ({ height: contentHeight }) };
  const frame = { isConnected: true, src: '/foreplay/', contentWindow: { postMessage() {}, location: { hash: '#fb-01' } },
    classList: { add: name => classes.add(name), remove: name => classes.delete(name) }, before() {}, getBoundingClientRect: () => ({ height: contentHeight }),
    style: {}, contentDocument: { documentElement: { style: {} }, querySelector: selector => selector === 'main' ? main : ({ dataset: { libraryVersion: renderedVersion } }) } };
  const context = { window: { scrollTo() {}, location: { origin: 'https://leggings-ad-library.vercel.app' }, addEventListener(type, fn) { messageHandler = fn; }, removeEventListener() {} }, document: { body: { style: { overflow: 'auto' } }, createElement: () => ({ style: {}, remove() { placeholderRemoved = true; } }), hidden: false, getElementById: () => ({}), querySelector: () => frame },
    setInterval: fn => { tick = fn; return 42; }, clearInterval: id => cleared.push(id), encodeURIComponent,
    ResizeObserver: class { constructor(callback) { resized = callback; } observe() {} disconnect() { disconnected++; } },
    fetch: async () => { if (offline) throw Error('offline'); return { ok: true, json: async () => ({ syncedAt: receiptVersion }) }; } };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../foreplay.js'), 'utf8'), context);
  context.window.ForeplayWinners.paint();
  await new Promise(setImmediate);
  assert.equal(frame.src, '/foreplay/', 'No reload for unchanged library');
  assert.equal(frame.style.height, '2000px', 'Review uses the full content height');
  assert.equal(frame.contentDocument.documentElement.style.overflow, 'hidden', 'No nested scrollbar');
  contentHeight = 500; resized();
  assert.equal(frame.style.height, '500px', 'Filtering to a shortlist shrinks the frame');
  const event = { origin: 'https://leggings-ad-library.vercel.app', source: frame.contentWindow, data: { type: 'celeste-ad-dialog', open: true } };
  messageHandler({ ...event, origin: 'https://untrusted.example' });
  assert.equal(classes.size, 0, 'Ignore other origins');
  messageHandler({ ...event, source: {} });
  assert.equal(classes.size, 0, 'Ignore other windows');
  messageHandler(event);
  assert.ok(classes.has('ad-modal-frame'), 'Dialog iframe fills the real viewport');
  assert.equal(context.document.body.style.overflow, 'hidden');
  contentHeight = 999; resized();
  assert.equal(frame.style.height, '500px', 'Resize observer cannot stretch an open dialog');
  receiptVersion = 'second'; await tick();
  assert.equal(frame.src, '/foreplay/', 'Do not interrupt an open dialog with a refresh');
  messageHandler({ ...event, data: { ...event.data, open: false } });
  assert.equal(classes.size, 0);
  assert.equal(context.document.body.style.overflow, 'auto');
  assert.equal(frame.style.height, '999px');
  assert.ok(placeholderRemoved, 'Restore the page layout on close');
  receiptVersion = 'second'; await tick();
  assert.equal(frame.src, '/foreplay/?updated=second#fb-01', 'New snapshot reloads automatically and retains the ad anchor');
  renderedVersion = 'second'; frame.src = 'unchanged-marker'; await tick();
  assert.equal(frame.src, 'unchanged-marker', 'No repeated reload once current');
  offline = true; await tick(); assert.equal(frame.src, 'unchanged-marker', 'Keep the loaded library during a network failure');
  frame.isConnected = false; await tick(); assert.ok(cleared.includes(42), 'Stop polling after leaving the tab');
  assert.ok(disconnected > 0, 'Release the content observer after leaving the tab');
  console.log('PASS: automatic refresh, unchanged behavior, ad anchors, network fallback, timer cleanup, and dialog viewport/refresh isolation.');
})().catch(error => { console.error(error); process.exitCode = 1; });
