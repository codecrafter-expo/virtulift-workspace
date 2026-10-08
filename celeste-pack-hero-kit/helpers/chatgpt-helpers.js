/* Celeste pack hero kit - in-page helpers for chatgpt.com.
   Inject ONCE per page load with the Chrome extension's javascript tool (paste this whole file).
   v4 (2026-10-06): ChatGPT now renders generated images from blob: object URLs (alt "Generated image N")
   instead of /backend-api/estuary/content URLs, and shows the user's own uploads with alt "User attachment".
   v3 only knew the old address, so grab() waited forever. v4 detects both forms. Selectors are defensive;
   if one returns nothing, locate the element with find() instead and carry on.

   NEVER return image URLs from these helpers or print them: the old-style URLs carry signed query strings
   and the transcript's DLP filter blocks any output that contains them. Everything below returns counts,
   sizes, short ids and statuses only. Never return genImgs() itself - it holds the URLs.

   Usage per job:
     __CL.mark()              before sending   (remembers which generated images already exist)
     ...upload files, type prompt, click send by ref, confirm ChatGPT is generating...
     __CL.grab(1)             starts an in-page wait; it keeps running even if a tool call times out
     __CL.status()            poll until grab === 'done'. Each call also advances the wait, so it completes
                              even when Chrome throttles timers in a hidden tab.
     await __CL.grabNow(1)    optional one-shot: fetches now if the new image is ready, else returns status
     __CL.arm(0, 'name.png')  then left_click any neutral spot: the trusted click fires the download
*/
(function () {
  if (window.__CL && window.__CL.v === 4) return 'already installed';
  var IMG_EXT = /\.(png|jpe?g|webp|gif|heic)$/i;                                 /* old UI: uploads keep their file name as alt */
  var UPLOAD_ALT = /^User attachment/i;                                          /* new UI: uploads */
  var GEN_ALT = /^Generated image/i;                                             /* new UI: generated images (blob: src) */
  var OLD_SRC = /\/backend-api\/(estuary\/content|files)|oaiusercontent\.com/;   /* old UI: generated images */
  var URLISH = /\b(?:https?|blob|data):[^\s'"]+/gi;
  var q = function (s, r) { return (r || document).querySelector(s); };
  var qa = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var hash = function (s) { var h = 5381; for (var i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0; return (h >>> 0).toString(36); };
  /* a short, unsigned id per image: the ?id= param for old URLs (their pathname is identical for every
     generated image), the object-URL uuid for blob: URLs, a hash for anything else */
  var idOf = function (src) {
    if (/^blob:/i.test(src)) return 'blob:' + src.split('/').pop();
    try { var u = new URL(src, location.href); var id = u.searchParams.get('id'); if (id) return id; } catch (e) { /* fall through */ }
    return 'h' + hash(src);
  };
  var clean = function (e) { return String((e && e.message) || e).replace(URLISH, '[url]').slice(0, 120); };
  /* bytes of one image; if an object URL was already revoked, re-encode the decoded <img> as PNG */
  var blobOf = function (src) {
    var opts = /^https?:/i.test(src) ? { credentials: 'include' } : {};
    return fetch(src, opts).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.blob(); })
      .catch(function () {
        return new Promise(function (resolve, reject) {
          var img = qa('img', q('main') || document).filter(function (i) { return (i.currentSrc || i.src) === src; })[0];
          if (!img || !img.naturalWidth) { reject(new Error('image not loaded')); return; }
          var c = document.createElement('canvas'); c.width = img.naturalWidth; c.height = img.naturalHeight;
          c.getContext('2d').drawImage(img, 0, 0);
          c.toBlob(function (b) { if (b) resolve(b); else reject(new Error('canvas export failed')); }, 'image/png');
        });
      });
  };

  var CL = {
    v: 4,
    /* generated images in the conversation - not sidebar icons, not the user's own uploads */
    genImgs: function () {
      var main = q('main') || document, out = [];
      qa('img', main).forEach(function (img) {
        var s = img.currentSrc || img.src || '', alt = (img.alt || '').trim();
        if (!s || UPLOAD_ALT.test(alt) || IMG_EXT.test(alt)) return;
        if (GEN_ALT.test(alt) || OLD_SRC.test(s)) out.push({ id: idOf(s), src: s });
      });
      return out;
    },
    /* deduped ids in page order (newest last) */
    ids: function () {
      var seen = {}, out = [];
      this.genImgs().forEach(function (x) { if (!seen[x.id]) { seen[x.id] = 1; out.push(x.id); } });
      return out;
    },
    busy: function () {
      if (q('button[data-testid="stop-button"]') || q('button[aria-label*="Stop" i]')) return true;
      var txt = (q('main') || document.body).innerText || '';
      return /Creating image|Generating image|Image generation in progress/i.test(txt.slice(-4000));
    },
    mark: function () { window.__CL_BEFORE = this.ids(); window.__GRAB = null; return window.__CL_BEFORE.length; },
    fresh: function () {
      var before = {}; (window.__CL_BEFORE || []).forEach(function (id) { before[id] = 1; });
      return this.ids().filter(function (id) { return !before[id]; });
    },
    /* n fresh images, the newest image on the page is one of them, and the composer is idle. ChatGPT
       unmounts and re-mounts old turns, so an old image can come back under a new object URL - but it sits
       above the new reply, so only the newest images count. */
    ready: function (n) {
      var ids = this.ids(), f = this.fresh();
      return f.length >= n && ids[ids.length - 1] === f[f.length - 1] && !this.busy();
    },
    _fetch: function (want, extra) {
      var map = {}; this.genImgs().forEach(function (x) { map[x.id] = x.src; });
      var blobs = [];
      return want.reduce(function (p, id) {
        return p.then(function () { return blobOf(map[id] || '').then(function (b) { blobs.push(b); }); });
      }, Promise.resolve()).then(function () {
        return Promise.all(blobs.map(function (b) {
          return createImageBitmap(b).then(function (bm) { return bm.width + 'x' + bm.height; }).catch(function () { return '?'; });
        }));
      }).then(function (dims) {
        window.__GRAB = { status: 'done', got: blobs.length, blobs: blobs, sizes: blobs.map(function (b) { return b.size; }), dims: dims, extra: extra };
      }).catch(function (e) {
        window.__GRAB = { status: 'error', got: 0, blobs: [], error: clean(e) };
      });
    },
    _tick: function () {
      var g = window.__GRAB;
      if (!g || g.status !== 'waiting') return;
      var now = Date.now();
      if (now - g.t0 > g.timeoutMs) { window.__GRAB = { status: 'timeout', got: this.fresh().length, blobs: [] }; return; }
      if (!this.ready(g.n)) { g.readySince = 0; return; }
      if (!g.readySince) { g.readySince = now; return; }
      if (now - g.readySince < 2500) return;                                     /* let the final render settle */
      var f = this.fresh();
      g.status = 'fetching';
      this._fetch(f.slice(-g.n), f.length - g.n);
    },
    /* wait in-page for n new images with the composer idle, then fetch their bytes.
       Don't gate on naturalWidth: lazy images report 0 while fetch(src) still returns full bytes. */
    grab: function (n, timeoutMs) {
      var self = this; n = n || 1; timeoutMs = timeoutMs || 420000;
      window.__GRAB = { status: 'waiting', got: 0, blobs: [], n: n, t0: Date.now(), timeoutMs: timeoutMs, readySince: 0 };
      (function loop() {
        self._tick();
        var g = window.__GRAB;
        if (g && g.status === 'waiting') setTimeout(loop, 3000);
      })();
      return 'grab started (waiting for ' + n + ')';
    },
    /* one-shot for top-level await: fetch now if ready, otherwise just return the status */
    grabNow: function (n) {
      var self = this; n = n || 1;
      if (!this.ready(n)) return Promise.resolve(this.status());
      var f = this.fresh();
      window.__GRAB = { status: 'fetching', got: 0, blobs: [] };
      return this._fetch(f.slice(-n), f.length - n).then(function () { return self.status(); });
    },
    /* Chrome lets a script download once, then silently blocks repeats. A download started inside
       a trusted extension click is always allowed - so arm here, then left_click a neutral spot. */
    arm: function (index, filename) {
      var blob = ((window.__GRAB || {}).blobs || [])[index || 0];
      if (!blob) return 'no blob at index ' + (index || 0);
      document.addEventListener('pointerdown', function () {
        var a = document.createElement('a');
        a.href = URL.createObjectURL(blob); a.download = filename;
        document.body.appendChild(a); a.click();
        setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 5000);
      }, { once: true, capture: true });
      return 'armed ' + filename + ' - now left_click a neutral spot';
    },
    status: function () {
      this._tick();
      var g = window.__GRAB || {};
      var s = { busy: this.busy(), freshImages: this.fresh().length, grab: g.status || 'none', got: g.got || 0,
                dims: g.dims || [], bytes: g.sizes || [], extraNewImages: g.extra || 0 };
      if (g.error) s.error = g.error;
      return s;
    }
  };
  window.__CL = CL;
  return 'installed v4';
})();
