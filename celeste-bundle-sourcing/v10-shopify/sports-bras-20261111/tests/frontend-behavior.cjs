/* Local simulation of real staged functions. No network, order, or Shopify writes. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..'), source=fs.readFileSync(path.join(base,'after/assets/sb-cart.js'),'utf8');
const marker='  /* -------------------------------------------------------------- wiring */';
const clone=x=>JSON.parse(JSON.stringify(x));
const BRA=7983587131443,LEG=8057659490355;
function node(){return {textContent:'',innerHTML:'',disabled:false,hidden:false,attrs:{},style:{},classList:{toggle(){},add(){},remove(){}},setAttribute(k,v){this.attrs[k]=v},removeAttribute(k){delete this.attrs[k]},hasAttribute(){return false},querySelector(){return null}}}
function leggings(color='Black'){return [{key:'leg1',id:501,variant_id:501,product_id:LEG,product_title:'Leggings',quantity:1,original_price:6495,final_price:6495,options_with_values:[{name:'Color',value:color},{name:'Size',value:'M'}],properties:{_sb_set:'legs',_sb_pair:'1',_clx_v10_bundle:'legs',_clx_v10_tier:'1'}}]}
function cartOf(items){return {items:clone(items),item_count:items.reduce((n,i)=>n+i.quantity,0),total_price:items.reduce((n,i)=>n+i.quantity*i.final_price,0)}}
function packs(){return [['warm',['Brown','Pink','White']],['cool',['Black','White','Blue']]].map(([id,colors],index)=>({id,label:colors.join(' / '),colors,image:'/fixture/'+id+'.jpg',variants:['S','M','L','XL'].map((size,i)=>({id:100+index*10+i,size,available:true}))}))}
function harness(items=leggings()){
 const catalog=packs(),cfg={pricingMode:'cart',moneyFormat:'${{amount}}',upsell:{enabled:true,variants:[{id:999,color:'Black',size:'M',available:true}],title:'Legacy tank',braPack:{enabled:true,productId:BRA,title:'UltraSculpt™ Sports Bras',price:3995,compare:6999,packs:catalog}}};
 const els={},root={querySelector(s){return s==='[data-sb-cart-config]'?{textContent:JSON.stringify(cfg)}:(els[s]??=node())},hasAttribute(){return false}};
 let server=cartOf(items), mode='valid',getFails=false,removeFails=false;
 const requests=[],res=(d,ok=true)=>Promise.resolve({ok,json:()=>Promise.resolve(clone(d))});
 const context={console,window:{},document:{querySelector:()=>root,dispatchEvent(){}},CustomEvent:function(){},fetch(url,opts={}){const body=opts.body?JSON.parse(opts.body):null;requests.push({url,body});
  if(url==='/cart/add.js'){
   if(mode==='fail-before')return res({description:'Sold out'},false);
   for(const i of body.items){server.items.push({key:'bra-'+i.properties._clx_bra_attempt,id:i.id,variant_id:i.id,product_id:BRA,product_title:'UltraSculpt™ Sports Bras',quantity:i.quantity,original_price:3995,final_price:mode==='mispriced'?4995:3995,properties:i.properties,options_with_values:[]})}
   server=cartOf(server.items);return res({items:body.items},mode!=='error-after');
  }
  if(url==='/cart.js'){if(getFails)return Promise.reject(Error('network'));return res(server)}
  if(url==='/cart/update.js'){if(removeFails)return res({},false);server=cartOf(server.items.filter(i=>!(i.key in body.updates)));return res(server)}
  if(url==='/cart/change.js'){server=cartOf(server.items.filter(i=>i.key!==body.id));return res(server)}
  throw Error('Unexpected request '+url)
 }};
 const expose=`window.test={pickBraPack,pickUpsell,braPackHtml,braRowsHtml,braRecommendation,braInfo,validBraAttempt,rollbackBraPack,addBraPack,guardBraCheckout,verifyPendingBra,paint,refresh,read,ordered,totals,lineHtml,change,bra:BRA,
 setCart(c){cart=c;CART_NOW=c;rowsNow=ordered(c.items.map(read))},rows(){return rowsNow},setSize(s){braSize=s},setPack(s){braPackId=s},state(){return {busy,braPending,braCheckoutBlocked}},};})();`;
 vm.runInNewContext(source.slice(0,source.indexOf(marker))+expose,context);
 const api=context.window.test;api.setCart(clone(server));
 return {api,els,requests,btn:node(),server:()=>clone(server),mode:x=>mode=x,getFails:x=>getFails=x,removeFails:x=>removeFails=x,setServer:x=>{server=cartOf(x)},ready(){api.pickBraPack(api.rows());api.setSize('M')}};
}
const tests=[];
async function test(name,fn){try{await fn();tests.push({name,status:'passed'})}catch(e){tests.push({name,status:'failed',error:e.stack})}}
(async()=>{
 await test('exact existing supplier pack matches first legging; size is not copied',()=>{const h=harness(),s=h.api.pickUpsell(h.api.rows());assert(s.braPack);assert.equal(s.pack.id,'cool');assert.deepEqual([...s.pack.colors],['Black','White','Blue']);assert.equal(s.size,'');assert.equal(s.variant,null)});
 await test('unmatched colour falls back to first verified pack, no invented combinations',()=>{const h=harness(leggings('Carbon')),s=h.api.pickBraPack(h.api.rows());assert.equal(s.pack.id,'warm');assert.deepEqual([...s.pack.colors],['Brown','Pink','White'])});
 await test('unavailable pack and size cannot be selected',()=>{const h=harness();h.api.bra.packs[1].variants.forEach(v=>v.available=false);assert.equal(h.api.pickBraPack(h.api.rows()).pack.id,'warm');h.api.bra.packs[0].variants[1].available=false;h.api.setSize('M');assert.equal(h.api.pickBraPack(h.api.rows()).variant,null)});
 await test('fixed pack choice persists through repaint and valid size stays selected',()=>{const h=harness();h.ready();h.api.setPack('warm');const s=h.api.pickBraPack(h.api.rows());assert.equal(s.pack.id,'warm');assert.equal(s.variant.size,'M')});
 await test('CTA and merchandising use correct title, count, badge and stacked price',()=>{const h=harness(),html=h.api.braPackHtml(h.api.pickBraPack(h.api.rows()));assert(html.includes('>+ Add</button>'));assert(html.includes('BUY 1, GET 2 FREE'));assert(html.includes('Black Friday'));assert(!html.includes('🔥'));assert(html.indexOf('<s>$69.99</s>')<html.indexOf('<strong>$39.95</strong>'));assert(html.includes('data-sb-bra-chart'));assert(html.includes('3 bras included'))});
 await test('supplier cup chart is exact across boundary sizes and rejects unlisted combinations',()=>{const h=harness();for(const [band,cup,size] of [[30,'DD','S'],[32,'D','S'],[32,'DD','M'],[36,'A','M'],[36,'B','L'],[38,'C','L'],[38,'D','XL'],[42,'A','XL']])assert.equal(h.api.braRecommendation(band,cup).size,size);assert.equal(h.api.braRecommendation(42,'DD'),null);assert.equal(h.api.braRecommendation(30,'A'),null)});
 await test('Add needs explicit sports bra size and makes no request when blank',async()=>{const h=harness();await h.api.addBraPack(h.btn);assert.equal(h.requests.length,0)});
 await test('Add submits one actual supplier variant quantity one and verifies exact server price',async()=>{const h=harness();h.ready();await h.api.addBraPack(h.btn);const add=h.requests.find(r=>r.url==='/cart/add.js');assert.equal(add.body.items.length,1);assert.equal(add.body.items[0].quantity,1);assert.equal(add.body.items[0].id,111);assert.equal(h.server().items.length,2);assert.equal(h.api.state().braCheckoutBlocked,false);assert.equal(h.api.pickUpsell(h.api.rows()),null)});
 await test('one backend pack renders three visible colour rows with 1 paid and 2 zero; value counted once',async()=>{const h=harness();h.ready();await h.api.addBraPack(h.btn);const row=h.api.rows().find(r=>r.item.product_id===BRA),html=h.api.lineHtml(row);assert.equal((html.match(/<article/g)||[]).length,3);assert.equal((html.match(/>\$0.00</g)||[]).length,2);assert.equal((html.match(/>\$39.95</g)||[]).length,1);assert.equal((html.match(/>\$69.99</g)||[]).length,1);assert(html.includes('Black · Size M'));assert(html.includes('White · Size M'));assert(html.includes('Blue · Size M'));assert.equal(row.compare,6999);assert.equal(h.els['[data-sb-cart-title]'].textContent,'Your bag (4)');assert.equal(h.els['[data-sb-total]'].textContent,'$104.90');assert.equal(h.els['[data-sb-go]'].textContent,'Checkout · $104.90')});
 for(const mode of ['mispriced','error-after','fail-before'])await test(mode+' rolls back only own pack and keeps existing leggings',async()=>{const h=harness();h.ready();h.mode(mode);await h.api.addBraPack(h.btn);assert.deepEqual(h.server().items,leggings());assert.equal(h.api.state().braCheckoutBlocked,false);assert.match(h.els['[data-sb-cart-err]'].textContent,/No bras from this attempt were kept/);const removal=h.requests.find(r=>r.url==='/cart/update.js');if(removal)assert(!Object.keys(removal.body.updates).includes('leg1'))});
 await test('failed rollback blocks checkout across stale paint until fresh absence confirmed',async()=>{const h=harness();h.ready();h.mode('mispriced');h.removeFails(true);await h.api.addBraPack(h.btn);assert(h.api.state().braCheckoutBlocked);h.api.paint();assert(h.api.state().braCheckoutBlocked);h.setServer(leggings());await h.api.refresh();assert.equal(h.api.state().braCheckoutBlocked,false)});
 await test('network uncertainty blocks checkout; fresh verified pack unblocks',async()=>{const h=harness();h.ready();h.getFails(true);await h.api.addBraPack(h.btn);assert(h.api.state().braCheckoutBlocked);h.api.paint();assert(h.api.state().braCheckoutBlocked);h.getFails(false);await h.api.refresh();assert.equal(h.api.state().braCheckoutBlocked,false)});
 await test('unknown variant ID cannot impersonate a configured supplier pack',()=>{const h=harness();assert.equal(h.api.braInfo({product_id:BRA,variant_id:9999}),null);assert.equal(h.api.validBraAttempt(cartOf([]),'missing',111),false)});
 await test('all virtual Remove bundle controls target the same backend line',async()=>{const h=harness();h.ready();await h.api.addBraPack(h.btn);const row=h.api.rows().find(r=>r.item.product_id===BRA),html=h.api.lineHtml(row);assert.equal((html.match(new RegExp('data-sb-remove="'+row.item.key+'"','g'))||[]).length,3);h.api.change(row.item.key,0);for(let i=0;i<10;i++)await new Promise(r=>setImmediate(r));assert.equal(h.server().items.length,1)});
 await test('non-V10 cart retains legacy upsell and no bra card',()=>{const items=leggings();items[0].product_id=8021469331507;const h=harness(items);assert.equal(h.api.pickBraPack(h.api.rows()),null);assert.equal(h.api.pickUpsell(h.api.rows()).id,999)});
 const result={scope:'Local Node VM simulation; not Shopify pricing proof',passed:tests.filter(t=>t.status==='passed').length,failed:tests.filter(t=>t.status==='failed').length,tests};fs.writeFileSync(path.join(__dirname,'frontend-behavior-results.json'),JSON.stringify(result,null,2)+'\n');console.log(result.passed+' passed, '+result.failed+' failed');for(const t of tests.filter(t=>t.status==='failed'))console.error(t.name+'\n'+t.error);process.exitCode=result.failed?1:0;
})();
