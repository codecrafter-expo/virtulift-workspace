# Read-only probe: where does the LIVE pack page's measurement strip get its numbers,
# and does it react to the Length option?  Nothing is written, nothing is added to cart.
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H

PROBE = r"""() => {
  const out = {theme: (window.Shopify && Shopify.theme) ? {id: Shopify.theme.id, role: Shopify.theme.role} : null};
  // every candidate strip on the page
  out.strips = [...document.querySelectorAll('.bsc-size-measure, [data-bsc-measure-body], [data-bsc-measure-product], .clx-pk__measure, [class*="measure"]')]
    .map(el => ({sel: el.className || el.tagName, id: el.id, hidden: el.hidden,
                 vis: !!el.offsetParent, text: (el.innerText||'').trim().slice(0,160)}))
    .filter(r => r.text || r.id);
  // the JSON payload the strip reads
  const ids = [...document.querySelectorAll('script[id^="PdpSizeChartData-"]')].map(s => s.id);
  out.payload_ids = ids;
  out.payloads = {};
  for (const id of ids) {
    try {
      const j = JSON.parse(document.getElementById(id).textContent || '{}');
      const m = j.json_metafield;
      out.payloads[id] = m ? {
        default_length: m.default_length, default_unit: m.default_unit,
        lengths: (m.lengths||[]).map(l => l.code),
        body_sizes: (m.body_measurements||[]).map(r => r.size),
        product_sizes: (m.product_measurements||[]).map(r => r.size),
        inseam_by_length: (m.product_measurements||[]).map(r => ({
          size: r.size,
          per_length: Object.fromEntries(Object.entries(r.measurements||{}).map(
            ([k,v]) => [k, (v.inseam||{}).in])) }))
      } : {json_metafield: null, legacy_default_length: (j.legacy||{}).default_length,
           legacy_body: (j.legacy||{}).body_measurements, legacy_product: (j.legacy||{}).product_measurements};
    } catch (e) { out.payloads[id] = {error: String(e)}; }
  }
  // option pickers present
  out.option_pickers = [...document.querySelectorAll('[data-option-position]')]
    .slice(0,60).map(b => ({pos: b.dataset.optionPosition, val: b.dataset.optionValue,
                            active: b.classList.contains('active'), cls: b.className.slice(0,70)}));
  // clx-pack's own length + size controls
  out.clx = [...document.querySelectorAll('.clx-pk [data-clx-opt], .clx-pk [data-pk-opt], .clx-pk button[data-value], [data-pkm-open]')]
    .slice(0,60).map(b => ({tag: b.tagName, txt: (b.innerText||'').trim().slice(0,30),
                            attrs: Object.fromEntries([...b.attributes].map(a=>[a.name,a.value.slice(0,40)]))}));
  return out;
}"""

async def main():
    res = {}
    async with H.session() as s:
        for vp in ("d", "m"):
            pg = await s.open("pk_live", vp)
            await H.sweep(pg)
            await pg.wait_for_timeout(1200)
            res[vp] = await pg.evaluate(PROBE)
            # Click through Length values and re-read the strip text each time.
            res[vp]["length_walk"] = await pg.evaluate(r"""async () => {
              const log = [];
              const read = () => [...document.querySelectorAll('[data-bsc-measure-product], .bsc-size-measure')]
                 .map(e => ({id: e.id||e.className, hidden: e.hidden, t: (e.innerText||'').replace(/\s+/g,' ').trim().slice(0,140)}));
              // pick a size first (Liquid hides the strip until a size is chosen)
              const sizeBtns = [...document.querySelectorAll('.pdp-size-option-block .pdp-size-btn')];
              if (sizeBtns.length) { sizeBtns[1] ? sizeBtns[1].click() : sizeBtns[0].click();
                                     await new Promise(r=>setTimeout(r,500)); }
              log.push({step: 'after size click', sizes: sizeBtns.map(b=>b.dataset.optionValue), strip: read()});
              // now walk every Length control we can find
              const lenBtns = [...document.querySelectorAll('[data-option-position]')]
                 .filter(b => /^(7\/8|full)/i.test(b.dataset.optionValue || ''));
              for (const b of lenBtns) {
                b.click(); await new Promise(r=>setTimeout(r,700));
                log.push({step: 'length=' + b.dataset.optionValue, pos: b.dataset.optionPosition, strip: read()});
              }
              // clx-pack's own length pills, if any
              const pills = [...document.querySelectorAll('.clx-pk button, .clx-pk [role="radio"]')]
                 .filter(b => /7\/8|full/i.test(b.innerText||''));
              for (const b of pills) {
                b.click(); await new Promise(r=>setTimeout(r,700));
                log.push({step: 'clx pill=' + (b.innerText||'').trim().slice(0,20), strip: read()});
              }
              return log;
            }""")
            await H.page_shot(pg, "sizechart/pk_live_%s" % vp, full=False)
    print(json.dumps(res, indent=1, ensure_ascii=False)[:14000])
    H.dump(res, "research/pk_live_sizechart_probe")

asyncio.run(main())
