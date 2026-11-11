import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {resolveSupplierPack} from '../staged/resolve-supplier-pack.mjs';
const source=fs.readFileSync(new URL('./clx-v10-pack-cart.js',import.meta.url),'utf8');

function setup(tier,options={}) {
  const prices=[6495,11495,15995],colours=Array(tier*2).fill('Black'),requests=[],nodes=[];
  const variant={productId:'101',variantId:'102',handle:'synthetic-test-pack',sku:'TEST-PACK',available:true,ordinaryPack:true,discountIsolationVerified:true,currency:'USD',priceCents:prices[tier-1]};
  const row={presetId:'test-'+tier,label:'Test pack',tier,garments:tier*2,storeColours:colours,mappedToAutoDS:true,
    supplier:{name:'Amazon US',region:'US',size:'Large',length:'Supplier standard',quantity:1,childAsin:'B000000001',childVerified:true},
    shopify:variant,presentation:{v:1,size:'Large',length:'',pairs:colours.map(colour=>({colour,image:'https://cdn.shopify.com/test.png'}))}};
  const catalog={schemaVersion:1,enabled:true,rows:[row]};
  const selection={presetId:row.presetId,tier,colours,supplierSize:'Large',supplierLength:'Supplier standard',currency:'USD'};
  const cart={currency:'USD',items:[{key:'unrelated',variant_id:999,quantity:2,final_line_price:2000,properties:{unchanged:'yes'}}]};
  function el(){const attrs={};return {dataset:{},style:{},disabled:false,children:[],setAttribute(k,v){attrs[k]=v;},getAttribute(k){return attrs[k]??null;},removeAttribute(k){delete attrs[k];},insertAdjacentElement(p,n){nodes.push(n);},appendChild(n){this.children.push(n);}};}
  const button=el(),section={querySelector(q){return q==='[data-clx-atc]'?button:nodes.find(n=>'v10CartMessage' in n.dataset)||null;},querySelectorAll(){return [button];}};
  let dropped=0,opened=0,release;
  const hold=options.hold?new Promise(resolve=>release=resolve):null;
  const response=data=>({ok:true,json:async()=>structuredClone(data)});
  const call=async(url,init)=>{
    const body=init.body?JSON.parse(init.body):null;requests.push({url,body});
    if(url.endsWith('products/synthetic-test-pack.js'))return response({id:101,variants:[{id:102,available:!options.soldOut,sku:variant.sku,price:prices[tier-1]+(options.stalePrice?100:0)}]});
    if(url.endsWith('cart/add.js')){
      if(hold)await hold;
      assert.equal(body.items.length,1);assert.equal(body.items[0].quantity,1);
      const item=body.items[0];
      cart.items.push({...item,key:'new-attempt',variant_id:item.id,product_id:Number(variant.productId),sku:variant.sku,original_line_price:prices[tier-1],final_line_price:prices[tier-1]+(options.wrongPrice?100:0)});
      if(options.ambiguous)throw new Error('Response lost');
      return response({items:cart.items.slice(1)});
    }
    if(url.endsWith('cart/update.js')){
      if(options.failCleanup)throw new Error('Response lost');
      assert.deepEqual(body.updates,{'new-attempt':0});cart.items=cart.items.filter(i=>i.key!=='new-attempt');return response(cart);
    }
    if(url.endsWith('cart.js'))return response(cart);
    throw new Error('Unexpected request '+url);
  };
  const win={document:{createElement:el},Shopify:{routes:{root:'/en/'}},crypto:{randomUUID:()=> 'synthetic-12345678'},setTimeout:fn=>setImmediate(fn),CelesteV10PackResolver:{resolveSupplierPack},SBCart:{open(){opened++;}},location:{assign(){throw new Error('Unexpected navigation');}}};
  vm.runInNewContext(source,{window:win,console});
  const add=(overrides={})=>win.CelesteV10PackCart.add({section,selection,catalog,fetcher:{call,drop(){dropped++;}},...overrides});
  return {add,requests,cart,catalog,selection,button,get opened(){return opened;},get dropped(){return dropped;},release:()=>release()};
}
for(const tier of [1,2,3])test(`${tier*2} physical pairs add exactly one quantity-one pack`,async()=>{
  const t=setup(tier),r=await t.add();assert.equal(r.ok,true);assert.equal(t.cart.items.length,2);assert.equal(t.opened,1);assert.equal(t.dropped,1);
  const post=t.requests.find(r=>r.url.endsWith('cart/add.js'));
  assert.equal(post.body.items.length,1);assert.equal(post.body.items[0].quantity,1);
  assert.ok(!Object.keys(post.body.items[0].properties).some(k=>k.startsWith('_sb_')||k.startsWith('_clx_v10_')));
});
test('missing fit never sends a cart request',async()=>{
  const t=setup(2);t.selection.supplierSize='';const r=await t.add();assert.equal(r.ok,false);assert.equal(t.requests.length,0);
});
test('disabled catalog never sends a cart request',async()=>{
  const t=setup(2);t.catalog.enabled=false;const r=await t.add();assert.equal(r.ok,false);assert.equal(t.requests.length,0);
});
test('server sold-out variant never sends add request',async()=>{
  const t=setup(2,{soldOut:true}),r=await t.add();assert.equal(r.ok,false);assert.equal(t.requests.filter(r=>r.url.endsWith('cart/add.js')).length,0);assert.equal(t.cart.items.length,1);
});
test('server changed-price variant never sends add request',async()=>{
  const t=setup(2,{stalePrice:true}),r=await t.add();assert.equal(r.ok,false);assert.equal(t.requests.filter(r=>r.url.endsWith('cart/add.js')).length,0);
});
test('wrong server price removes only own pack',async()=>{
  const t=setup(3,{wrongPrice:true}),r=await t.add();assert.equal(r.ok,false);assert.equal(r.cleanupConfirmed,true);assert.equal(t.cart.items.length,1);assert.equal(t.cart.items[0].key,'unrelated');assert.equal(t.opened,0);
});
test('ambiguous add response reconciles and rolls back own line',async()=>{
  const t=setup(1,{ambiguous:true}),r=await t.add();assert.equal(r.ok,false);assert.equal(r.cleanupConfirmed,true);assert.equal(t.cart.items.length,1);
});
test('uncertain cleanup does not claim success',async()=>{
  const t=setup(1,{ambiguous:true,failCleanup:true}),r=await t.add();assert.equal(r.cleanupConfirmed,false);assert.equal(t.opened,0);assert.equal(t.button.disabled,false);
});
test('duplicate click sends one add request',async()=>{
  const t=setup(2,{hold:true}),first=t.add(),second=await t.add();assert.equal(second.busy,true);t.release();assert.equal((await first).ok,true);assert.equal(t.requests.filter(r=>r.url.endsWith('cart/add.js')).length,1);
});
