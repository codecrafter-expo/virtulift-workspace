/* Leggings Ad Library - static SPA.
   Data: data/ads.json, data/top10.json, data/meta.json
   Favorites persist in localStorage and can be exported/imported as JSON,
   because browser storage is per-device and can be cleared. */
(() => {
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const IMG = (k) => `img/thumb/${k}.webp`;
const FULL = (k) => `img/full/${k}.webp`;
const BEST = (a) => a.full ? FULL(a.img) : (a.src || IMG(a.img));
const FAV_KEY = 'legads.favorites.v1';

let ADS = {}, TOP = {}, META = {};
let favorites = [];
let state = { view: 'dashboard', fmt: 'all', sort: 'days', q: '', brand: 'all' };

/* ---------- storage ---------- */
function loadFavs() {
  try { favorites = JSON.parse(localStorage.getItem(FAV_KEY) || '[]'); }
  catch { favorites = []; }
  if (!Array.isArray(favorites)) favorites = [];
}
function saveFavs() {
  try { localStorage.setItem(FAV_KEY, JSON.stringify(favorites)); }
  catch { toast('Could not save - browser storage is full or blocked'); }
  $('#favCount').textContent = favorites.length;
}
const isFav = (c) => favorites.includes(c);
function toggleFav(c) {
  const i = favorites.indexOf(c);
  if (i >= 0) favorites.splice(i, 1); else favorites.unshift(c);
  saveFavs();
}

/* ---------- utils ---------- */
function toast(msg) {
  const t = $('#toast'); t.textContent = msg; t.hidden = false;
  clearTimeout(t._t); t._t = setTimeout(() => t.hidden = true, 2200);
}
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]));
const dur = (a) => a.days == null ? 'no duration recorded' : `${a.days}d`;
function copy(text, what) {
  navigator.clipboard.writeText(text).then(() => toast(`${what} copied`),
    () => toast('Copy blocked by the browser'));
}

/* ---------- ChatGPT export ---------- */
function promptBlock(a, origin) {
  const base = origin || location.origin + location.pathname.replace(/[^/]*$/, '');
  const img = a.full ? `${base}${FULL(a.img)}`.replace(/([^:]\/)\/+/g, '$1') : (a.src || `${base}${IMG(a.img)}`.replace(/([^:]\/)\/+/g, '$1'));
  const thumb = `${base}${IMG(a.img)}`.replace(/([^:]\/)\/+/g, '$1');
  const L = [];
  L.push(`REFERENCE AD - ${a.brand} - format ${a.fmt} ${a.fmt_name}`);
  L.push(`Image: ${img}`);
  L.push(`(fallback) ${thumb}`);
  L.push(`Source: ${a.foreplay || 'n/a'}`);
  L.push(`Recorded run duration: ${dur(a)}${a.live ? ' (live at snapshot)' : ''}`);
  L.push('');
  L.push('--- ORIGINAL AD COPY (verbatim, do not reuse as my claims) ---');
  L.push(`PRIMARY TEXT: ${a.primary_text ?? '[none in source]'}`);
  L.push(`HEADLINE: ${a.headline ?? '[none in source]'}`);
  L.push(`LINK DESCRIPTION: ${a.cards && a.cards.length ? '[per card, see below]' : '[not present in the source schema for single-image ads]'}`);
  L.push(`CTA: ${a.cta ?? '[none]'}`);
  if (a.cards && a.cards.length) {
    L.push('');
    L.push(`--- CAROUSEL: ${a.cards.length} CARDS IN ORDER ---`);
    a.cards.forEach((c, i) => {
      L.push(`Card ${i + 1}: ${c.src || (base + IMG(c.thumb)).replace(/([^:]\/)\/+/g, '$1')}`);
      if (c.headline) L.push(`  headline: ${c.headline}`);
      if (c.description) L.push(`  description: ${c.description}`);
      if (c.link_description) L.push(`  link description: ${c.link_description}`);
      if (c.cta) L.push(`  cta: ${c.cta}`);
    });
  }
  L.push('');
  L.push('--- WHAT MAKES THIS FORMAT WORK ---');
  L.push(a.why || '');
  if (a._pick) {
    if (a._pick.structure) L.push(`STRUCTURE: ${a._pick.structure}`);
    if (a._pick.distinct_approach) L.push(`DISTINCT APPROACH: ${a._pick.distinct_approach}`);
    if (a._pick.celeste_adaptation) L.push(`ADAPTATION: ${a._pick.celeste_adaptation}`);
  }
  L.push('');
  L.push('--- TASK ---');
  L.push('Recreate this layout for MY product using MY photography, MY offer and MY landing page.');
  L.push('Keep the composition and the persuasive device. Swap in my product, branding and copy.');
  return L.join('\n');
}

