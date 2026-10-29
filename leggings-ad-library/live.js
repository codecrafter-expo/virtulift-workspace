/* Live ad data — every ad the Celeste Meta account has ever run.
   Soft metrics (left pane) and hard metrics (right pane) scroll together so one
   row can be read on both sides at once. The creative cell plays a muted preview
   on hover. Column visibility is per-pane and persists in localStorage.

   Data: data/live-ads.json   Media: live/poster/*.webp, live/clip/*.mp4        */
(() => {
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const COLS_KEY = 'legads.livecols.v1';

let DATA = null, loading = false, failed = false;
let lstate = { sort: 'hard_score', dir: 'desc', q: '', kind: 'all', min: 'spend50', activeOnly: false };
let visible = null;
let audienceOpen = false;

function audiencePanel() {
  return `<details id="audience-plan" ${audienceOpen ? 'open' : ''} style="margin:0 0 24px;border:1px solid #cbd5cf;border-radius:12px;background:#fff;overflow:hidden">
    <summary style="padding:18px 20px;cursor:pointer;font-weight:700;color:#183e39">Audience testing plan — 30 ranked interest groups · 30 images · 23 videos</summary>
    <div style="padding:0 18px 18px">
      <p>Rankings, US audience estimates, exact interests, image and copy variations, video matches, original-file locations for Meta uploads, and review notes. Research snapshot: October 28, 2026; test priorities, not measured audience performance.</p>
      <p><a href="/audiences/" target="_blank" rel="noopener">Open full report ↗</a> · <a href="/audiences/ranked-audiences.csv" download>Download rankings</a> · <a href="/audiences/video-audience-mapping.csv" download>Download video mappings</a> · <a href="/audiences/original-video-sources.csv" download>Original video sources</a> · <a href="/audiences/META-UPLOAD-HANDOFF.md" download>Claude upload instructions</a></p>
      <iframe title="Ranked Meta audiences and complete creative mapping" ${audienceOpen ? 'src="/audiences/"' : ''} style="display:block;width:100%;height:80vh;min-height:480px;border:1px solid #ddd;border-radius:8px"></iframe>
    </div>
  </details>`;
}

function wireAudience() {
  const panel = document.getElementById('audience-plan');
  if (!panel) return;
  panel.addEventListener('toggle', () => {
    audienceOpen = panel.open;
    const frame = panel.querySelector('iframe');
    // Load on demand, and stop any video when the section closes.
    if (panel.open) {
      if (!frame.getAttribute('src')) frame.src = '/audiences/';
    } else frame.removeAttribute('src');
  });
}

/* ---------- formatters ---------- */
const nf = (n, d = 0) => n == null ? '—' : Number(n).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
const F = {
  usd0: v => v == null ? '—' : '$' + nf(v, 0),
  usd2: v => v == null ? '—' : '$' + nf(v, 2),
  usd3: v => v == null ? '—' : '$' + nf(v, 3),
  int: v => v == null ? '—' : nf(v, 0),
  num1: v => v == null ? '—' : nf(v, 1),
  num2: v => v == null ? '—' : nf(v, 2),
  pct: v => v == null ? '—' : nf(v, 1) + '%',
  pct2: v => v == null ? '—' : nf(v, 2) + '%',
  score: v => v == null ? '—' : nf(v, 0),
  rank: v => !v || v === 'UNKNOWN' ? '—' : ({
    ABOVE_AVERAGE: 'above avg', AVERAGE: 'average',
    BELOW_AVERAGE_35: 'bottom 35%', BELOW_AVERAGE_20: 'bottom 20%', BELOW_AVERAGE_10: 'bottom 10%',
  }[v] || String(v).toLowerCase().replace(/_/g, ' ')),
  date: v => v || '—',
};
const esc = s => String(s ?? '').replace(/[&<>"]/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]));

/* ---------- column model ---------- */
const SOFT = [
  { k: 'cost_score', t: 'Cost score', g: 'Score', f: 'score', good: 'high', def: 1, w: 80,
    help: 'Percentile blend of CPM, CPC, cost/LPV and cost/ATC. Higher means cheaper. This is the family that tracks revenue.' },
  { k: 'attn_score', t: 'Attention score', g: 'Score', f: 'score', good: 'high', def: 1, w: 104,
    help: 'Percentile blend of thumbstop, hold, thruplay and engagement rate. Does NOT predict revenue in this account.' },
  { k: 'soft_score', t: 'Soft score', g: 'Score', f: 'score', good: 'high', def: 1, w: 84,
    help: 'Cost and attention combined, weighted toward the cost family.' },

  { k: 'cpm', t: 'CPM', g: 'Cost efficiency', f: 'usd2', good: 'low', def: 1, w: 80 },
  { k: 'cpc', t: 'CPC', g: 'Cost efficiency', f: 'usd2', good: 'low', def: 1, w: 76, help: 'Spend per link click.' },
  { k: 'cplpv', t: 'Cost / LPV', g: 'Cost efficiency', f: 'usd2', good: 'low', def: 1, w: 92 },
  { k: 'cpatc', t: 'Cost / ATC', g: 'Cost efficiency', f: 'usd2', good: 'low', def: 1, w: 92,
    help: 'The strongest single predictor of ROAS in this account (Spearman -0.45).' },
  { k: 'cp3s', t: 'Cost / 3s view', g: 'Cost efficiency', f: 'usd3', good: 'low', def: 0, w: 104 },
  { k: 'cpc_all', t: 'CPC (all clicks)', g: 'Cost efficiency', f: 'usd2', good: 'low', def: 0, w: 110 },

  { k: 'ctr', t: 'CTR', g: 'Attention', f: 'pct', good: 'high', def: 1, w: 74 },
  { k: 'link_ctr', t: 'Link CTR', g: 'Attention', f: 'pct', good: 'high', def: 0, w: 88 },
  { k: 'hook', t: 'Thumbstop', g: 'Attention', f: 'pct', good: 'high', def: 1, w: 96,
    help: '3-second views over impressions. Not video_play_actions, which sits near 95% on every video because it counts autoplay starts.' },
  { k: 'hold', t: 'Hold %', g: 'Attention', f: 'pct', good: 'high', def: 1, w: 82,
    help: 'Completions over 3-second views.' },
  { k: 'thrur', t: 'ThruPlay %', g: 'Attention', f: 'pct', good: 'high', def: 1, w: 98 },
  { k: 'engr', t: 'Engagement %', g: 'Attention', f: 'pct2', good: 'high', def: 1, w: 110,
    help: 'Reactions, comments, saves and shares over impressions.' },
  { k: 'avgw', t: 'Avg watch (s)', g: 'Attention', f: 'num1', good: 'high', def: 0, w: 106 },
  { k: 'p50r', t: '50% of 3s views', g: 'Attention', f: 'pct', good: 'high', def: 0, w: 118 },

  { k: 'imp', t: 'Impressions', g: 'Volume', f: 'int', def: 1, w: 98 },
  { k: 'freq', t: 'Frequency', g: 'Volume', f: 'num2', def: 1, w: 90 },
  { k: 'reach', t: 'Reach', g: 'Volume', f: 'int', def: 0, w: 84 },
  { k: 'lc', t: 'Link clicks', g: 'Volume', f: 'int', def: 0, w: 94 },
  { k: 'clicks', t: 'All clicks', g: 'Volume', f: 'int', def: 0, w: 92 },
  { k: 'v3', t: '3s views', g: 'Volume', f: 'int', def: 0, w: 88 },
  { k: 'thru', t: 'ThruPlays', g: 'Volume', f: 'int', def: 0, w: 92 },
  { k: 'p25', t: '25% views', g: 'Volume', f: 'int', def: 0, w: 90 },
  { k: 'p50', t: '50% views', g: 'Volume', f: 'int', def: 0, w: 90 },
  { k: 'p75', t: '75% views', g: 'Volume', f: 'int', def: 0, w: 90 },
  { k: 'p100', t: '100% views', g: 'Volume', f: 'int', def: 0, w: 94 },

  { k: 'eng', t: 'Engagements', g: 'Social', f: 'int', def: 0, w: 102 },
  { k: 'react', t: 'Reactions', g: 'Social', f: 'int', def: 0, w: 90 },
  { k: 'com', t: 'Comments', g: 'Social', f: 'int', def: 0, w: 92 },
  { k: 'save', t: 'Saves', g: 'Social', f: 'int', def: 0, w: 78 },
  { k: 'share', t: 'Shares', g: 'Social', f: 'int', def: 0, w: 80 },

  { k: 'qual', t: 'Quality rank', g: 'Meta diagnostics', f: 'rank', def: 0, w: 110 },
  { k: 'engrank', t: 'Engagement rank', g: 'Meta diagnostics', f: 'rank', def: 0, w: 126 },
];

const HARD = [
  { k: 'hard_score', t: 'Hard score', g: 'Score', f: 'score', good: 'high', def: 1, w: 88,
    help: 'Percentile blend of ROAS, CPA, cost/ATC, purchases and LPV to buy.' },
  { k: 'roas', t: 'ROAS', g: 'Return', f: 'num2', good: 'high', def: 1, w: 74 },
  { k: 'pur', t: 'Purchases', g: 'Return', f: 'int', good: 'high', def: 1, w: 90 },
  { k: 'rev', t: 'Revenue', g: 'Return', f: 'usd0', good: 'high', def: 1, w: 88 },
  { k: 'cpa', t: 'CPA', g: 'Return', f: 'usd0', good: 'low', def: 1, w: 78 },
  { k: 'aov', t: 'AOV', g: 'Return', f: 'usd0', def: 1, w: 78 },

  { k: 'lpv', t: 'Landing views', g: 'Funnel', f: 'int', def: 1, w: 110 },
  { k: 'atc', t: 'Add to cart', g: 'Funnel', f: 'int', def: 1, w: 100,
    help: 'Inflated in this account by duplicate Meta senders and internal traffic. Compare ads against each other; do not read as an absolute count.' },
  { k: 'ic', t: 'Checkouts', g: 'Funnel', f: 'int', def: 1, w: 94 },
  { k: 'lpv_pur', t: 'LPV to buy %', g: 'Funnel', f: 'pct2', good: 'high', def: 1, w: 104 },
  { k: 'lpv_atc', t: 'LPV to ATC %', g: 'Funnel', f: 'pct', good: 'high', def: 0, w: 110 },
  { k: 'atc_ic', t: 'ATC to checkout %', g: 'Funnel', f: 'pct', good: 'high', def: 0, w: 132 },
  { k: 'ic_pur', t: 'Checkout to buy %', g: 'Funnel', f: 'pct', good: 'high', def: 0, w: 134 },
  { k: 'cpic', t: 'Cost / checkout', g: 'Funnel', f: 'usd2', good: 'low', def: 0, w: 118 },
  { k: 'lead', t: 'Leads', g: 'Funnel', f: 'int', def: 0, w: 76 },
  { k: 'convrank', t: 'Conversion rank', g: 'Meta diagnostics', f: 'rank', def: 1, w: 126 },
];

const ALL = { soft: SOFT, hard: HARD };
const defaults = () => ({ soft: SOFT.filter(c => c.def).map(c => c.k), hard: HARD.filter(c => c.def).map(c => c.k) });

function loadCols() {
  try {
    const v = JSON.parse(localStorage.getItem(COLS_KEY) || 'null');
    if (v && Array.isArray(v.soft) && Array.isArray(v.hard)) {
      const ok = (side, list) => list.filter(k => ALL[side].some(c => c.k === k));
      const s = { soft: ok('soft', v.soft), hard: ok('hard', v.hard) };
      if (s.soft.length && s.hard.length) return s;
    }
  } catch { /* unreadable storage falls through to defaults */ }
  return defaults();
}
function saveCols() {
  try { localStorage.setItem(COLS_KEY, JSON.stringify(visible)); } catch { /* storage blocked */ }
}
const shown = side => ALL[side].filter(c => visible[side].includes(c.k));

/* ---------- filter + sort ---------- */
const MINS = {
  spend50: { label: 'Spend ≥ $50', test: a => a.spend >= 50 },
  spend100: { label: 'Spend ≥ $100', test: a => a.spend >= 100 },
  imp800: { label: 'Impressions ≥ 800', test: a => a.imp >= 800 },
  sold: { label: 'Made at least one sale', test: a => a.pur > 0 },
  all: { label: 'Every ad', test: () => true },
};

function rowsNow() {
  let r = DATA.ads.filter(MINS[lstate.min].test);
  if (lstate.kind !== 'all') r = r.filter(a => a.kind === lstate.kind);
  if (lstate.activeOnly) r = r.filter(a => a.status === 'ACTIVE');
  if (lstate.q) {
    const q = lstate.q.toLowerCase();
    r = r.filter(a => `${a.name || ''} ${a.adset || ''} ${a.campaign || ''} ${a.body || ''}`.toLowerCase().includes(q));
  }
  const k = lstate.sort, dir = lstate.dir === 'asc' ? 1 : -1;
  return r.sort((x, y) => {
    const a = x[k], b = y[k];
    if (a == null && b == null) return 0;
    if (a == null) return 1;                       // blanks always sink
    if (b == null) return -1;
    if (typeof a === 'string' || typeof b === 'string') return dir * String(a).localeCompare(String(b));
    return dir * (a - b);
  });
}

/* colour bands from the account's own quartiles */
let BANDS = {};
function computeBands(pool) {
  BANDS = {};
  for (const c of [...SOFT, ...HARD]) {
    if (!c.good) continue;
    const vs = pool.map(a => a[c.k]).filter(v => v != null).sort((x, y) => x - y);
    if (vs.length < 8) continue;
    const q = p => vs[Math.floor(p * (vs.length - 1))];
    BANDS[c.k] = { lo: q(0.25), hi: q(0.75) };
  }
}
function bandOf(c, v) {
  const b = BANDS[c.k];
  if (!b || b.lo === b.hi) return '';
  if (c.good === 'high') return v >= b.hi ? 'good' : v <= b.lo ? 'bad' : '';
  return v <= b.lo ? 'good' : v >= b.hi ? 'bad' : '';
}

/* ---------- cells ---------- */
function creativeCell(a, i) {
  const poster = a.poster ? `live/poster/${a.poster}` : '';
  const clip = a.clip ? `live/clip/${a.clip}` : '';
  const inner = poster ? `<img loading="lazy" src="${poster}" alt="">`
    : `<span class="noimg">${a.kind === 'video' ? '▶' : '▦'}</span>`;
  const tip = clip ? 'Hover to play · click to open' : 'No local video matched · click to open';
  return `<span class="cre${clip ? ' has-clip' : ''}" data-i="${i}"${clip ? ` data-clip="${clip}"` : ''} title="${tip}">${inner}${clip ? '<span class="playdot">▶</span>' : ''}</span>`;
}

function idCell(a, i, rank, compact) {
  if (compact) return `<td class="id compact"><span class="rk">${rank}</span>${creativeCell(a, i)}</td>`;
  const off = a.status && a.status !== 'ACTIVE';
  return `<td class="id"><span class="rk">${rank}</span>${creativeCell(a, i)}<span class="nm">
    <b>${esc(a.name || '(unnamed)')}</b>
    <span class="as">${esc(a.adset || '')}</span>
    <span class="dt">${F.date(a.first)} → ${F.date(a.last)} · ${a.days}d${off ? ' · paused' : ''} · <b class="sp">${F.usd0(a.spend)}</b></span>
  </span></td>`;
}

function bodyHTML(side, rows, index) {
  const cols = shown(side);
  const compact = side === 'hard';
  return rows.map((a, n) => {
    const i = index.get(a);
    const tds = cols.map(c => {
      const v = a[c.k];
      let cls = c.f === 'rank' ? 'n rank' : 'n';
      if (c.good && v != null) { const b = bandOf(c, v); if (b) cls += ' ' + b; }
      return `<td class="${cls}">${F[c.f](v)}</td>`;
    }).join('');
    return `<tr data-i="${i}">${idCell(a, i, n + 1, compact)}${tds}</tr>`;
  }).join('');
}

function headHTML(side) {
  const cols = shown(side);
  const groups = [];
  for (const c of cols) {
    const last = groups[groups.length - 1];
    if (last && last.g === c.g) last.n++; else groups.push({ g: c.g, n: 1 });
  }
  const idTh = side === 'hard'
    ? '<th class="id compact" rowspan="2">Ad</th>'
    : '<th class="id" rowspan="2">Ad · ad set · run · spend</th>';
  const gr = groups.map(g => `<th class="grp" colspan="${g.n}">${esc(g.g)}</th>`).join('');
  const hr = cols.map(c => {
    const on = lstate.sort === c.k;
    const arrow = on ? (lstate.dir === 'asc' ? ' ↑' : ' ↓') : '';
    return `<th class="sortable${on ? ' on' : ''}" data-sort="${c.k}" style="min-width:${c.w}px" title="${esc(c.help || c.t)}">${esc(c.t)}${arrow}</th>`;
  }).join('');
  return `<thead><tr class="grps">${idTh}${gr}</tr><tr class="hdr">${hr}</tr></thead>`;
}

function paneHTML(side, rows, index) {
  const isSoft = side === 'soft';
  return `<section class="pane ${side}">
    <div class="pane-head">
      <h2>${isSoft ? 'Soft metrics' : 'Hard metrics'}</h2>
      <span class="sub">${isSoft ? 'what attention cost' : 'what it actually sold'}</span>
      <span class="grow"></span>
      <button class="btn sm" data-sortbest="${isSoft ? 'soft_score' : 'hard_score'}">Sort by best</button>
      <button class="btn sm" data-cols="${side}">Columns ${shown(side).length}/${ALL[side].length}</button>
    </div>
    <div class="pane-scroll"><table class="live">${headHTML(side)}<tbody>${bodyHTML(side, rows, index)}</tbody></table></div>
  </section>`;
}

function kpis() {
  const m = DATA.meta;
  const k = (l, v, s) => `<div class="kpi"><span class="l">${l}</span><b>${v}</b><span class="s">${s}</span></div>`;
  return `<div class="kpis">
    ${k('Spend', F.usd0(m.spend), `${m.ads} ads, ${m.window_start} to ${m.window_end}`)}
    ${k('Revenue', F.usd0(m.revenue), `${m.purchases} purchases`)}
    ${k('ROAS', nf(m.roas, 2), 'account blended')}
    ${k('CPA', F.usd0(m.cpa), `AOV $${nf(m.revenue / m.purchases, 0)}`)}
    ${k('CPM / CPC', `${F.usd2(m.cpm)} / ${F.usd2(m.cpc)}`, 'per 1k / per link click')}
    ${k('Funnel', `${nf(m.lpv)} → ${nf(m.atc)} → ${nf(m.ic)} → ${m.purchases}`, 'views → cart → checkout → buy')}
  </div>`;
}

function viewLive() {
  if (!DATA) {
    return `<div class="page-head"><h1>Live ad data</h1></div>
      <div class="empty"><h3>${failed ? 'Could not load live ad data' : 'Loading the ad account…'}</h3>
      ${failed ? '<p>data/live-ads.json did not load.</p>' : ''}</div>`;
  }
  const rows = rowsNow();
  computeBands(DATA.ads.filter(a => a.spend >= 50));
  const index = new Map(DATA.ads.map((a, i) => [a, i]));
  const m = DATA.meta;
  return `<div class="page-head">
      <h1>Live ad data</h1>
      <p>Every ad this Meta account has run — <strong>${m.ads} ads</strong>, ${m.window_start} to ${m.window_end}.
      Soft metrics on the left, hard metrics on the right; both panes scroll together so one row reads across
      both. Hover a creative to play it.</p>
      <div class="note"><strong>Attention does not predict revenue in this account.</strong> Thumbstop and hold rate
      are flat-to-negatively correlated with ROAS, while the cost family — cost/ATC, CPM, CPC — is
      predictive. Judge a new creative on <em>Cost score</em>, not <em>Attention score</em>.</div>
    </div>
    ${kpis()}
    <div class="live-controls">
      <input id="lq" type="search" placeholder="Search ad, ad set, campaign, copy…" value="${esc(lstate.q)}">
      <select id="lmin" aria-label="Minimum volume">${Object.entries(MINS).map(([k, v]) => `<option value="${k}"${lstate.min === k ? ' selected' : ''}>${v.label}</option>`).join('')}</select>
      <select id="lkind" aria-label="Creative type">
        <option value="all"${lstate.kind === 'all' ? ' selected' : ''}>Video and static</option>
        <option value="video"${lstate.kind === 'video' ? ' selected' : ''}>Video only</option>
        <option value="static"${lstate.kind === 'static' ? ' selected' : ''}>Static only</option>
      </select>
      <label class="chk"><input type="checkbox" id="loff"${lstate.activeOnly ? ' checked' : ''}> Active only</label>
      <span class="count">${rows.length} shown</span>
      <span class="grow"></span>
      <button class="btn sm" id="lcsv">Download CSV</button>
      <button class="btn sm" id="lreset">Reset columns</button>
    </div>
    <div class="live-wrap">${paneHTML('soft', rows, index)}${paneHTML('hard', rows, index)}</div>
    <p class="muted live-foot">
      Meta Graph API, 7-day click / 1-day view attribution, account time zone America/Chicago.
      Add-to-cart is inflated by duplicate senders and internal traffic — a relative signal only.
      Purchases are FB-pixel. ${m.with_clip} of ${m.ads} ads have a local video preview
      (${Math.round(100 * m.with_clip / m.ads)}%); the rest show the Meta thumbnail, because the Graph video
      node is permission-blocked for this token. Rates are hidden below the volume floor rather than
      computed on a tiny denominator. Built ${new Date(m.built_at).toLocaleString('en-US', { timeZone: 'America/New_York' })} ET.
    </p>
    <div id="colpop" class="colpop" hidden></div>
    <div id="cinema" class="cinema" hidden><div class="cinema-bg" data-cclose></div><div class="cinema-box"></div></div>`;
}

/* ---------- column chooser ---------- */
function openCols(side, anchor) {
  const pop = $('#colpop');
  if (!pop || !anchor) return;
  const groups = [];
  for (const c of ALL[side]) {
    let g = groups.find(x => x.g === c.g);
    if (!g) groups.push(g = { g: c.g, cols: [] });
    g.cols.push(c);
  }
  pop.innerHTML = `<div class="colpop-head"><b>${side === 'soft' ? 'Soft' : 'Hard'} columns</b>
      <span class="grow"></span>
      <button class="btn sm" data-colall="${side}">All</button>
      <button class="btn sm" data-coldef="${side}">Defaults</button>
      <button class="icon-btn" data-colclose aria-label="Close">✕</button></div>
    <div class="colpop-body">${groups.map(g => `<div class="colgrp"><span class="cg">${esc(g.g)}</span>
      ${g.cols.map(c => `<label title="${esc(c.help || '')}"><input type="checkbox" data-col="${side}:${c.k}"${visible[side].includes(c.k) ? ' checked' : ''}> ${esc(c.t)}</label>`).join('')}
    </div>`).join('')}</div>`;
  pop.hidden = false;
  pop.dataset.side = side;
  const r = anchor.getBoundingClientRect();
  const w = pop.offsetWidth || 320;
  pop.style.top = `${r.bottom + window.scrollY + 6}px`;
  pop.style.left = `${Math.max(8, Math.min(r.left + window.scrollX, window.innerWidth - w - 12))}px`;
}
function closeCols() { const p = $('#colpop'); if (p) { p.hidden = true; delete p.dataset.side; } }

/* ---------- hover preview ---------- */
function startHover(cell) {
  if (!cell.dataset.clip || cell.querySelector('video')) return;
  const v = document.createElement('video');
  v.src = cell.dataset.clip;
  v.muted = true; v.loop = true; v.playsInline = true; v.autoplay = true; v.preload = 'none';
  cell.appendChild(v);
  const p = v.play();
  if (p && p.catch) p.catch(() => {});   // autoplay refused: the poster stays
}
function stopHover(cell) {
  const v = cell.querySelector('video');
  if (v) { v.pause(); v.removeAttribute('src'); v.remove(); }
}

function openCinema(i) {
  const a = DATA.ads[i];
  if (!a) return;
  const media = a.clip
    ? `<video src="live/clip/${a.clip}" controls autoplay loop muted playsinline${a.poster ? ` poster="live/poster/${a.poster}"` : ''}></video>`
    : a.poster ? `<img src="live/poster/${a.poster}" alt="">` : '<div class="noimg big">▦</div>';
  const row = (l, v) => `<dt>${l}</dt><dd>${v}</dd>`;
  $('.cinema-box').innerHTML = `<button class="icon-btn close" data-cclose aria-label="Close">✕</button>
    <div class="cin-media">${media}</div>
    <div class="cin-meta">
      <h3>${esc(a.name || '(unnamed)')}</h3>
      <p class="muted">${esc(a.adset || '')}<br>${esc(a.campaign || '')}</p>
      <dl class="kv">
        ${row('Run', `${F.date(a.first)} → ${F.date(a.last)} (${a.days} active days)${a.status && a.status !== 'ACTIVE' ? ' · paused' : ''}`)}
        ${row('Spend', `${F.usd0(a.spend)} · ${F.int(a.imp)} impressions`)}
        ${row('Soft', `CPM ${F.usd2(a.cpm)} · CPC ${F.usd2(a.cpc)} · CTR ${F.pct(a.ctr)} · thumbstop ${F.pct(a.hook)} · hold ${F.pct(a.hold)}`)}
        ${row('Hard', `ROAS ${F.num2(a.roas)} · ${F.int(a.pur)} purchases · ${F.usd0(a.rev)} · CPA ${F.usd0(a.cpa)} · cost/ATC ${F.usd2(a.cpatc)}`)}
      </dl>
      ${a.body ? `<h4>Primary text</h4><pre class="copy">${esc(a.body)}</pre>` : ''}
      ${a.ig ? `<p><a class="btn sm" href="${esc(a.ig)}" target="_blank" rel="noopener">Open on Instagram ↗</a></p>` : ''}
      ${a.clip ? '' : '<p class="muted sm">No local video file matched this ad, so the frame above is the Meta thumbnail.</p>'}
    </div>`;
  $('#cinema').hidden = false;
  document.body.style.overflow = 'hidden';
}
function closeCinema() {
  const c = $('#cinema');
  if (!c || c.hidden) return;
  const v = c.querySelector('video'); if (v) v.pause();
  c.hidden = true;
  document.body.style.overflow = '';
}

/* ---------- csv ---------- */
function downloadCSV() {
  const cols = [...shown('soft'), ...shown('hard')];
  const rows = rowsNow();
  const q = v => {
    const s = v == null ? '' : String(v);
    return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  const lines = [['rank', 'ad', 'ad_set', 'campaign', 'status', 'first_day', 'last_day', 'active_days', 'spend',
    ...cols.map(c => c.t)].map(q).join(',')];
  rows.forEach((a, n) => lines.push([n + 1, a.name, a.adset, a.campaign, a.status, a.first, a.last, a.days, a.spend,
    ...cols.map(c => a[c.k])].map(q).join(',')));
  const blob = new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8' });
  const u = URL.createObjectURL(blob), el = document.createElement('a');
  el.href = u;
  el.download = `celeste-live-ads-${new Date().toISOString().slice(0, 10)}.csv`;
  el.click();
  URL.revokeObjectURL(u);
}

/* ---------- wiring ---------- */
let scrollTop = 0;   // shared vertical offset, survives repaints

function syncPanes(w) {
  const panes = $$('.pane-scroll', w);
  if (panes.length < 2) return;
  let lock = false;
  panes.forEach(p => {
    p.scrollTop = scrollTop;
    p.addEventListener('scroll', () => {
      if (lock) return;
      lock = true;
      scrollTop = p.scrollTop;
      panes.forEach(o => { if (o !== p) o.scrollTop = p.scrollTop; });
      // horizontal stays independent; only the vertical axis is mirrored
      requestAnimationFrame(() => { lock = false; });
    }, { passive: true });
  });
}

function wire(rerender) {
  const w = $('.live-wrap');
  if (!w) return;
  syncPanes(w);
  const bind = (sel, ev, fn) => { const el = $(sel); if (el) el[ev] = fn; };
  bind('#lq', 'oninput', e => { lstate.q = e.target.value.trim(); scrollTop = 0; rerender(); });
  bind('#lmin', 'onchange', e => { lstate.min = e.target.value; scrollTop = 0; rerender(); });
  bind('#lkind', 'onchange', e => { lstate.kind = e.target.value; scrollTop = 0; rerender(); });
  bind('#loff', 'onchange', e => { lstate.activeOnly = e.target.checked; scrollTop = 0; rerender(); });
  bind('#lcsv', 'onclick', downloadCSV);
  bind('#lreset', 'onclick', () => { visible = defaults(); saveCols(); rerender(); });

  w.addEventListener('mouseover', e => {
    const cell = e.target.closest('.cre.has-clip');
    if (cell && !cell.contains(e.relatedTarget)) startHover(cell);
    const tr = e.target.closest('tr[data-i]');
    if (tr) $$(`tr[data-i="${tr.dataset.i}"]`, w).forEach(x => x.classList.add('hl'));
  });
  w.addEventListener('mouseout', e => {
    const cell = e.target.closest('.cre.has-clip');
    if (cell && !cell.contains(e.relatedTarget)) stopHover(cell);
    const tr = e.target.closest('tr[data-i]');
    if (tr && !tr.contains(e.relatedTarget)) $$(`tr[data-i="${tr.dataset.i}"]`, w).forEach(x => x.classList.remove('hl'));
  });
}

/* ---------- delegated events (tab-scoped) ---------- */
const live = () => window.__liveActive === true && DATA;

document.addEventListener('click', e => {
  if (!live()) return;
  const cre = e.target.closest('.cre');
  if (cre) return openCinema(+cre.dataset.i);
  if (e.target.closest('[data-cclose]')) return closeCinema();

  const sb = e.target.closest('[data-sortbest]');
  if (sb) { lstate.sort = sb.dataset.sortbest; lstate.dir = 'desc'; scrollTop = 0; return window.__liveRerender(); }

  const th = e.target.closest('th[data-sort]');
  if (th) {
    const k = th.dataset.sort;
    const col = [...SOFT, ...HARD].find(c => c.k === k);
    if (lstate.sort === k) lstate.dir = lstate.dir === 'desc' ? 'asc' : 'desc';
    else { lstate.sort = k; lstate.dir = col && col.good === 'low' ? 'asc' : 'desc'; }
    scrollTop = 0;
    return window.__liveRerender();
  }

  const cb = e.target.closest('[data-cols]');
  if (cb) return openCols(cb.dataset.cols, cb);
  if (e.target.closest('[data-colclose]')) return closeCols();

  const all = e.target.closest('[data-colall]');
  if (all) {
    const s = all.dataset.colall;
    visible[s] = ALL[s].map(c => c.k); saveCols();
    window.__liveRerender(); return reopenCols(s);
  }
  const def = e.target.closest('[data-coldef]');
  if (def) {
    const s = def.dataset.coldef;
    visible[s] = defaults()[s]; saveCols();
    window.__liveRerender(); return reopenCols(s);
  }
  if (!e.target.closest('#colpop')) closeCols();
});

document.addEventListener('change', e => {
  if (!live()) return;
  const c = e.target.closest('[data-col]');
  if (!c) return;
  const [side, k] = c.dataset.col.split(':');
  const list = visible[side];
  if (c.checked) {
    if (!list.includes(k)) visible[side] = ALL[side].filter(x => list.includes(x.k) || x.k === k).map(x => x.k);
  } else {
    const i = list.indexOf(k);
    if (i >= 0) list.splice(i, 1);
  }
  saveCols();
  window.__liveRerender();
  reopenCols(side);
});

function reopenCols(side) {
  const btn = document.querySelector(`[data-cols="${side}"]`);
  if (btn) openCols(side, btn);
}

document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  closeCinema(); closeCols();
});

/* ---------- public API used by app.js ---------- */
if (!visible) visible = loadCols();
window.LiveData = {
  html: () => audiencePanel() + viewLive(),
  wire(rerender) {
    window.__liveRerender = rerender;
    wireAudience();
    wire(rerender);
  },
  /* resolves once the data is in memory; cb(changed) tells the caller to repaint */
  ensure(cb) {
    if (DATA || loading) return cb(false);
    loading = true;
    fetch('data/live-ads.json')
      .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(d => { DATA = d; loading = false; cb(true); })
      .catch(() => { loading = false; failed = true; cb(true); });
  },
};
})();
