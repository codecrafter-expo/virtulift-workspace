import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402
JS = r"""() => {
  const cards=[...document.querySelectorAll('.clx-fam__card')];
  return cards.map(c => ({
    cls: c.className,
    name: (c.querySelector('.clx-fam__name')||{}).innerText,
    offer: [...c.querySelectorAll('.clx-fam__offer')].map(o=>(o.innerText||'').trim()),
    flag: (c.querySelector('.clx-fam__flag')||{}).innerText || null,
    here: !!c.querySelector('.clx-fam__here'),
    href: c.tagName==='A' ? (c.getAttribute('href')||'') : (c.querySelector('a')||{}).getAttribute ? c.querySelector('a').getAttribute('href') : null,
    visibleText: (c.innerText||'').replace(/\s+/g,' ').trim()
  }));
}"""
async def main():
    out={}
    async with H.session() as s:
        for key,lab in (("pk","straight"),("pkp","plus")):
            pg = await s.open(key, "d", wait_ms=9000)
            await pg.evaluate("() => { const e=document.querySelector('.clx-fam'); if(e) e.scrollIntoView({block:'center'}); }")
            await pg.wait_for_timeout(900)
            out[lab] = await pg.evaluate(JS)
            await H.shot(pg, ".clx-fam", "review/%s_famrow" % lab, pad=12)
    for lab,cards in out.items():
        print("=== %s ===" % lab)
        for c in cards:
            print("  %-10s here=%-5s flag=%-9s offers=%s" % ((c["name"] or "?").strip()[:10], c["here"], c["flag"], c["offer"]))
            print("        text: %s" % c["visibleText"][:95])
    H.dump(out,"famrow")
asyncio.run(main())
