(() => {
  'use strict';
  const root = document.querySelector('#packs-v2');
  const catalog = window.CelestePacksV2;
  if (!root || !catalog) return;
  const $ = s => root.querySelector(s);
  const money = n => new Intl.NumberFormat('en-US', {style: 'currency', currency: 'USD'}).format(n);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const shortSize = s => ({'Small-Medium':'S–M','Large-X-Large':'L–XL','X-Large':'XL','XX-Large':'2XL','XXX-Large':'3XL','3X-Large':'3XL','Small':'S','Medium':'M','Large':'L'}[s] || s);
  let tier = catalog.find(t => t.count === 6), pack = tier.packs[0], size = 'X-Large';
  if (!pack.sizes[size]) size = Object.keys(pack.sizes)[0];
  const shades = {'black':'#232323','navy':'#26334b','navy blue':'#26334b','gray':'#969696','grey':'#969696','dark gray':'#55575b','dark grey':'#55575b','light grey':'#bdbdbd','light gray':'#bdbdbd','white':'#eae7df','ivory':'#e6dec9','cream':'#eee1cb','brown':'#644b3c','coffee':'#5c4035','cassis':'#5a303c','burgundy':'#722b3b','wine':'#722b3b','winered':'#722b3b','army green':'#606643','armgreen':'#606643','green':'#477557','dark green':'#345b42','light green':'#a7b496','mint':'#b2d3c2','teal':'#367c7c','red':'#b53f3b','blue':'#5682b3','royal blue':'#305cb1','sky blue':'#9bc9dc','pink':'#e7afbe','purple':'#795a96','camel':'#bd9168','khaki':'#b8aa83','orange':'#db8142','yellow':'#e4c460','rose':'#d77994','rosy brown':'#ad7777','sapphire':'#244bb2'};
  function garment(color) {
    const fill = shades[color.toLowerCase()] || '#aaa3a0';
    return `<div class="garment"><svg viewBox="0 0 80 120" role="img" aria-label="${esc(color)} color illustration"><path d="M18 4H62L69 112L48 116L40 45L32 116L11 112Z" fill="${fill}"/><path d="M18 14H62M40 15V45" stroke="#ffffff55" fill="none"/></svg><p>${esc(color)}<small>${esc(shortSize(size))}</small></p></div>`;
  }
  function label(p, index) { return new Set(p.colors).size === 1 ? 'All ' + p.colors[0] : index === 0 ? 'Signature Mix' : p.colors.slice(0, 2).join(' + ') + (p.colors.length > 2 ? ' +' + (p.colors.length - 2) : ''); }
  function render() {
    if (!pack.sizes[size]) size = tier.sizeOrder.find(s => pack.sizes[s]);
    $('.style-value').textContent = tier.pockets ? 'High Rise · Pockets' : 'High Rise · Plain Sides';
    $('.selected-size').textContent = shortSize(size);
    $('.sizes').innerHTML = tier.sizeOrder.filter(s => pack.sizes[s]).map(s => `<button type="button" data-size="${esc(s)}" class="${s === size ? 'active' : ''}" aria-pressed="${s === size}">${esc(shortSize(s))}</button>`).join('');
    $('.quantity-title span').textContent = tier.count;
    $('.tiers').innerHTML = [...catalog].reverse().map(t => `<button type="button" data-tier="${t.count}" class="tier ${t === tier ? 'active' : ''}" aria-pressed="${t === tier}">${t.count === 6 ? '<span class="badge">BEST VALUE</span>' : ''}<strong>${t.count}-Pack</strong><small>${money(t.price / t.count)}/pair</small></button>`).join('');
    $('.color-name').textContent = label(pack, tier.packs.indexOf(pack));
    $('.presets').innerHTML = tier.packs.slice(0, 3).map((p, i) => `<button type="button" data-pack="${i}" aria-pressed="${p === pack}" class="${p === pack ? 'active' : ''}">${esc(label(p, i))}</button>`).join('') + `<button type="button" data-colors>All ${tier.packs.length} Packs</button>`;
    $('.bundle-count').textContent = `${tier.count} / ${tier.count}`;
    $('.bundle-grid').innerHTML = pack.colors.map(garment).join('');
    $('.unit-price').textContent = money(tier.price / tier.count) + '/legging';
    $('.total-price').textContent = money(tier.price);
    $('.shipping-note').textContent = tier.price >= 75 ? 'Qualifies for free standard shipping' : 'Free standard shipping on orders over $75';
    $('.product-details').textContent = `${tier.count} high-rise leggings. Colors: ${pack.label}. ${tier.pockets ? 'Pocket style.' : 'Plain-sided style without pockets.'} Every pair is supplied in the same size.`;
    $('.fit-details').textContent = `Available labels for this pack: ${tier.sizeOrder.map(shortSize).join(', ')}. Sizes vary by pack; choose from the options above. No separate inseam option is offered.`;
    $('.care-details').textContent = tier.fabric + '. ' + tier.care + '. Follow the garment care label.';
    $('.size-help').textContent = `${tier.count}-pack sizes: ${tier.sizeOrder.map(shortSize).join(', ')}. Available combinations depend on the selected colors. A measurement chart has not yet been verified for this collection.`;
    $('.selection-feedback').textContent = '';
    renderGallery();
    document.querySelectorAll('.style-card').forEach(el => {el.classList.toggle('active', Number(el.dataset.tier) === tier.count); el.setAttribute('aria-pressed', Number(el.dataset.tier) === tier.count);});
    root.dataset.selectedAsin = pack.sizes[size];
    root.dataset.selectedPack = tier.count;
    root.dataset.selectedSize = size;
  }
  function renderGallery() {
    const gallery = $('.gallery');
    const key = pack.images.join('|');
    if (gallery.dataset.key === key) return;
    gallery.dataset.key = key;
    gallery.innerHTML = pack.images.map((url, i) => `<img src="${esc(url)}" alt="${esc(pack.label)} ${tier.count}-pack — photo ${i + 1}" ${i ? 'loading="lazy"' : 'fetchpriority="high"'}>`).join('');
    gallery.scrollLeft = 0;
    $('.photo-count').textContent = `1 / ${pack.images.length}`;
    $('.story-image').src = pack.images[0];
  }
  function selectTier(count) {
    tier = catalog.find(t => t.count === count);
    pack = tier.packs[0];
    render();
  }
  function openColors() {
    $('.color-options').innerHTML = tier.packs.map((p, i) => `<button type="button" data-pack="${i}" class="color-option ${p === pack ? 'active' : ''}" aria-pressed="${p === pack}"><img loading="lazy" src="${esc(p.images[0])}" alt="${esc(p.label)}"><span>${esc(p.label)}</span><small>${Object.keys(p.sizes).map(shortSize).join(' · ')}</small></button>`).join('');
    $('.colors-dialog').showModal();
  }
  $('.style-rail').innerHTML = [...catalog].reverse().map(t => `<button type="button" class="style-card" data-tier="${t.count}"><img src="${esc(t.packs[0].images[0])}" alt="${t.count}-pack"><strong>${t.count}-Pack</strong><small>${t.pockets ? 'With pockets' : 'Plain-sided essentials'}</small></button>`).join('');
  $('.compare-rail').innerHTML = [...catalog].reverse().map(t => `<button type="button" class="compare-card" data-tier="${t.count}"><img loading="lazy" src="${esc(t.packs[0].images[0])}" alt="${t.count}-pack"><h3>${t.count}-Pack</h3><strong>${money(t.price)}</strong><p>${money(t.price / t.count)} per pair</p><p>${t.pockets ? 'Side pockets' : 'Plain sides, no pockets'}</p><p>${t.fabric}</p><p>${t.sizeOrder.map(shortSize).join(' · ')}</p></button>`).join('');
  root.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.tier) selectTier(Number(b.dataset.tier));
    if (b.dataset.size) {size = b.dataset.size; render();}
    if (b.hasAttribute('data-pack')) {pack = tier.packs[Number(b.dataset.pack)]; render(); $('.colors-dialog').close();}
    if (b.hasAttribute('data-colors')) openColors();
    if (b.hasAttribute('data-close')) b.closest('dialog').close();
    if (b.hasAttribute('data-size-guide')) $('.size-dialog').showModal();
    if (b.hasAttribute('data-prev') || b.hasAttribute('data-next')) $('.gallery').scrollBy({left: $('.gallery').clientWidth * (b.hasAttribute('data-next') ? 1 : -1), behavior: 'smooth'});
    if (b.hasAttribute('data-preview')) $('.selection-feedback').textContent = `${tier.count}-pack · ${pack.label} · ${shortSize(size)} · ${money(tier.price)}. Your selection is ready for review.`;
  });
  $('.gallery').addEventListener('scroll', () => {$('.photo-count').textContent = `${Math.round($('.gallery').scrollLeft / $('.gallery').clientWidth) + 1} / ${pack.images.length}`;}, {passive: true});
  const menuButton = document.querySelector('[data-menu]');
  menuButton.addEventListener('click', () => {const menu = document.querySelector('.menu'); menu.hidden = !menu.hidden; menuButton.setAttribute('aria-expanded', !menu.hidden);});
  render();
})();
