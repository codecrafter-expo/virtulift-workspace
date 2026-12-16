// kalo_list.js - Pass 0: pull a product's video list, ranked by GMV, from a LOGGED-IN kalodata.com tab.
//
// Cloudflare blocks scripted calls to kalodata.com, so this runs inside the browser (Claude in
// Chrome: javascript_tool). Open https://www.kalodata.com/robots.txt first: the request works from any
// page on the site, and the product page is heavy enough to freeze the tab on a busy machine.
// Edit the constants and run it. It returns at once and keeps working in the page (~4 min); poll
// window.__kalo, and close the tab only once __kalo.saved is set and the file is in Downloads:
// kalo_<PRODUCT>_rows.json (a Blob download keeps the JSON out of the agent's context).
//
// Contracts (see PRODUCT_PULL.md): language/country/currency headers are REQUIRED or you get
// success:true with an empty array; pageSize 100 works, 200 silently returns 0 rows; more than ~9
// rapid calls also returns empty arrays, so pages are paced 1.6 s and an empty page is retried.
//
// Two traps this guards against:
// - Kalodata can SILENTLY SHORTEN the range. On 2026-12-14 a 365-day request came back with ~180
//   days of sales, no error. __kalo.clipped compares the full range with its last 180 days: if every
//   top-100 figure is the same, the early months are missing (or the product had no sales then).
// - Past a few hundred ranks many videos tie on GMV and paging over ties skips some. Other sort
//   orders fill the gaps; __kalo.added shows how many each one contributed (the last should be ~0).
const PRODUCT = '1729619861328990466';
const START = '2025-12-13', END = '2026-12-13';
const PASSES = [['revenue', 'DESC', 20], ['views', 'DESC', 30], ['revenue', 'ASC', 30], ['sale', 'DESC', 20]];

const K = window.__kalo = {map: {}, added: {}, clipped: null, saved: 0};
const usd = s => { s = String(s).replace(/[$,]/g, ''); const k = {k: 1e3, m: 1e6}[s.slice(-1).toLowerCase()]; return k ? parseFloat(s) * k : parseFloat(s); };
const H = {'content-type': 'application/json', 'language': 'en-US', 'country': 'US', 'currency': 'USD'};
const page = async (start, pageNo, field, type) => {
  for (let t = 0; t < 4; t++) {
    await new Promise(r => setTimeout(r, t ? 4000 * t : 1600));
    const j = await fetch('/product/detail/video/queryList', {method: 'POST', headers: H,
      body: JSON.stringify({id: PRODUCT, startDate: start, endDate: END, authority: true, pageNo, pageSize: 100, sort: [{field, type}]})})
      .then(r => r.json()).catch(() => null);
    if (j && j.data && j.data.length) return j.data;
  }
  return [];
};
(async () => {
  const late = new Date(new Date(END) - 180 * 864e5).toISOString().slice(0, 10);
  const full = await page(START, 1, 'revenue', 'DESC');
  const half = Object.fromEntries((await page(late, 1, 'revenue', 'DESC')).map(r => [r.id, usd(r.revenue)]));
  // "same" = within 2%: the shortened range does not start on exactly the same day
  K.clipped = START < late && full.length > 0 && full.every(r => Math.abs((half[r.id] || 0) - usd(r.revenue)) <= 0.02 * usd(r.revenue) + 1);
  for (const [f, t, n] of PASSES) {
    K.added[f + ' ' + t] = 0;
    for (let p = 1; p <= n; p++) {
      const d = await page(START, p, f, t);
      if (!d.length) break;
      d.forEach(r => { if (!K.map[r.id]) { K.map[r.id] = r; if (usd(r.revenue) > 0) K.added[f + ' ' + t]++; } });
    }
  }
  const rows = Object.values(K.map).sort((a, b) => usd(b.revenue) - usd(a.revenue) || (b.sale || 0) - (a.sale || 0)
    || usd(b.views) - usd(a.views) || (a.id < b.id ? -1 : 1));
  rows.forEach((r, i) => { r.rank = i + 1; r.window = START + ' to ' + END + (K.clipped ? ' (SHORTENED by Kalodata)' : ''); });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(rows)], {type: 'application/json'}));
  a.download = 'kalo_' + PRODUCT + '_rows.json';
  document.body.appendChild(a); a.click();
  K.saved = rows.length;
})();
'running: poll window.__kalo (clipped, added, saved)';