/* ---------- cards ---------- */
function cardHTML(a, opts = {}) {
  const wide = a.n_cards > 0;
  const rank = opts.rank ? `<span class="badge rank">#${opts.rank}</span>` : '';
  const cards = a.n_cards ? `<span class="badge">${a.n_cards} cards</span>` : '';
  const live = a.live ? '<span class="badge live">LIVE</span>' : '';
  return `<article class="card${wide ? ' wide' : ''}" data-code="${a.code}" ${opts.draggable ? 'draggable="true"' : ''}>
    <div class="shot">
      <img loading="lazy" src="${IMG(a.img)}" alt="${esc(a.brand)} ${esc(a.fmt_name)} ad">
      <div class="badges">${rank}${live}${cards}</div>
      <button class="fav${isFav(a.code) ? ' on' : ''}" data-fav="${a.code}" title="Save to favorites" aria-label="Save to favorites">${isFav(a.code) ? '★' : '☆'}</button>
    </div>
    <div class="meta">
      <span class="fmt">${a.fmt} · ${esc(a.fmt_name)}</span>
      <span class="brand">${esc(a.brand)}</span>
      <span class="sub">${dur(a)}${a.started ? ' · from ' + a.started : ''}</span>
      ${a.primary_text ? `<span class="snip">${esc(a.primary_text)}</span>` : ''}
    </div>
  </article>`;
}

/* ---------- views ---------- */
function viewDashboard() {
  const order = Object.keys(TOP).sort((x, y) => (TOP[y].picks.length - TOP[x].picks.length) || x.localeCompare(y));
  const blocks = order.map(f => {
    const t = TOP[f];
    const meta = META.formats.find(m => m.id === f) || {};
    return `<section class="fmt-block">
      <div class="fmt-head">
        <h2>${f} · ${esc(t.format_name)}</h2>
        <span class="k">${t.picks.length} recommended · ${meta.count || 0} in library · ${meta.brands || 0} brands</span>
        <span class="spacer"></span>
        <button class="btn" data-copyfmt="${f}">Copy all ${t.picks.length} for ChatGPT</button>
      </div>
      ${t.diversity_note ? `<details class="notes"><summary>How these ten differ</summary><p>${esc(t.diversity_note)}</p>${t.shortfall_note ? `<p class="also"><strong>Also considered and why they were dropped:</strong> ${esc(t.shortfall_note)}</p>` : ''}</details>` : ''}
      <div class="rail">${t.picks.map((p, i) => {
        const a = ADS[p.code]; if (!a) return '';
        return cardHTML(a, { rank: i + 1 });
      }).join('')}</div>
    </section>`;
  }).join('');
  return `<div class="page-head">
      <h1>Recommended to recreate</h1>
      <p>The strongest and most <strong>visually distinct</strong> ads in each creative format, chosen for
      recreatability. One ad per brand. Open any card for the full source copy and a ready-made ChatGPT brief.</p>
      <div class="note"><strong>Duration</strong> is the ad library's recorded run time &mdash; a longevity signal, not spend or ROAS.</div>
    </div>${blocks}`;
}

