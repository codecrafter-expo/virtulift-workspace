import asyncio, harness as H
async def main():
    async with H.session() as s:
        pg = await s.open("us", "m")
        print(await pg.evaluate("() => [navigator.userAgent.includes('CelesteQAbot'), Shopify.theme.id, !!document.querySelector('.clx-pk')]"))
asyncio.run(main())
