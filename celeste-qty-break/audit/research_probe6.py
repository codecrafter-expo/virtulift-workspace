import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
H.URLS["plus_live"] = "https://celestelamour.com/products/hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings?no_popup=1"
H.CELESTE = tuple(H.CELESTE) + ("plus_live",)
FIXED = r"""
() => {
  const t=e=>e?(e.innerText||'').replace(/\s+/g,' ').trim().slice(0,110):null;
  const out=[];
  for (const el of document.querySelectorAll('body *')) {
    const cs=getComputedStyle(el); if(cs.position!=='fixed') continue;
    const r=el.getBoundingClientRect(); if(r.height<20||r.width<80) continue;
    if(cs.display==='none'||cs.visibility==='hidden') continue;
    out.push({tag:el.tagName.toLowerCase(), cls:(el.className||'').toString().slice(0,90), y:Math.round(r.y), h:Math.round(r.h||r.height), z:cs.zIndex, text:t(el)});
  }
  return out;
}"""
async def main():
    res={}
    async with H.session() as s:
        pg=await s.open("pk_live","m")
        await pg.evaluate("()=>scrollTo(0, document.body.scrollHeight*0.45)"); await pg.wait_for_timeout(1800)
        res["pack_m_fixed_scrolled"]=await pg.evaluate(FIXED)
        await H.page_shot(pg,"research/pack_live_m_sticky")
        pg2=await s.open("plus_live","m")
        await pg2.evaluate("()=>scrollTo(0, document.body.scrollHeight*0.45)"); await pg2.wait_for_timeout(1800)
        res["plus_m_fixed_scrolled"]=await pg2.evaluate(FIXED)
    H.dump(res,"research/_probe6_sticky")
    print(json.dumps(res,indent=1,ensure_ascii=False))
asyncio.run(main())
