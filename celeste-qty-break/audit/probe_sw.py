import celeste_qa_ua  # noqa: F401
import asyncio, os, sys, json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import harness as H
async def main():
    async with H.session() as s:
        pg = await s.open("pkp","d", wait_ms=9000)
        print(json.dumps(await pg.evaluate("""() => {
          const sels = ['.pdp-color-swatch','[data-pk-sw]','.clx-pk__sw','.pdp-color-option-block [data-colour]','[data-colour]','.pdp-swatch'];
          const out={};
          for (const s of sels) out[s] = document.querySelectorAll(s).length;
          const one = document.querySelector('[data-pk-sw]') || document.querySelector('.pdp-color-swatch');
          out._sample = one ? one.outerHTML.slice(0,220) : null;
          out._avAttrs = [...document.querySelectorAll('[data-clx-av]')].length;
          return out; }""" ), indent=1))
asyncio.run(main())
