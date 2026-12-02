/* Attach evidence files to Shopify's chargeback response form.
 *
 * Why this exists: the admin's upload dialog keeps its <input type="file">
 * inside a shadow root, so it has no accessibility ref and a browser-automation
 * uploader cannot address it. Clicking "Add files" opens a native OS picker
 * that automation cannot drive either.
 *
 * The bridge: put a normal file input in the light DOM, let the automation
 * tool fill it with real File objects, then hand those same File objects to
 * Shopify's own input and fire the events a real file pick would fire. The
 * files are genuine and the page's own upload code does the rest.
 *
 * Procedure, per evidence slot:
 *   1. Click the slot's upload icon so its dialog opens.
 *   2. Run STEP 1 below. It finds Shopify's input and creates the bridge.
 *   3. Upload the file(s) to the bridge (ref comes from a find for
 *      "Claude upload bridge"). The input is multiple, so a slot can take
 *      several files at once.
 *   4. Run STEP 2 below to hand them over.
 *   5. Click Save in the dialog.
 *   6. After the last slot, run STEP 3 to remove the bridge.
 *
 * Limits the form enforces: .png, .jpg or .pdf; 2.5 MB per field; 3.5 MB total
 * across all four fields. Check sizes before starting.
 */

// ---- STEP 1: find Shopify's input, create the bridge -----------------
(() => {
  const walk = (root, depth) => {
    if (depth > 12 || !root) return null;
    let els = [];
    try { els = Array.from(root.querySelectorAll('*')); } catch (e) { return null; }
    for (const el of els) {
      if (el.tagName === 'INPUT' && el.type === 'file' && el.id !== 'claude-upload-bridge') return el;
      if (el.shadowRoot) { const hit = walk(el.shadowRoot, depth + 1); if (hit) return hit; }
    }
    return null;
  };
  window.__cbTarget = walk(document, 0);

  let helper = document.getElementById('claude-upload-bridge');
  if (!helper) {
    helper = document.createElement('input');
    helper.type = 'file';
    helper.id = 'claude-upload-bridge';
    helper.multiple = true;
    helper.accept = (window.__cbTarget && window.__cbTarget.accept) || 'image/png,image/jpeg,application/pdf';
    helper.setAttribute('aria-label', 'Claude upload bridge');
    helper.style.cssText = 'position:fixed;left:8px;bottom:8px;z-index:2147483647;width:260px';
    document.body.appendChild(helper);
  }
  helper.value = '';
  return {
    dialog: document.querySelector('[role=dialog] h2')?.innerText || null,
    targetFound: !!window.__cbTarget,
  };
})();

// ---- STEP 2: hand the files to Shopify's input -----------------------
(() => {
  const helper = document.getElementById('claude-upload-bridge');
  const target = window.__cbTarget;
  if (!helper || !helper.files.length) return { ok: false, why: 'bridge empty' };
  if (!target || !target.isConnected) return { ok: false, why: 'target input gone' };

  const dt = new DataTransfer();
  for (const f of helper.files) dt.items.add(f);
  target.files = dt.files;

  // composed:true matters: without it the event will not cross the shadow
  // boundary and the page never learns a file was chosen.
  target.dispatchEvent(new Event('input',  { bubbles: true, composed: true }));
  target.dispatchEvent(new Event('change', { bubbles: true, composed: true }));

  return { ok: true, files: Array.from(target.files).map((f) => f.name) };
})();

// ---- STEP 3: clean up ------------------------------------------------
(() => {
  const helper = document.getElementById('claude-upload-bridge');
  if (helper) helper.remove();
  delete window.__cbTarget;
  return { bridgeRemoved: !document.getElementById('claude-upload-bridge') };
})();
