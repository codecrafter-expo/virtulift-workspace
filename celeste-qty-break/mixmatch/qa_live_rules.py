"""Real Shopify cart rule regressions in disposable bot-labelled sessions."""
import asyncio,json,uuid
import celeste_qa_ua  # noqa: F401
from playwright.async_api import async_playwright
from qa import ROOT
BASE='https://celestelamour.com'
UA='Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
# L moved with the 2026-10-12 handover: the old working copy (8007036370995) is retired to
# DRAFT, so its variants can no longer be added to a cart. This is the same option set
# (Black / 7/8 Length / M, $49.95) on the isolated product 8009188376627.
L,T,S=45042570854451,44383195856947,44383190188083
def item(id,q=1,group='a',tier=3):
    return {'id':id,'quantity':q,**({'properties':{'_clx_mixmatch':'qa-'+group,'_clx_tier':str(tier)}} if group else {})}
CASES=[
 ('mixed-five',[item(L,3,tier=5),item(T,2,tier=5)],14985,None),
 ('two-no-offer',[item(T),item(S)],5990,None),
 ('four-one-free',[item(L,2),item(T),item(S)],12985,None),
 ('two-separate-bundles',[item(L),item(T),item(S),item(L,group='b'),item(T,group='b'),item(S,group='b')],15980,None),
 ('groups-cannot-pool',[item(L,2),item(T,group='b')],12985,None),
 ('unrelated-original-offer',[item(L),item(T),item(S),item(44977043898419,3,None)],17980,None),
 ('mixed-three-fallsale',[item(L),item(T),item(S)],6392,'FALLSALE'),
]
async def main():
    results=[]
    async with async_playwright() as p:
        for name,items,expected,code in CASES:
            req=await p.request.new_context(base_url=BASE,user_agent=UA)
            try:
                r=await req.post('/cart/add.js',data={'items':items});assert r.ok,(r.status,await r.text())
                if code:
                    r=await req.post('/cart/update.js',data={'discount':code});assert r.ok
                cart=await (await req.get('/cart.js')).json()
                assert cart['total_price']==expected,(name,cart['total_price'],expected)
                result={'case':name,'expectedCents':expected,'actualCents':cart['total_price'],'discounts':list({d['title'] for i in cart['items'] for d in i['discounts']})}
                if name=='mixed-five':
                    # Remove the three leggings: two tops cannot retain free units.
                    line=next(i for i in cart['items'] if i['variant_id']==L)
                    r=await req.post('/cart/change.js',data={'id':line['key'],'quantity':0});assert r.ok
                    reduced=await r.json();assert reduced['total_price']==5990,reduced['total_price']
                    result['removalBelowThresholdCents']=reduced['total_price']
                results.append(result);print(json.dumps(result),flush=True)
                (ROOT/'qa/live-rules.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
            finally:
                await req.post('/cart/clear.js',data={});await req.dispose()
if __name__=='__main__':asyncio.run(main())
