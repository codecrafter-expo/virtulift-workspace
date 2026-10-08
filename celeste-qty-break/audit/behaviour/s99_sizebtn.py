"""One Celeste load: computed styles of the theme's size buttons (inactive vs active) and the size label."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bt
from bt import H

async def main():
    async with H.session() as s:
        pg = await bt.open_page(s, "us", "m")
        js = r"""() => { const R = document.querySelector('.clx-pk'); const SID = R.getAttribute('data-section-id');
          const props = ['backgroundColor','color','borderTopColor','borderTopWidth','fontWeight','outline','boxShadow','opacity'];
          const st = el => { const cs = getComputedStyle(el); const o = {}; props.forEach(p => o[p] = cs[p]); return o; };
          const btns = [...document.querySelectorAll('.pdp-size-btn[data-section-id="' + SID + '"]')];
          const lbl = document.getElementById('pdp-size-label-' + SID);
          return {count: btns.length, inactive: btns[1] ? st(btns[1]) : null, label: lbl ? {text: lbl.textContent, cls: lbl.className} : null,
                  heading: (document.querySelector('.pdp-size-option-block .pdp-option-heading') || {}).textContent}; }"""
        before = await pg.evaluate(js)
        await pg.evaluate("() => { const b = [...document.querySelectorAll('.pdp-size-btn')].find(x => x.getAttribute('data-option-value') === 'M'); b.scrollIntoView({block:'center'}); }")
        await pg.wait_for_timeout(300)
        await pg.locator('.pdp-size-btn[data-option-value="M"]').first.click()
        await pg.wait_for_timeout(700)
        after = await pg.evaluate(js.replace("btns[1] ? st(btns[1]) : null", "btns[1] ? st(btns[1]) : null, active: (btns.find(b => b.classList.contains('active')) ? st(btns.find(b => b.classList.contains('active'))) : null)"))
        H.dump({"before": before, "after": after}, "behaviour/s99_sizebtn")
        print(json.dumps({"before": before, "after": after}, indent=1))
asyncio.run(main())
