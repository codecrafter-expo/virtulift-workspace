(() => {
  const g = document.querySelector('[data-gd-gallery]');
  if (g) {
    const slides = g.querySelector('.gd-slides'), items = [...slides.children], thumbs = [...g.querySelectorAll('.gd-thumbs button')];
    thumbs.forEach((t, i) => t.addEventListener('click', () => slides.scrollTo({ left: items[i].offsetLeft - items[0].offsetLeft, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' })));
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) thumbs.forEach((t, i) => items[i] === e.target ? t.setAttribute('aria-current', 'true') : t.removeAttribute('aria-current'));
    }), { root: slides, threshold: 0.6 });
    items.forEach(i => io.observe(i));
    const strip = g.querySelector('.gd-thumbs'), nudges = [...g.querySelectorAll('[data-gd-nudge]')];
    if (nudges.length) {
      const ends = () => nudges.forEach(n => { n.disabled = Number(n.dataset.gdNudge) < 0 ? strip.scrollLeft < 5 : strip.scrollLeft + strip.clientWidth > strip.scrollWidth - 5; });
      nudges.forEach(n => n.addEventListener('click', () => strip.scrollBy({ left: Number(n.dataset.gdNudge) * (thumbs[0].offsetWidth + 10), behavior: 'smooth' })));
      strip.addEventListener('scroll', ends, { passive: true });
      addEventListener('resize', ends);
      ends();
    }
  }
  const z = document.querySelector('.gd-zoom');
  document.querySelectorAll('[data-gd-zoom]').forEach(b => b.addEventListener('click', () => { z.querySelector('img').src = (matchMedia('(max-width:749px)').matches && b.dataset.gdZoomPhone) || b.dataset.gdZoom; z.showModal(); }));
  z && z.addEventListener('click', e => { if (e.target.tagName !== 'IMG') z.close(); });
  const form = document.getElementById('gd-form'), bar = document.querySelector('[data-gd-sticky]');
  if (!form || !bar) return;
  const sync = () => { const r = form.querySelector('[name=id]:checked'); if (!r) return; bar.querySelector('[data-gd-price]').textContent = r.dataset.price; bar.querySelector('[data-gd-full]').textContent = r.dataset.full; };
  form.addEventListener('change', sync); sync();
  // "always" keeps the bar up on phones; otherwise it shows once the main button has scrolled away.
  const phone = matchMedia('(max-width:749px)'), always = bar.dataset.gdSticky === 'always';
  let past = false;
  const stick = () => { const on = always ? phone.matches : past; bar.classList.toggle('on', on); bar.inert = !on; document.body.style.paddingBottom = on ? '76px' : ''; };
  new IntersectionObserver(([e]) => { past = !e.isIntersecting && e.boundingClientRect.top < 0; stick(); }).observe(form.querySelector('.gd-atc'));
  phone.addEventListener('change', stick);
})();
(() => {
  const cart = document.querySelector('[data-gd-cart]'), form = document.getElementById('gd-form'), bag = document.querySelector('.gd-bag');
  if (!cart || !cart.showModal) return;
  // Each cart call also returns the redrawn drawer, so one click is one request.
  let fresh = '';
  const post = async (url, body) => {
    const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({ ...body, sections: cart.dataset.section }) });
    const d = await r.json().catch(() => null);
    if (!r.ok || !d) throw new Error((d && (d.description || d.message)) || 'The store is busy. Please wait a moment and try again.');
    fresh = (d.sections && d.sections[cart.dataset.section]) || '';
  };
  const paint = html => {
    const next = new DOMParser().parseFromString(html, 'text/html').querySelector('[data-gd-cart-body]');
    cart.querySelector('[data-gd-cart-body]').replaceWith(next);
    const n = next.dataset.count, b = bag.querySelector('b');
    b.textContent = n; b.hidden = n === '0'; bag.setAttribute('aria-label', `Cart, ${n} items`);
    document.dispatchEvent(new Event('gd:cart'));
  };
  const refresh = async () => {
    const r = await fetch(`${cart.dataset.url}?section_id=${cart.dataset.section}`, { cache: 'no-store' });
    if (!r.ok) throw new Error('Could not load your cart. Please try again.');
    paint(await r.text());
  };
  const open = () => { if (!cart.open) cart.showModal(); };
  const run = async job => {
    if (cart.classList.contains('busy')) return;
    cart.classList.add('busy');
    let msg = '';
    fresh = '';
    try { await job(); } catch (e) { msg = e.message; }
    try { if (fresh) paint(fresh); else await refresh(); } catch (e) { msg = msg || e.message; }
    cart.classList.remove('busy');
    if (msg) cart.querySelector('.gd-cart__error').textContent = msg;
  };
  bag.addEventListener('click', e => { e.preventDefault(); open(); run(async () => {}); });
  cart.addEventListener('click', e => {
    if (e.target === cart || e.target.closest('[data-gd-cart-close]')) return cart.close();
    const q = e.target.closest('[data-gd-qty]');
    const up = e.target.closest('[data-gd-upgrade]');
    if (up) run(async () => {
      // Liquid prints line item properties as a list of [name, value] pairs.
      const old = up.dataset.old, raw = JSON.parse(up.dataset.props || '[]'), props = Array.isArray(raw) ? Object.fromEntries(raw) : raw || {};
      const line = { id: Number(up.dataset.gdUpgrade), quantity: 1 }, n = Number(up.dataset.next), design = props['Unit 1'] || up.dataset.design;
      if (design) for (let i = 1; i <= n; i++) props[`Unit ${i}`] = props[`Unit ${i}`] || design;
      if (props['Free gift']) props['Free gift'] = props['Free gift'].replace(/^\d+/, n);
      if (Object.keys(props).length) line.properties = props;
      await post(cart.dataset.add, { items: [line] });
      // The new bundle is in; keep trying to take the old one out so nobody pays for both.
      for (const wait of [0, 1500, 4000]) {
        await new Promise(r => setTimeout(r, wait));
        try { return await post(cart.dataset.change, { id: old, quantity: 0 }); } catch {}
      }
      throw new Error('Both bundles are in your cart. Please remove the one you don’t want.');
    });
    const sw = e.target.closest('[data-fd-protect]');
    if (sw) run(() => sw.dataset.line ? post(cart.dataset.change, { id: sw.dataset.line, quantity: 0 }) : post(cart.dataset.add, { items: [{ id: Number(sw.dataset.fdProtect), quantity: 1 }] }));
    if (q) run(async () => {
      const li = q.closest('[data-key]'), quantity = Number(q.dataset.gdQty), protect = cart.querySelector('[data-fd-protect]'), riders = [];
      if (!quantity) {
        // A warranty goes with the last costume; package protection goes with the last item.
        let rest = [...cart.querySelectorAll('[data-key]')].filter(x => x !== li);
        if (li.dataset.kind === 'costume' && !rest.some(x => x.dataset.kind === 'costume')) {
          riders.push(...rest.filter(x => x.dataset.kind === 'warranty').map(x => x.dataset.key));
          rest = rest.filter(x => x.dataset.kind !== 'warranty');
        }
        if (!rest.length && protect && protect.dataset.line) riders.push(protect.dataset.line);
      }
      if (riders.length) await post(cart.dataset.update, { updates: Object.fromEntries([li.dataset.key, ...riders].map(k => [k, 0])) });
      else await post(cart.dataset.change, { id: li.dataset.key, quantity });
    });
  });
  form && form.addEventListener('submit', async e => {
    e.preventDefault();
    const id = form.querySelector('[name=id]:checked');
    if (!id || !id.value) return;
    const line = { id: Number(id.value), quantity: 1 };
    if (form.dataset.properties) line.properties = JSON.parse(form.dataset.properties);
    const extras = [...form.querySelectorAll('[data-gd-addon]:checked')].map(a => ({ id: Number(a.value), quantity: 1 }));
    await run(() => post(cart.dataset.add, { items: [line, ...extras] }));
    open();
  });
})();
