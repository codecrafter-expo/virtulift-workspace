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

let DATA = null, loading = false, failed = false;

function ensure(cb) {
  if (DATA || loading) { if (DATA) cb(false); return; }
  loading = true;
  fetch('data/workflow.json')
    .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(j => { DATA = j; loading = false; cb(true); })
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
  </article>`;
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

  // one video at a time
  $$('.wf-video video').forEach(v => {
    v.addEventListener('play', () => {
      $$('.wf-video video').forEach(o => { if (o !== v) o.pause(); });
    });
  });
}

window.Workflow = { ensure, paint };
})();