function filtered() {
  let rows = Object.values(ADS);
  if (state.fmt !== 'all') rows = rows.filter(a => a.fmt === state.fmt);
  if (state.brand !== 'all') rows = rows.filter(a => a.brand === state.brand);
  if (state.q) {
    const q = state.q.toLowerCase();
    rows = rows.filter(a => (a.brand + ' ' + a.fmt_name + ' ' + (a.primary_text || '') + ' ' +
      (a.headline || '') + ' ' + (a.tags || []).join(' ')).toLowerCase().includes(q));
  }
  const by = {
    days: (x, y) => (y.days ?? -1) - (x.days ?? -1),
    daysAsc: (x, y) => (x.days ?? 1e9) - (y.days ?? 1e9),
    brand: (x, y) => x.brand.localeCompare(y.brand),
    recent: (x, y) => String(y.started || '').localeCompare(String(x.started || '')),
  }[state.sort];
  return rows.sort(by);
}

function viewLibrary() {
  const rows = filtered();
  const chips = [`<button class="chip${state.fmt === 'all' ? ' on' : ''}" data-fmt="all">All <span class="n">${META.total_ads}</span></button>`]
    .concat(META.formats.map(f => `<button class="chip${state.fmt === f.id ? ' on' : ''}" data-fmt="${f.id}">${f.id} ${esc(f.name)} <span class="n">${f.count}</span></button>`)).join('');
  return `<div class="page-head">
      <h1>Library</h1>
      <p>Every verified leggings creative — ${META.total_ads} ads across ${META.total_brands} brands.
      Filter by format, sort by longest running.</p>
    </div>
    <div class="controls">
      <select id="sort">
        <option value="days">Longest running first</option>
        <option value="daysAsc">Shortest running first</option>
        <option value="recent">Most recently started</option>
        <option value="brand">Brand A–Z</option>
      </select>
      <select id="brand"><option value="all">All brands (${META.total_brands})</option>
        ${META.brands.map(b => `<option value="${esc(b)}">${esc(b)}</option>`).join('')}</select>
      <span class="count">${rows.length} shown</span>
      <span class="grow"></span>
      <button class="btn" data-copylist>Copy these ${Math.min(rows.length, 50)} for ChatGPT</button>
    </div>
    <div class="chips">${chips}</div>
    <div class="grid">${rows.slice(0, 600).map(a => cardHTML(a)).join('')}</div>
    ${rows.length > 600 ? `<p class="muted" style="padding:0 0 50px">Showing the first 600 of ${rows.length}. Narrow with a filter or search.</p>` : ''}`;
}

function viewFavorites() {
  const rows = favorites.map(c => ADS[c]).filter(Boolean);
  if (!rows.length) {
    return `<div class="page-head"><h1>Favorites</h1></div>
      <div class="dropzone" id="dz">Drag any ad here, or tap ☆ on a card, to save it for later.</div>
      <div class="empty"><h3>Nothing saved yet</h3>
      <p>Favorites live in this browser. Use Export to keep a copy you can restore anywhere.</p></div>`;
  }
  return `<div class="page-head">
      <h1>Favorites</h1>
      <p>${rows.length} saved. Drag the cards to reorder — the order is kept.</p>
    </div>
    <div class="controls">
      <button class="btn" data-copyfavs>Copy all for ChatGPT</button>
      <button class="btn" id="exportFav">Export JSON</button>
      <button class="btn" id="importFav">Import JSON</button>
      <input type="file" id="importFile" accept="application/json" hidden>
      <span class="grow"></span>
      <button class="btn" id="clearFav">Clear all</button>
    </div>
    <div class="dropzone" id="dz">Drop an ad here to add it</div>
    <div class="grid fav-grid">${rows.map(a => cardHTML(a, { draggable: true })).join('')}</div>`;
}

