"""Scoped V6 presentation update; prices, variants and pricingLive gate preserved."""
from pathlib import Path
import hashlib, json
ROOT=Path(__file__).resolve().parent
def once(s,old,new):
    assert s.count(old)==1,(old[:80],s.count(old))
    return s.replace(old,new,1)
def save(name,s):
    p=ROOT/'after'/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding='utf-8',newline='\n')
js=(ROOT/'before/assets/us-v6-offer.js').read_text(encoding='utf-8')
js=once(js,"badge: 'RECOMMENDED'","badge: 'Most Popular'")
js=once(js,"badge: 'BEST VALUE'","badge: 'Best Value'")
js=once(js,"html += detailRow(t.paid + ' UltraSculpt leggings pairs', 'Mix your favourite colours and choose your fit.');", "html += '<span class=\"usv6-included\"><span class=\"usv6-circle-check\" aria-hidden=\"true\">&#10003;</span><strong>' + t.paid + ' UltraSculpt leggings</strong></span>';")
js=once(js,"'<small>' + t.paid + ' paid</small></span>' +", "'</span>' +")
js=once(js,"'<small>' + (i + 1) + ' FREE</small></span>' +", "'</span>' +")
js=once(js,"'<small>' + esc(t.detail) + '</small></span>' +", "'</span>' +")
start=js.index('    if (state.busy) {',js.index('  function renderBuy()'))
end=js.index('    btn.disabled = state.busy;',start)
js=js[:start]+'''    btn.innerHTML = state.busy ? 'ADDING…' : '<span>Add To Cart</span><span class="usv6-price-pill">' + t.totalLabel + '</span><span class="usv6-arrow" aria-hidden="true">&rarr;</span>';
    $('usv6-sale-price').textContent=t.totalLabel;
    $('usv6-sale-badge').textContent=(state.tier+1)+' FREE '+(state.tier===0?'pair':'gifts');
'''+js[end:]
# Keep the same business-day delay and cutoff used by the host theme.
insert='''  function updateDelivery() {
    var el=$('usv6-delivery');if(!el)return;
    var d=new Date();var days=Number(el.dataset.days)||4;
    if(d.getHours()>=(Number(el.dataset.cutoff)||14))days++;
    for(var added=0;added<days;){d.setDate(d.getDate()+1);if(d.getDay()!==0&&d.getDay()!==6)added++;}
    $('usv6-delivery-date').textContent=d.toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'});
  }
  updateDelivery();setInterval(updateDelivery,10*60*1000);

'''
js=once(js,'  function renderBuy() {',insert+'  function renderBuy() {')
# The checkout implementation and its hard gate are deliberately byte-preserved.
original=(ROOT/'before/assets/us-v6-offer.js').read_text(encoding='utf-8')
assert js[js.index('  function addToBag() {'):]==original[original.index('  function addToBag() {'):]
save('assets/us-v6-offer.js',js)
s=(ROOT/'before/snippets/us-v6-offer.liquid').read_text(encoding='utf-8')
start=s.index('  <div class="usv6-step">');end=s.index('\n\n  <div class="usv6-offers"',start)
s=s[:start]+'''  <div class="usv6-sale">
    <h2 id="usv6-offer-heading">Fall Sale</h2>
    <strong id="usv6-sale-price">$159</strong>
    <span id="usv6-sale-badge">2 FREE gifts</span>
  </div>'''+s[end:]
s=once(s,'  <div class="usv6-buy">','''  <div class="usv6-buy">
    <p class="usv6-delivery" id="usv6-delivery" data-days="{{ section.settings.sq_ship_free_days | default: 4 }}" data-cutoff="{{ section.settings.sq_ship_cutoff_hour | default: 14 }}"><span class="usv6-delivery-dot" aria-hidden="true"></span><span>Order today for delivery by <b id="usv6-delivery-date"></b></span></p>''')
save('snippets/us-v6-offer.liquid',s)
css=(ROOT/'before/assets/us-v6-offer.css').read_text(encoding='utf-8')
css+='\n'+(ROOT/'presentation.css').read_text(encoding='utf-8')
save('assets/us-v6-offer.css',css)
manifest={p.relative_to(ROOT/'after').as_posix():hashlib.md5(p.read_bytes()).hexdigest() for p in (ROOT/'after').rglob('*') if p.is_file()}
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Built V6 presentation update; checkout implementation unchanged.')
