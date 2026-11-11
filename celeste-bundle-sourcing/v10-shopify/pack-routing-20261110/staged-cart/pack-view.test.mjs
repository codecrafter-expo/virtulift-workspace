import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {packVisualRows, packVisualCount, PACK_PRODUCTS} from './pack-view.mjs';
import {resolveSupplierPack} from '../staged/resolve-supplier-pack.mjs';

const totals = {2:6495,4:11495,6:15995};
function pack(count=6, quantity=1) {
  const productId = Object.keys(PACK_PRODUCTS).find(id=>PACK_PRODUCTS[id]===count);
  return {product_id:Number(productId),id:999,variant_id:999,key:'real-pack-key',quantity,
    original_price:totals[count],final_price:totals[count],final_line_price:totals[count]*quantity,
    product_title:'UltraSculpt V10 Fixed Pack',options_with_values:[{name:'Size',value:'Medium'}],
    properties:{_clx_pack_attempt:'attempt-12345',_clx_pack_view:JSON.stringify({v:1,size:'Medium',length:'',
      pairs:Array.from({length:count},(_,i)=>({colour:i%2?'Navy':'Black',image:'https://cdn.shopify.com/s/files/1/leggings.png',imageColour:i%2?'Carbon':'Black'}))})}};
}
const read = item=>({item,qty:item.quantity,effective:item.final_line_price,compare:item.original_price*item.quantity});

for(const count of [2,4,6]) test(`${count}-pair parent remains one real item and paints ${count} paid/free rows`,()=>{
  const item=pack(count),before=JSON.stringify(item),rows=packVisualRows(item,read);
  assert.equal(rows.length,count);
  assert.equal(rows.filter(r=>r.free).length,count/2);
  assert.equal(rows.reduce((s,r)=>s+r.effective,0),item.final_line_price);
  assert.equal(packVisualCount(rows),count);
  assert.ok(rows.every(r=>r.packKey===item.key && r.item.key===item.key));
  assert.equal(JSON.stringify(item),before);
  assert.ok(rows.every(r=>!Object.keys(r.item.properties).some(k=>k.startsWith('_sb_')||k.startsWith('_clx_v10_'))));
});
test('four-pack rounding is $57.48 plus $57.47, with two included rows',()=>{
  assert.deepEqual(packVisualRows(pack(4),read).map(r=>r.effective),[5748,0,5747,0]);
});
test('quantity two shows 12 garments but still shares one parent key',()=>{
  const rows=packVisualRows(pack(6,2),read);
  assert.equal(rows.length,12);assert.equal(packVisualCount(rows),12);
  assert.equal(rows.reduce((s,r)=>s+r.effective,0),31990);
  assert.deepEqual([...new Set(rows.map(r=>r.packKey))],['real-pack-key']);
});
test('legacy and unrelated products stay on the existing renderer path',()=>{
  const item=pack();item.product_id=8057659490355;
  assert.deepEqual(packVisualRows(item,read),[read(item)]);
});
test('malformed or mismatched contents do not fabricate extra visual rows',()=>{
  for(const raw of ['invalid','{}',JSON.stringify({v:1,size:'Medium',pairs:[]})]) {
    const item=pack();item.properties._clx_pack_view=raw;
    assert.deepEqual(packVisualRows(item,read),[read(item)]);
  }
});
test('unsafe image URLs and mismatched sizes do not render as valid pack contents',()=>{
  for(const field of ['url','size']) {
    const item=pack(),view=JSON.parse(item.properties._clx_pack_view);
    if(field==='url')view.pairs[0].image='javascript:alert(1)';else view.size='Small';
    item.properties._clx_pack_view=JSON.stringify(view);
    assert.deepEqual(packVisualRows(item,read),[read(item)]);
  }
});

