import asyncio, json, harness as H
async def main():
    async with H.session() as s:
        out = []
        for site, vp in [("us", "m"), ("sc", "m"), ("us", "m375"), ("us", "d")]:
            pg = await s.open(site, vp)
            for tier in (2, 1, 0):   # singles, 3, 6
                await pg.evaluate("(i) => document.querySelectorAll('.clx-pk__tier input')[i].click()", tier)
                await pg.wait_for_timeout(400)
                r = await pg.evaluate("""() => { const R = document.querySelector('.clx-pk'); const c = R.querySelector('.clx-pk__dc-content'), b = R.querySelector('.clx-pk__dc-btn'), o = R.querySelector('.clx-pk__dc-offer');
                  const sh = R.querySelector('.clx-pk__ship'); const tot = R.querySelector('[data-pk-total]');
                  return {price: R.querySelector('[data-pk-dc-price]').textContent, rowH: Math.round(c.getBoundingClientRect().height*10)/10, btnW: Math.round(b.getBoundingClientRect().width), btnH: Math.round(b.getBoundingClientRect().height),
                          offerLines: Math.round(o.getBoundingClientRect().height / parseFloat(getComputedStyle(o).lineHeight || 17)), overflow: c.scrollWidth > c.clientWidth + 1,
                          shipH: Math.round(sh.getBoundingClientRect().height*10)/10, totalW: getComputedStyle(tot).fontWeight}; }""")
                r.update(site=site, vp=vp, tier=["6", "3", "1"][tier])
                out.append(r)
        for r in out: print(json.dumps(r))
asyncio.run(main())
