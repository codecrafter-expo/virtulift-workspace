# Read-only: popups, sticky bar, gallery structure, Singles price. No cart actions.
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
PLUS = "https://celestelamour.com/products/hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings?no_popup=1"
H.URLS["plus_live"] = PLUS
H.CELESTE = tuple(H.CELESTE) + ("plus_live",)

GAL = r"""
() => {
  const t=e=>e?(e.innerText||'').replace(/\s+/g,' ').trim().slice(0,90):null;
  const panel = document.querySelector('.pdp-media-panel');
  const out = {panel_cls: panel ? (panel.className||'').toString() : null, children: []};
  if (panel) {
    const walk=(el,d)=>{ for(const c of el.children){ const cs=getComputedStyle(c), r=c.getBoundingClientRect();
      const hid = cs.display==='none'||cs.visibility==='hidden'||(r.width===0&&r.height===0);
      out.children.push({d, tag:c.tagName.toLowerCase(), id:c.id||null, cls:(c.className||'').toString().slice(0,110), hid,
                         w:Math.round(r.width), h:Math.round(r.height), text:t(c)});
      if(d<1 && !hid) walk(c,d+1); } };
    walk(panel,0);
  }
  out.img_count = document.querySelectorAll('.pdp-media-panel img').length;
  out.first_imgs = [...document.querySelectorAll('.pdp-media-panel img')].slice(0,4).map(i=>({alt:i.alt, src:(i.currentSrc||i.src||'').split('?')[0].slice(-60), w:i.naturalWidth}));
  return out;
}"""

OPEN_MODAL = r"""
(label) => {
  const cands = [...document.querySelectorAll('button, a, [role="button"]')];
  const el = cands.find(e => (e.innerText||'').replace(/\s+/g,' ').trim().toLowerCase() === label.toLowerCase());
  if (!el) return 'NOT FOUND';
  el.click(); return 'clicked ' + el.tagName + '.' + (el.className||'').toString().slice(0,70);
}"""

MODAL_STATE = r"""
() => {
  const t=e=>e?(e.innerText||'').replace(/\s+/g,' ').trim():null;
  const vis = el => { const cs=getComputedStyle(el), r=el.getBoundingClientRect();
    return cs.display!=='none' && cs.visibility!=='hidden' && parseFloat(cs.opacity)>0.05 && r.width>40 && r.height>40; };
  const open = [];
  for (const el of document.querySelectorAll('div,dialog,section,aside')) {
    const cs = getComputedStyle(el);
    if (cs.position!=='fixed') continue;
    if (!vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width*r.height < innerWidth*innerHeight*0.15) continue;
    open.push({tag:el.tagName.toLowerCase(), id:el.id||null, cls:(el.className||'').toString().slice(0,120),
               w:Math.round(r.width), h:Math.round(r.height), z:cs.zIndex, text:(t(el)||'').slice(0,700)});
  }
  return open;
}"""

STICKY = r"""
() => {
  const t=e=>e?(e.innerText||'').replace(/\s+/g,' ').trim().slice(0,120):null;
  const els=[...document.querySelectorAll('[class*="sticky-atc"], [class*="sticky-add"], [class*="pdp-sticky"], .clx-pk__sticky, .hl-sticky-atc')];
  return els.map(e=>{const cs=getComputedStyle(e), r=e.getBoundingClientRect();
    return {cls:(e.className||'').toString().slice(0,110), pos:cs.position, display:cs.display, transform:cs.transform,
            opacity:cs.opacity, y:Math.round(r.y), h:Math.round(r.height), text:t(e)};});
}"""

async def main():
    res = {}
    async with H.session() as s:
        # Singles price on the pack page
        pg = await s.open("pk_live", "d", extra="&pack=1")
        res["pack_singles_pack1"] = await pg.evaluate(r"""()=>{const t=e=>e?(e.innerText||'').replace(/\s+/g,' ').trim():null;
            return {sale:t(document.querySelector('.pdp-sale-price')), compare:t(document.querySelector('.pdp-compare-price')),
                    clx:t(document.querySelector('.clx-pk')).slice(0,420), url:location.href};}""")
        # pack popups
        res["pack_compare_click"] = await pg.evaluate(OPEN_MODAL, "Compare Lengths")
        await pg.wait_for_timeout(1200); res["pack_compare_modal"] = await pg.evaluate(MODAL_STATE)
        await H.page_shot(pg, "research/pack_live_d_compare_lengths")
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(800)
        res["pack_guide_click"] = await pg.evaluate(OPEN_MODAL, "Size Guide")
        await pg.wait_for_timeout(1200); res["pack_guide_modal"] = await pg.evaluate(MODAL_STATE)
        await H.page_shot(pg, "research/pack_live_d_size_guide")
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(600)
        res["pack_gallery"] = await pg.evaluate(GAL)
        res["pack_sticky_top"] = await pg.evaluate(STICKY)
        await pg.evaluate("()=>scrollTo(0, document.body.scrollHeight*0.45)"); await pg.wait_for_timeout(1500)
        res["pack_sticky_scrolled"] = await pg.evaluate(STICKY)
        await H.page_shot(pg, "research/pack_live_d_sticky")

        # plus popups / gallery / sticky
        pg2 = await s.open("plus_live", "d")
        res["plus_sizechart_click"] = await pg2.evaluate(OPEN_MODAL, "Size Chart")
        await pg2.wait_for_timeout(1500); res["plus_sizechart_modal"] = await pg2.evaluate(MODAL_STATE)
        await H.page_shot(pg2, "research/plus_live_d_size_chart")
        await pg2.keyboard.press("Escape"); await pg2.wait_for_timeout(800)
        res["plus_compare_click"] = await pg2.evaluate(OPEN_MODAL, "Compare Lengths")
        res["plus_compare_click_short"] = await pg2.evaluate(OPEN_MODAL, "Compare")
        res["plus_gallery"] = await pg2.evaluate(GAL)
        res["plus_sticky_top"] = await pg2.evaluate(STICKY)
        await pg2.evaluate("()=>scrollTo(0, document.body.scrollHeight*0.45)"); await pg2.wait_for_timeout(1500)
        res["plus_sticky_scrolled"] = await pg2.evaluate(STICKY)
        await H.page_shot(pg2, "research/plus_live_d_sticky")

        pg3 = await s.open("plus_live", "m")
        res["plus_gallery_m"] = await pg3.evaluate(GAL)
        res["plus_sticky_m_top"] = await pg3.evaluate(STICKY)
        await pg3.evaluate("()=>scrollTo(0, document.body.scrollHeight*0.45)"); await pg3.wait_for_timeout(1500)
        res["plus_sticky_m_scrolled"] = await pg3.evaluate(STICKY)
        await H.page_shot(pg3, "research/plus_live_m_sticky")
        pg4 = await s.open("pk_live", "m")
        res["pack_gallery_m"] = await pg4.evaluate(GAL)
    H.dump(res, "research/_probe5_modals")
    print(json.dumps(res, indent=1, ensure_ascii=False)[:14000])
asyncio.run(main())
