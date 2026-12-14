// kalo_list.js - Pass 0: pull a product's video list, ranked by GMV, from a LOGGED-IN kalodata.com tab.
//
// Cloudflare blocks scripted calls to kalodata.com, so this runs inside the browser (Claude in
// Chrome: javascript_tool on any kalodata.com page). Edit the four constants, run it, wait ~30 s.
// The rows land in Downloads as kalo_<PRODUCT>_rows.json (a Blob download keeps 400 KB of JSON out
// of the agent's context). If the tool call times out (it often does past ~10 pages), the loop keeps
// running in the page: read window.__kaloRows.length a few seconds later.
//
// Contracts (see PRODUCT_PULL.md): language/country/currency headers are REQUIRED or you get
// success:true with an empty array; pageSize 100 works, 200 silently returns 0 rows; more than ~9
// rapid calls also returns empty arrays, so pages are paced 1.5 s and an empty page is retried.
// Past the first few hundred ranks many videos tie on GMV, and pagination over ties is unstable:
// expect duplicate ids across pages. price_study.sh dedupes them and keeps the first rank.
const PRODUCT = '1729619861328990466';
const START = '2025-12-13', END = '2026-12-13';   // product endpoint accepts a true 365-day span
const PAGES = 13;                                  // 100 rows each; ~25% of rows are not obtainable video

const H = {'content-type': 'application/json', 'language': 'en-US', 'country': 'US', 'currency': 'USD'};
const base = {id: PRODUCT, startDate: START, endDate: END, authority: true};
const all = [];
window.__kaloRows = all;
for (let pg = 1; pg <= PAGES; pg++) {
  let rows = [];
  for (let t = 0; t < 4; t++) {
    await new Promise(r => setTimeout(r, t ? 4000 * t : 1500));
    const j = await fetch('/product/detail/video/queryList', {method: 'POST', headers: H,
      body: JSON.stringify({...base, pageNo: pg, pageSize: 100, sort: [{field: 'revenue', type: 'DESC'}]})})
      .then(r => r.json()).catch(e => ({err: String(e)}));
    rows = (j && j.data) || [];
    if (rows.length) break;
  }
  rows.forEach((r, i) => { r.rank = (pg - 1) * 100 + i + 1; all.push(r); });
}
const a = document.createElement('a');
a.href = URL.createObjectURL(new Blob([JSON.stringify(all)], {type: 'application/json'}));
a.download = 'kalo_' + PRODUCT + '_rows.json';
document.body.appendChild(a); a.click();
({total: all.length, unique: new Set(all.map(r => r.id)).size, last: all.length ? all[all.length - 1].revenue : null});
