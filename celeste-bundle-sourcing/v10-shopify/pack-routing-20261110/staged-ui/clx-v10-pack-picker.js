/* Fixed supplier packs only. Keeps the existing V10 offer and photo layout. */
(function (win) {
  'use strict';
  const esc = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const controllers = new WeakMap();
  win.CelesteV10Presets = {
    getSelection(root) { return controllers.get(root)?.selection() || null; },
    mount({root, section, applyColours}) {
      const config = win.CelesteV10PackConfig || {catalog:{enabled:false,rows:[]},ui:{presets:[]}};
      const presets = config.ui?.presets || [], rows = config.catalog?.rows || [];
      const offer = root.querySelector('[data-v10-select-offer]');
      if (!offer || controllers.has(root)) return controllers.get(root);
      root.dataset.v10FixedPacks = '1';
      section = section || root.closest('.clx-v10') || root.parentElement;
      section.dataset.v10FixedPacks = '1';
      const host = document.createElement('section');
      host.className = 'v10-presets'; host.dataset.v10Presets = '';
      host.setAttribute('aria-label', 'Select Bundle');
      host.innerHTML = '<div class="v10-presets-heading"><h3>Select Bundle</h3></div><div class="v10-presets-grid" role="group" aria-label="Colour bundle choices"></div><p class="v10-pack-contents" data-v10-pack-contents></p><span class="v10-presets-status" aria-live="polite" aria-atomic="true"></span>';
      offer.after(host);
      // These V3 options describe individual leggings and cannot select supplier packs.
      section.querySelectorAll('.pdp-length-option-block,.pdp-size-option-block').forEach(el => {el.hidden = true; el.dataset.v10LegacyFit = '1';});
      root.querySelectorAll('[data-clx-card]').forEach(el => {el.disabled = true; el.setAttribute('tabindex','-1');});
      const fit = document.createElement('section');
      fit.className = 'main-product__block pdp-option-block v10-pack-fit';
      fit.dataset.v10PackFit = '';
      fit.innerHTML = '<div class="pdp-size-heading-row"><span class="pdp-size-heading-left"><span class="pdp-option-heading">Select Size</span><span class="pdp-option-selected-label" data-v10-pack-size-label></span></span></div><div class="v10-pack-sizes" role="group" aria-label="Pack size"></div><p class="v10-pack-fit-note">Same size for every pair.</p><div class="v10-pack-length" hidden><label>Length <select data-v10-pack-length></select></label></div><p class="v10-pack-status" data-v10-pack-status aria-live="polite"></p>';
      root.after(fit);
      const grid = host.querySelector('.v10-presets-grid');
      const status = host.querySelector('.v10-presets-status');
      const sizes = fit.querySelector('.v10-pack-sizes');
      const lengthSelect = fit.querySelector('[data-v10-pack-length]');
      let tier = 0, selected = null, supplierSize = '', supplierLength = '';
      const remembered = new Map();
      const packRows = () => selected ? rows.filter(r => r.presetId === selected.id && r.tier === tier) : [];
      function paintPhotos() {
        if (!selected) return;
        // Images use reviewed display aliases; supplier order contents stay literal.
        applyColours(selected.imageColours.slice());
        const roles = ['paid','free','paid2','free2','paid3','free3'];
        selected.supplierColours.forEach((colour,i) => {
          root.querySelectorAll('[data-clx-picked="'+roles[i]+'"]').forEach(label => {label.textContent = colour;});
          const strip = root.querySelector('[data-clx-strip="'+roles[i]+'"]');
          if (strip) strip.querySelectorAll('img').forEach(img => {img.alt = colour + ' leggings';});
        });
      }
      function contents() {
        if (!selected) return '';
        const counts = new Map(); selected.supplierColours.forEach(c => counts.set(c,(counts.get(c)||0)+1));
        return [...counts].map(([c,n]) => (n>1 ? n+' × ' : '')+c).join(' · ');
      }
      function renderFit() {
        const matches = packRows();
        const availableSizes = [...new Set(matches.map(r => r.supplier.size))];
        if (!availableSizes.includes(supplierSize)) supplierSize = '';
        const preferred = selected?.sizeOrder || [];
        availableSizes.sort((a,b) => {
          const ai=preferred.indexOf(a), bi=preferred.indexOf(b);
          return (ai<0?999:ai)-(bi<0?999:bi);
        });
        sizes.innerHTML = availableSizes.map(size => {
          const routes = matches.filter(r => r.supplier.size === size);
          const unavailable = config.catalog.enabled === true && routes.every(r => r.shopify?.available === false);
          if (unavailable && size === supplierSize) supplierSize = '';
          return '<button type="button" class="pdp-size-btn'+(size===supplierSize?' active':'')+'" data-v10-pack-size="'+esc(size)+'" aria-pressed="'+(size===supplierSize)+'"'+(unavailable?' disabled':'')+'>'+esc(size)+'</button>';
        }).join('');
        fit.querySelector('[data-v10-pack-size-label]').textContent = supplierSize;
        const lengths = [...new Set(matches.filter(r => !supplierSize || r.supplier.size === supplierSize).map(r => r.supplier.length))];
        if (!lengths.includes(supplierLength)) supplierLength = lengths.length === 1 ? lengths[0] : '';
        const showLength = selected?.lengthSelectable === true && lengths.length > 1;
        fit.querySelector('.v10-pack-length').hidden = !showLength;
        lengthSelect.innerHTML = '<option value="">Select length</option>'+lengths.map(l => '<option value="'+esc(l)+'"'+(l===supplierLength?' selected':'')+'>'+esc(l)+'</option>').join('');
        fit.querySelector('[data-v10-pack-status]').textContent = !matches.length ? 'This pack is not available yet.' : (selected?.notice || '');
      }
      function select(pack, announce) {
        selected = pack || null;
        root.dataset.v10Preset = selected?.id || '';
        grid.querySelectorAll('[data-v10-preset]').forEach(button => {
          const on=button.dataset.v10Preset===selected?.id;
          button.classList.toggle('is-selected',on);button.setAttribute('aria-pressed',String(on));
        });
        if (selected) remembered.set(tier,selected.id);
        paintPhotos(); renderFit();
        host.querySelector('[data-v10-pack-contents]').textContent = contents();
        if (announce) status.textContent = selected ? selected.label+' selected: '+contents()+'.' : 'No supplier pack available.';
      }
      const controller = {
        update(n) {
          tier=n; const choices=presets.filter(p => p.tier===n);
          grid.innerHTML=choices.map(p => '<button type="button" class="v10-preset" data-v10-preset="'+esc(p.id)+'" aria-pressed="false" aria-label="'+esc(p.label+': '+p.supplierColours.join(', '))+'"><span class="v10-preset-title">'+esc(p.label)+'</span><span class="v10-preset-swatches" aria-hidden="true">'+p.hexes.map(h => '<i style="--preset-colour:'+esc(h)+'"></i>').join('')+'</span></button>').join('');
          select(choices.find(p => p.id===remembered.get(n)) || choices.find(p => p.id===config.ui?.defaultPresetByTier?.[n]) || choices[0],false);
        },
        selection() {
          if (!selected) return null;
          return {presetId:selected.id,tier,colours:selected.storeColours.slice(),supplierSize,supplierLength,currency:win.Shopify?.currency?.active || 'USD'};
        }
      };
      grid.addEventListener('click',e => {
        const b=e.target.closest('[data-v10-preset]');if(!b)return;
        select(presets.find(p => p.id===b.dataset.v10Preset && p.tier===tier),true);
      });
      sizes.addEventListener('click',e => {
        const b=e.target.closest('[data-v10-pack-size]');if(!b || b.disabled)return;
        supplierSize=b.dataset.v10PackSize;renderFit();
      });
      lengthSelect.addEventListener('change',() => {supplierLength=lengthSelect.value;});
      controllers.set(root,controller);
      return controller;
    }
  };
})(window);