async function render(script,cart) {
  const nodes=new Map(),calls=[];
  const node=()=>({textContent:'',innerHTML:'',hidden:false,attrs:{},events:{},classList:{add(){},remove(){},contains(){return false;},toggle(){}},
    addEventListener(n,fn){this.events[n]=fn;},setAttribute(n,v){this.attrs[n]=v;},removeAttribute(n){delete this.attrs[n];},hasAttribute(){return false;},querySelectorAll(){return [];}});
  const root=node();root.querySelector=s=>{if(!nodes.has(s))nodes.set(s,node());return nodes.get(s);};
  root.querySelector('[data-sb-cart-config]').textContent=JSON.stringify({pricingMode:'cart',strings:{},upsell:{enabled:false}});
  const doc={querySelector:s=>s==='[data-sb-cart]'?root:null,addEventListener(){},dispatchEvent(){},documentElement:{style:{}},activeElement:null};
  const fetch=async(url,options)=>{calls.push({url,options});return{ok:true,json:async()=>cart};};
  const window={Shopify:{routes:{root:'/'}},location:{},setTimeout};
  const context={window,Shopify:window.Shopify,document:doc,URL,fetch,CustomEvent:class{},sessionStorage:{getItem(){return null;}},requestAnimationFrame:fn=>fn(),setTimeout};
  vm.runInNewContext(script,context);
  await new Promise(resolve=>setImmediate(resolve));await new Promise(resolve=>setImmediate(resolve));
  return {nodes,calls};
}
const here=new URL('.',import.meta.url);
const current=fs.readFileSync(new URL('../live-cart-reference/admin-assets/sb-cart.js',here),'utf8');
const staged=fs.readFileSync(new URL('build/assets/sb-cart.js',here),'utf8');
const liveCapture=JSON.parse(fs.readFileSync(new URL('../live-cart-reference/live-inspection.json',here),'utf8'));
test('all 56 actual resolver routes retain exact size/colour/images through persisted view metadata',()=>{
  const configPath=new URL('../staged-ui/config.disabled.json',here);
  const original=fs.readFileSync(configPath,'utf8'),config=JSON.parse(original);
  assert.equal(config.catalog.enabled,false);
  assert.equal(config.catalog.rows.length,56);
  const mapping=JSON.parse(fs.readFileSync(new URL('../mapping.json',here),'utf8'));
  const shopify=JSON.parse(fs.readFileSync(new URL('../shopify/readback.json',here),'utf8'));
  const savedVariants=Object.values(shopify.data).flatMap(p=>p.variants.nodes);
  const catalog=structuredClone(config.catalog);catalog.enabled=true;
  for(const row of catalog.rows){
    row.mappedToAutoDS=true;
    row.shopify.available=true;
    row.shopify.discountIsolationVerified=true;
    const resolved=resolveSupplierPack({presetId:row.presetId,tier:row.tier,colours:row.storeColours,
      supplierSize:row.supplier.size,supplierLength:row.supplier.length,currency:'USD',attemptId:'offline-test-12345'},catalog);
    assert.equal(resolved.ok,true,row.shopify.sku);
    assert.equal(resolved.item.quantity,1);
    const source=mapping.rows.find(r=>r.SKU===row.shopify.sku);
    const variant=savedVariants.find(v=>v.sku===row.shopify.sku);
    assert.ok(source && variant);
    const price=Math.round(Number(variant.price)*100);
    const parent={...resolved.item,key:'pack:'+row.shopify.variantId,product_id:Number(row.shopify.productId),
      original_price:price,final_price:price,final_line_price:price,
      options_with_values:[{name:'Color',value:source.SupplierColor},{name:'Size',value:source.SupplierSize}],
      properties:JSON.parse(JSON.stringify(resolved.item.properties))};
    const views=packVisualRows(parent,read);
    assert.equal(views.length,row.garments,row.shopify.sku);
    assert.ok(views.every(r=>r.packView));
    assert.deepEqual(views.map(r=>r.item.options_with_values.find(o=>o.name==='Color').value),row.storeColours);
    assert.ok(views.every(r=>r.item.options_with_values.find(o=>o.name==='Size').value===source.SupplierSize));
    assert.deepEqual(views.map(r=>r.item.image),row.presentation.pairs.map(p=>p.image));
    assert.ok(views.every(r=>(r.item.options_with_values.find(o=>o.name==='Length')?.value||'')===row.presentation.length));
    assert.equal(views.reduce((sum,r)=>sum+r.effective,0),price);
    const repeated=packVisualRows({...parent,quantity:2,final_line_price:price*2},read);
    assert.equal(packVisualCount(repeated),row.garments*2);
    assert.equal(repeated.filter(r=>r.free).length,row.garments);
    assert.equal(repeated.reduce((sum,r)=>sum+r.effective,0),price*2);
    assert.deepEqual([...new Set(repeated.map(r=>r.packKey))],[parent.key]);
  }
  assert.equal(fs.readFileSync(configPath,'utf8'),original,'Test must never enable on-disk routing');
});
test('paid/free cent allocations match the actual live 2/4/6 cart capture',()=>{
  assert.equal(liveCapture.isolatedBotCart,true);
  for(const captured of liveCapture.tiers){
    const count=captured.tier*2;
    const existing=captured.items.slice().sort((a,b)=>Number(a.properties._clx_v10_slot)-Number(b.properties._clx_v10_slot));
    const presented=packVisualRows(pack(count),read);
    assert.deepEqual(presented.map(r=>r.effective),existing.map(i=>i.final_line_price));
    assert.equal(presented.reduce((sum,r)=>sum+r.effective,0),captured.cart.total_price);
  }
});
function components(parent) {
  const view=JSON.parse(parent.properties._clx_pack_view),count=view.pairs.length,tier=count/2;
  return packVisualRows(parent,read).map((r,i)=>({...parent,product_id:8057659490355,key:'component-'+i,
    quantity:1,product_title:'UltraSculpt Leggings',image:r.item.image,options_with_values:r.item.options_with_values,
    original_price:6495,final_price:r.effective,final_line_price:r.effective,
    properties:{_clx_v10_bundle:'legacy-set',_clx_v10_tier:String(tier),_clx_v10_slot:String(i),_sb_set:'legacy-set',_sb_pair:String(i+1),_sb_name:'UltraSculpt Leggings',_sb_cmp:'6495'}}));
}
for(const count of [2,4,6])test(`live markup parity for ${count} rows except real pack removal key`,async()=>{
  const parent=pack(count),total=totals[count];
  const old=await render(current,{currency:'USD',items:components(parent),item_count:count,total_price:total});
  const now=await render(staged,{currency:'USD',items:[parent],item_count:1,total_price:total});
  const clean=html=>html.replace(/data-sb-remove(?:-set)?="[^"]*"/g,'data-removal="parent"');
  assert.equal(clean(now.nodes.get('[data-sb-lines]').innerHTML),clean(old.nodes.get('[data-sb-lines]').innerHTML));
  for(const selector of ['[data-sb-cart-title]','[data-sb-total]','[data-sb-go]','[data-sb-saved]','[data-sb-ship]'])
    assert.equal(now.nodes.get(selector).textContent,old.nodes.get(selector).textContent);
  assert.equal(now.calls.filter(c=>c.options?.method==='POST').length,0);
});
test('Remove bundle on a visual child removes only the real pack line',async()=>{
  const parent=pack(),cart={currency:'USD',items:[parent],item_count:1,total_price:15995};
  const now=await render(staged,cart);
  const target={closest:s=>s==='[data-sb-remove]'?{getAttribute:()=>parent.key}:null};
  now.nodes.get('[data-sb-lines]').events.click({target});
  await new Promise(resolve=>setImmediate(resolve));
  const writes=now.calls.filter(c=>c.options?.method==='POST');
  assert.equal(writes.length,1);assert.equal(writes[0].url,'/cart/change.js');
  assert.deepEqual(JSON.parse(writes[0].options.body),{id:'real-pack-key',quantity:0});
});
test('checkout still navigates using actual Shopify cart, without expansion requests',async()=>{
  assert.ok(staged.includes("window.location.href = CFG.checkoutUrl || '/checkout';"));
  assert.ok(!staged.includes('cartTransform'));
});
