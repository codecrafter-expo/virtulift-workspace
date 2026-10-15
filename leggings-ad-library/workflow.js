/* Higgsfield Workflow — every final render for the UltraSculpt legging, with the
   exact prompt it was generated from and the reference assets it used.

   Laid out the way the source article lays out its formats: heading, format
   label, the asset itself, then the prompt in a copyable block, then the short
   explanation of what the format is doing.

   Data: data/workflow.json   Media: workflow/video/*.mp4, workflow/img/*.jpg   */
(() => {
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"]/g, m =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]));

let DATA = null, COPY = null, loading = false, failed = false;

function ensure(cb) {
  if (DATA || loading) { if (DATA) cb(false); return; }
  loading = true;
  const json = url => fetch(url, { cache: 'no-store' }).then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
  Promise.all([json('data/workflow.json'), json('data/workflow-copy-variations.json').catch(() => null)])
    .then(([j, copies]) => { DATA = j; COPY = copies; loading = false; cb(true); })
    .catch(e => { failed = e.message || 'load failed'; loading = false; cb(true); });
}

/* ---------- pieces ---------- */

function assetBlock(it) {
  if (it.kind === 'video') {
    return `<div class="wf-asset wf-video">
      <video src="${esc(it.asset)}" poster="${esc(it.poster || '')}"
             controls preload="none" playsinline loop></video>
    </div>`;
  }
  return `<div class="wf-asset wf-image">
    <a href="${esc(it.asset)}" target="_blank" rel="noopener">
      <img src="${esc(it.asset)}" alt="${esc(it.title)}" loading="lazy">
    </a>
  </div>`;
}

function promptBlock(it, i) {
  if (!it.prompt) return '';
  const chars = it.prompt.length.toLocaleString('en-US');
  return `<div class="wf-prompt">
    <div class="wf-prompt-head">
      <span class="wf-label">Prompt</span>
      <span class="wf-chars">${chars} characters</span>
      <button class="wf-copy" data-copy="${i}">Copy</button>
    </div>
    <pre id="wfp-${i}">${esc(it.prompt)}</pre>
  </div>`;
}

function refBlock(it) {
  if (!it.refs || !it.refs.length) return '';
  return `<div class="wf-refs">
    <div class="wf-label">Reference assets used</div>
    <div class="wf-ref-row">
      ${it.refs.map(r => `
        <figure class="wf-ref">
          <a href="${esc(r.img)}" target="_blank" rel="noopener">
            <img src="${esc(r.img)}" alt="${esc(r.name)}" loading="lazy">
          </a>
          <figcaption><b>${esc(r.name)}</b><span>${esc(r.role)}</span></figcaption>
        </figure>`).join('')}
    </div>
  </div>`;
}

function itemBlock(it, i) {
  return `<article class="wf-item" id="wf-${esc(it.id)}">
    <header class="wf-item-head">
      <span class="wf-n">${it.n}</span>
      <h3>${esc(it.title)}</h3>
      <div class="wf-meta">${esc(it.meta)}</div>
    </header>
    ${assetBlock(it)}
    ${promptBlock(it, i)}
    ${it.note ? `<p class="wf-note">${esc(it.note)}</p>` : ''}
    ${refBlock(it)}
    ${variationBlock(it, i)}
  </article>`;
}

function variationBlock(it, i) {
  const entry = COPY?.items?.[it.id];
  if (!entry || entry.asset !== it.asset || entry.variations.length !== 5) return `<details class="wf-variations"><summary>Ad Copy Variation</summary><p>Copy options could not be loaded for this render. Reload the page to retry.</p></details>`;
  const labels = { primary: 'Primary text', headline: 'Headline', description: 'Description / credibility & social proof' };
  return `<details class="wf-variations"><summary>Ad Copy Variation <span>5 options</span></summary>
    <p>Five options matched to this render, using copy from Foreplay Static Winners.</p>
    <p class="wf-variation-focus">Matched to: ${esc(entry.creativeFocus)}.</p>
    ${entry.variations.map((v, n) => `<section class="wf-copy-option">
      <h4>Variation ${n + 1}</h4>
      <p class="wf-copy-source">Copy from <a href="foreplay/#${encodeURIComponent(v.sourceAdId)}" target="_blank" rel="noopener">${esc(v.sourceBrand)} · ${esc(v.sourceAdId)}</a></p>
      ${Object.entries(labels).map(([field, label]) => `<div class="wf-copy-field">
        <div class="wf-copy-field-head"><b>${label}</b><button class="wf-variation-copy" data-copy-field="wfvc-${i}-${n}-${field}">Copy ${field === 'primary' ? 'primary text' : field}</button><span role="status"></span></div>
        <pre id="wfvc-${i}-${n}-${field}">${esc(v.copy[field])}</pre>
      </div>`).join('')}
    </section>`).join('')}
  </details>`;
}

/* ---------- gallery ----------
   A horizontal strip of every item. Videos autoplay MUTED, because no browser
   will autoplay with sound; each tile carries its own speaker button so sound
   is always a deliberate click. Only tiles actually on screen play — an
   IntersectionObserver starts and stops them — so eight videos never decode at
   once just because they exist in the DOM. */

function tile(it, i) {
  const media = it.kind === 'video'
    ? `<video src="${esc(it.asset)}" poster="${esc(it.poster || '')}"
              autoplay muted loop playsinline preload="metadata" data-gi="${i}"></video>
       <button class="wf-gal-sound" data-sound="${i}" aria-label="Unmute" title="Unmute">
         <span class="off">🔇</span><span class="on">🔊</span>
       </button>`
    : `<img src="${esc(it.asset)}" alt="${esc(it.title)}" loading="lazy">`;
  return `<figure class="wf-gal-tile${it.kind === 'video' ? ' is-video' : ''}"
            data-jump="wf-${esc(it.id)}">
    <div class="wf-gal-media">${media}</div>
    <figcaption><b>${it.n}. ${esc(it.title)}</b></figcaption>
  </figure>`;
}

function galleryBlock(items) {
  return `<section class="wf-gal">
    <div class="wf-gal-head">
      <span class="wf-label">All ${items.length} renders</span>
      <span class="wf-gal-hint">Tap a tile to jump to it · 🔇 to turn sound on</span>
      <div class="wf-gal-nav">
        <button class="wf-gal-btn" data-dir="-1" aria-label="Scroll left">‹</button>
        <button class="wf-gal-btn" data-dir="1" aria-label="Scroll right">›</button>
      </div>
    </div>
    <div class="wf-gal-strip" id="wfGal">${items.map(tile).join('')}</div>
  </section>`;
}

function wireGallery() {
  const strip = $('#wfGal');
  if (!strip) return;
  const vids = $$('video[data-gi]', strip);

  // The `autoplay` attribute is what actually starts them — it survives layout
  // timing, which a bare IntersectionObserver does not: observed before the
  // strip has laid out, every tile reports not-intersecting once and, since
  // nobody scrolls a strip they can already see, the callback never runs again.
  // The observer is an optimisation on top, pausing tiles scrolled out of view.
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        const v = e.target;
        if (e.isIntersecting) { const p = v.play(); if (p) p.catch(() => {}); }
        else { v.pause(); if (!v.muted) { v.muted = true; syncSound(); } }
      });
    }, { root: strip, threshold: 0.3 });
    // observe after layout, so the first evaluation sees real boxes
    requestAnimationFrame(() => requestAnimationFrame(() => vids.forEach(v => io.observe(v))));
  }
  vids.forEach(v => { const p = v.play(); if (p) p.catch(() => {}); });

  function syncSound() {
    $$('.wf-gal-sound', strip).forEach(b => {
      const v = vids.find(x => x.dataset.gi === b.dataset.sound);
      b.classList.toggle('live', v && !v.muted);
    });
  }

  // one tile with sound at a time
  $$('.wf-gal-sound', strip).forEach(btn => {
    btn.onclick = ev => {
      ev.stopPropagation();
      const v = vids.find(x => x.dataset.gi === btn.dataset.sound);
      if (!v) return;
      const turningOn = v.muted;
      vids.forEach(x => { x.muted = true; });
      if (turningOn) { v.muted = false; const p = v.play(); if (p) p.catch(() => {}); }
      syncSound();
    };
  });

  $$('.wf-gal-tile', strip).forEach(t => {
    t.onclick = () => {
      const el = document.getElementById(t.dataset.jump);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    };
  });

  $$('.wf-gal-btn').forEach(b => {
    b.onclick = () => strip.scrollBy({ left: b.dataset.dir * strip.clientWidth * 0.8, behavior: 'smooth' });
  });
}