/* ---------- drawer ---------- */
function openDrawer(code) {
  const a = ADS[code]; if (!a) return;
  for (const f of Object.keys(TOP)) {
    const p = (TOP[f].picks || []).find(p => p.code === code);
    if (p) { a._pick = p; break; }
  }
  const cards = a.cards && a.cards.length ? `
    <h3 class="sec">Carousel — ${a.cards.length} cards in order</h3>
    <div class="cards-strip">${a.cards.map((c, i) => `<figure>
      <a href="${c.src || IMG(c.thumb)}" target="_blank" rel="noopener"><img loading="lazy" src="${IMG(c.thumb)}" alt="card ${i + 1}"></a>
      <figcaption><strong>Card ${i + 1}</strong>${c.headline ? '<br>' + esc(c.headline) : ''}${c.link_description ? '<br><em>link: ' + esc(c.link_description) + '</em>' : ''}</figcaption>
    </figure>`).join('')}</div>` : '';
  const pick = a._pick ? `
    <h3 class="sec">Why this one</h3>
    <dl class="kv">
      ${a._pick.distinct_approach ? `<dt>Distinct approach</dt><dd>${esc(a._pick.distinct_approach)}</dd>` : ''}
      ${a._pick.structure ? `<dt>Structure</dt><dd>${esc(a._pick.structure)}</dd>` : ''}
      ${a._pick.why_recreate ? `<dt>Why recreate</dt><dd>${esc(a._pick.why_recreate)}</dd>` : ''}
      ${a._pick.celeste_adaptation ? `<dt>How to adapt</dt><dd>${esc(a._pick.celeste_adaptation)}</dd>` : ''}
    </dl>` : '';
  $('#drawerBody').innerHTML = `
    <div class="d-head">
      <div>
        <h2>${esc(a.brand)}</h2>
        <div class="muted">${a.fmt} · ${esc(a.fmt_name)} — ${dur(a)}${a.live ? ' · live at snapshot' : ''}${a.started ? ' · from ' + a.started : ''}</div>
      </div>
    </div>
    <div class="row">
      <button class="btn primary" data-copyone="${a.code}">Copy ChatGPT brief</button>
      <button class="btn" data-fav="${a.code}">${isFav(a.code) ? '★ Saved' : '☆ Save'}</button>
      ${a.foreplay ? `<a class="btn" href="${esc(a.foreplay)}" target="_blank" rel="noopener">Open in Foreplay</a>` : ''}
      <a class="btn" href="${BEST(a)}" target="_blank" rel="noopener">Full-size image</a>
    </div>
    <div class="d-shot"><img src="${BEST(a)}" onerror="this.onerror=null;this.src='${IMG(a.img)}'" alt=""></div>
    ${cards}
    <h3 class="sec">Primary text <span class="muted" style="text-transform:none;letter-spacing:0">(source field <code>description</code>)</span></h3>
    <pre class="copy">${esc(a.primary_text ?? '[none in source]')}</pre>
    <h3 class="sec">Headline</h3>
    <pre class="copy">${esc(a.headline ?? '[none in source]')}</pre>
    <h3 class="sec">Link description</h3>
    <pre class="copy">${a.cards && a.cards.length ? 'Present per card — see the carousel above.' : 'Not present in the source schema for single-image ads.'}</pre>
    ${pick}
    <h3 class="sec">Provenance</h3>
    <dl class="kv">
      <dt>CTA</dt><dd>${esc(a.cta ?? '—')}</dd>
      <dt>Destination</dt><dd>${a.dest ? `<a href="${esc(a.dest)}" target="_blank" rel="noopener">${esc(a.dest)}</a>` : '—'}</dd>
      <dt>Reviewed by</dt><dd>${esc(a.reviewer ?? '—')}</dd>
      <dt>Evidence</dt><dd>Recorded run duration and live flag only — not spend, ROAS or profit.</dd>
    </dl>`;
  $('#drawer').hidden = false;
  document.body.style.overflow = 'hidden';
}
function closeDrawer() { $('#drawer').hidden = true; document.body.style.overflow = ''; }

/* ---------- render ---------- */
function render() {
  $$('.tabs a').forEach(a => a.classList.toggle('active', a.dataset.view === state.view));
  const app = $('#app');
  window.__liveActive = state.view === 'livedata';
  if (state.view === 'kalorip') {
    $('#search').hidden = true;
    window.KaloRIP.paint();
    return;
  }
  $('#search').hidden = ['research', 'foreplay-static-winners', 'workflow'].includes(state.view);
  if (state.view === 'research') {
    window.ResearchWorkspace.paint();
    return;
  }
  const foreplay = state.view === 'foreplay-static-winners';
  $('#search').hidden = foreplay;
  if (foreplay) {
    window.ForeplayWinners.paint();
    return;
  }
  if (state.view === 'workflow') {
    // the workflow tab owns its own data file: fetch once, then paint
    window.Workflow.ensure(changed => { if (changed && state.view === 'workflow') window.Workflow.paint(); });
    window.Workflow.paint();
    window.scrollTo({ top: 0 });
    return;
  }
  if (state.view === 'livedata') {
    // the live tab owns its own data file: fetch once, then paint
    window.LiveData.ensure(changed => { if (changed && state.view === 'livedata') paintLive(); });
    paintLive();
    return;
  }
  app.innerHTML = state.view === 'library' ? viewLibrary()
    : state.view === 'favorites' ? viewFavorites() : viewDashboard();
  if (state.view === 'library') {
    $('#sort').value = state.sort;
    $('#brand').value = state.brand;
    $('#sort').onchange = e => { state.sort = e.target.value; render(); };
    $('#brand').onchange = e => { state.brand = e.target.value; render(); };
  }
  if (state.view === 'favorites') wireFavorites();
  window.scrollTo({ top: 0 });
}

/* repaint just the live tab, keeping scroll position and focus */
function paintLive() {
  const app = $('#app');
  const y = window.scrollY;
  const active = document.activeElement;
  const keep = active && active.id === 'lq' ? active.selectionStart : null;
  app.innerHTML = window.LiveData.html();
  window.LiveData.wire(paintLive);
  window.scrollTo({ top: y });
  if (keep != null) {
    const q = $('#lq');
    if (q) { q.focus(); try { q.setSelectionRange(keep, keep); } catch {} }
  }
}

/* ---------- favorites drag & drop ---------- */
function wireFavorites() {
  const dz = $('#dz');
  const grid = $('.fav-grid');
  let dragCode = null;

  document.addEventListener('dragstart', e => {
    const card = e.target.closest('.card'); if (!card) return;
    dragCode = card.dataset.code;
    e.dataTransfer.setData('text/plain', dragCode);
    e.dataTransfer.effectAllowed = 'move';
    card.classList.add('dragging');
  });
  document.addEventListener('dragend', e => {
    const card = e.target.closest('.card'); if (card) card.classList.remove('dragging');
    $$('.card.over').forEach(c => c.classList.remove('over'));
    dz && dz.classList.remove('hot');
  });
  if (dz) {
    dz.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('hot'); });
    dz.addEventListener('dragleave', () => dz.classList.remove('hot'));
    dz.addEventListener('drop', e => {
      e.preventDefault(); dz.classList.remove('hot');
      const code = e.dataTransfer.getData('text/plain');
      if (code && ADS[code] && !isFav(code)) { favorites.unshift(code); saveFavs(); render(); toast('Added to favorites'); }
    });
  }
  if (grid) {
    grid.addEventListener('dragover', e => {
      e.preventDefault();
      const over = e.target.closest('.card'); if (!over || over.dataset.code === dragCode) return;
      $$('.card.over', grid).forEach(c => c.classList.remove('over'));
      over.classList.add('over');
    });
    grid.addEventListener('drop', e => {
      e.preventDefault();
      const over = e.target.closest('.card'); if (!over) return;
      const from = favorites.indexOf(dragCode), to = favorites.indexOf(over.dataset.code);
      if (from < 0 || to < 0 || from === to) return;
      favorites.splice(to, 0, favorites.splice(from, 1)[0]);
      saveFavs(); render(); toast('Reordered');
    });
  }
  $('#clearFav') && ($('#clearFav').onclick = () => {
    if (confirm('Remove all favorites? Export first if you want to keep them.')) {
      favorites = []; saveFavs(); render();
    }
  });
  $('#exportFav') && ($('#exportFav').onclick = () => {
    const blob = new Blob([JSON.stringify({ saved: new Date().toISOString(), favorites }, null, 1)],
      { type: 'application/json' });
    const u = URL.createObjectURL(blob), a = document.createElement('a');
    a.href = u; a.download = 'leggings-favorites.json'; a.click(); URL.revokeObjectURL(u);
  });
  $('#importFav') && ($('#importFav').onclick = () => $('#importFile').click());
  $('#importFile') && ($('#importFile').onchange = e => {
    const f = e.target.files[0]; if (!f) return;
    f.text().then(t => {
      try {
        const d = JSON.parse(t);
        const list = Array.isArray(d) ? d : d.favorites;
        if (!Array.isArray(list)) throw new Error();
        const add = list.filter(c => ADS[c] && !favorites.includes(c));
        favorites = favorites.concat(add); saveFavs(); render();
        toast(`Imported ${add.length} favorites`);
      } catch { toast('That file is not a favorites export'); }
    });
  });
}