/* ---------- paint ---------- */

function paint() {
  const app = $('#app');
  if (failed) {
    app.innerHTML = `<div class="empty"><h3>Could not load the workflow</h3>
      <p>${esc(failed)}</p></div>`;
    return;
  }
  if (!DATA) { app.innerHTML = `<div class="empty"><h3>Loading…</h3></div>`; return; }

  const m = DATA.meta, items = DATA.items;
  const groups = [];
  items.forEach(it => {
    let g = groups.find(x => x.name === it.group);
    if (!g) groups.push(g = { name: it.group, items: [] });
    g.items.push(it);
  });

  app.innerHTML = `
  <section class="wf-hero">
    <h1>${esc(m.title)}</h1>
    <p class="wf-sub">${esc(m.subtitle)}</p>
    <p class="wf-product">${esc(m.product)}</p>
    <div class="wf-counts">
      <span><b>${m.counts.video}</b> videos</span>
      <span><b>${m.counts.image}</b> statics</span>
      <span><b>${items.filter(i => i.prompt).length}</b> prompts</span>
    </div>
    <p class="wf-source">${esc(m.source)}</p>
  </section>

  ${galleryBlock(items)}

  <nav class="wf-jump">
    ${groups.map(g => `<a href="#wf-${esc(g.items[0].id)}">${esc(g.name)}</a>`).join('')}
  </nav>

  ${groups.map(g => `
    <section class="wf-group">
      <h2>${esc(g.name)}</h2>
      ${g.items.map(it => itemBlock(it, items.indexOf(it))).join('')}
    </section>`).join('')}

  <footer class="wf-foot">
    <p>Each prompt above is the text actually sent to the model, extracted from the
    script that generated that render — not a retyped copy.</p>
  </footer>`;

  $$('.wf-copy').forEach(btn => {
    btn.onclick = () => {
      const pre = $('#wfp-' + btn.dataset.copy);
      navigator.clipboard.writeText(pre.textContent).then(() => {
        const was = btn.textContent;
        btn.textContent = 'Copied';
        btn.classList.add('ok');
        setTimeout(() => { btn.textContent = was; btn.classList.remove('ok'); }, 1400);
      });
    };
  });

  wireGallery();

  $$('.wf-variation-copy').forEach(btn => {
    btn.onclick = async () => {
      const status = btn.nextElementSibling;
      try {
        await navigator.clipboard.writeText(document.getElementById(btn.dataset.copyField).textContent);
        status.textContent = 'Copied';
      } catch { status.textContent = 'Select the text below to copy'; }
      setTimeout(() => { status.textContent = ''; }, 2500);
    };
  });

  // one video at a time in the body, and starting one silences the gallery
  $$('.wf-video video').forEach(v => {
    v.addEventListener('play', () => {
      $$('.wf-video video').forEach(o => { if (o !== v) o.pause(); });
      $$('#wfGal video').forEach(g => { g.muted = true; });
      $$('.wf-gal-sound').forEach(b => b.classList.remove('live'));
    });
  });
}

window.Workflow = { ensure, paint };
})();