/* ---------- events ---------- */
document.addEventListener('click', e => {
  const fav = e.target.closest('[data-fav]');
  if (fav) {
    e.stopPropagation(); toggleFav(fav.dataset.fav);
    if (state.view === 'favorites') render();
    else {
      const on = isFav(fav.dataset.fav);
      if (fav.classList.contains('fav')) { fav.classList.toggle('on', on); fav.textContent = on ? '★' : '☆'; }
      else fav.textContent = on ? '★ Saved' : '☆ Save';
    }
    return;
  }
  if (e.target.closest('[data-close]')) return closeDrawer();
  const one = e.target.closest('[data-copyone]');
  if (one) return copy(promptBlock(ADS[one.dataset.copyone]), 'Brief');
  const cf = e.target.closest('[data-copyfmt]');
  if (cf) {
    const t = TOP[cf.dataset.copyfmt];
    const blocks = t.picks.map(p => { const a = ADS[p.code]; if (!a) return ''; a._pick = p; return promptBlock(a); });
    return copy(`# ${t.format} ${t.format_name} — ${t.picks.length} references\n\n` + blocks.join('\n\n' + '='.repeat(60) + '\n\n'), `${t.picks.length} briefs`);
  }
  if (e.target.closest('[data-copylist]')) {
    const rows = filtered().slice(0, 50);
    return copy(rows.map(a => promptBlock(a)).join('\n\n' + '='.repeat(60) + '\n\n'), `${rows.length} briefs`);
  }
  if (e.target.closest('[data-copyfavs]')) {
    const rows = favorites.map(c => ADS[c]).filter(Boolean);
    return copy(rows.map(a => promptBlock(a)).join('\n\n' + '='.repeat(60) + '\n\n'), `${rows.length} briefs`);
  }
  const chip = e.target.closest('[data-fmt]');
  if (chip) { state.fmt = chip.dataset.fmt; return render(); }
  const card = e.target.closest('.card');
  if (card) return openDrawer(card.dataset.code);
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeDrawer(); });
$('#search').addEventListener('input', e => {
  state.q = e.target.value.trim();
  if (state.view === 'research') return;
  if (state.view === 'kalorip') return;
  if (state.view === 'foreplay-static-winners') return;
  if (state.view === 'livedata') return;   // the live tab has its own search
  if (state.view === 'workflow') return;   // the workflow tab is a reference page, not searchable
  if (state.view !== 'library') { location.hash = '#/library'; return; }
  render();
});
window.addEventListener('hashchange', route);
function route() {
  const v = (location.hash.replace('#/', '') || 'dashboard').split('/')[0];
  state.view = ['kalorip', 'dashboard', 'library', 'favorites', 'workflow', 'livedata', 'foreplay-static-winners', 'research'].includes(v) ? v : 'dashboard';
  render();
}

/* ---------- boot ---------- */
Promise.all([
  fetch('data/ads.json').then(r => r.json()),
  fetch('data/top10.json').then(r => r.json()),
  fetch('data/meta.json').then(r => r.json()),
]).then(([ads, top, meta]) => {
  ADS = ads; TOP = top; META = meta;
  loadFavs(); saveFavs(); route();
}).catch(err => {
  $('#app').innerHTML = `<div class="empty"><h3>Could not load the library</h3><p>${esc(err.message)}</p></div>`;
});
})();
