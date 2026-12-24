(() => {
  const all = (q, root = document) => [...root.querySelectorAll(q)];
  const menu = document.querySelector('[data-fd-menu]');
  if (menu) {
    document.querySelector('[data-fd-menu-open]').addEventListener('click', () => menu.showModal());
    menu.addEventListener('click', e => { if (e.target === menu || e.target.closest('a,[data-fd-menu-close]')) menu.close(); });
  }

  const thumbs = all('[data-gd-gallery] .gd-thumbs button');
  const show = i => thumbs[(i + thumbs.length) % thumbs.length]?.click();
  all('[data-fd-step]').forEach(b => b.addEventListener('click', () => show(thumbs.findIndex(t => t.hasAttribute('aria-current')) + Number(b.dataset.fdStep))));

  const sale = document.querySelector('[data-fd-ends]'), offer = document.querySelector('[data-fd-offer]');
  if (sale) {
    // A shopper keeps one countdown: it starts on the first visit and does not restart. Draft themes start it again so it can be checked.
    const pad = n => String(n).padStart(2, '0'), fixed = Number(sale.dataset.fdEnds) * 1000, length = Number(sale.dataset.fdHours) * 3600000;
    let end = fixed, timer;
    if (length > 0) {
      let own = 0;
      try { own = Number(localStorage.getItem('fd-sale')) || 0; } catch {}
      if (!own || own > Date.now() + length || ('fdAgain' in sale.dataset && own <= Date.now())) {
        own = Date.now() + length;
        try { localStorage.setItem('fd-sale', own); } catch {}
      }
      end = fixed ? Math.min(own, fixed) : own;
    }
    const tick = () => {
      const left = Math.ceil((end - Date.now()) / 1000), days = length > 0 ? 0 : Math.floor(left / 86400);
      if (left <= 0) { sale.remove(); offer && offer.remove(); clearInterval(timer); return; }
      const t = { Days: days, Hrs: Math.floor(left / 3600) - days * 24, Mins: Math.floor(left / 60) % 60, Secs: left % 60 };
      for (const k in t) { const box = sale.querySelector(`[data-fd-time="${k}"]`); if (box) box.textContent = pad(t[k]); }
      all('[data-fd-unit-box="Days"]', sale).forEach(b => b.hidden = !days);
      const short = `${days ? `${days}d ` : ''}${pad(t.Hrs)}:${pad(t.Mins)}:${pad(t.Secs)}`;
      if (offer) { offer.hidden = false; offer.querySelector('[data-fd-offer-time]').textContent = short; }
    };
    timer = setInterval(tick, 1000);
    tick();
  }

  // One countdown per cart: it carries on through reloads, stops at zero and only starts again with a new cart.
  const minutes = Number(document.querySelector('[data-fd-hold]')?.dataset.fdHold), store = { end: 0 };
  if (minutes > 0) {
    try { store.end = Number(localStorage.getItem('fd-hold')) || 0; } catch {}
    const save = end => { store.end = end; try { end ? localStorage.setItem('fd-hold', end) : localStorage.removeItem('fd-hold'); } catch {} };
    const hold = () => {
      const pill = document.querySelector('[data-fd-cart-hold]');
      if (!pill) { if (store.end) save(0); return; }
      if (!store.end) save(Date.now() + minutes * 60000);
      const left = Math.ceil((store.end - Date.now()) / 1000);
      pill.hidden = left <= 0;
      if (left > 0) pill.querySelector('b').textContent = `${String(Math.floor(left / 60)).padStart(2, '0')}:${String(left % 60).padStart(2, '0')}`;
    };
    document.addEventListener('gd:cart', hold);
    setInterval(hold, 1000);
    hold();
  }

  const eta = document.querySelector('[data-fd-eta]');
  if (eta) {
    const day = n => { const d = new Date(); while (n > 0) { d.setDate(d.getDate() + 1); if (d.getDay() % 6) n--; } return d; };
    const say = (d, o) => d.toLocaleDateString(document.documentElement.lang || 'en', o), full = { month: 'short', day: 'numeric' };
    const a = Number(eta.dataset.min) || Number(eta.dataset.max), b = Math.max(a, Number(eta.dataset.max));
    const from = day(a), to = day(b), [x, y] = eta.querySelectorAll('b');
    x.textContent = say(from, full);
    y.textContent = from.getMonth() === to.getMonth() ? to.getDate() : say(to, full);
    eta.hidden = false;
  }

  const form = document.getElementById('gd-form');
  if (!form || !form.querySelector('[data-fd-card]')) return;
  const cards = all('[data-fd-card]', form), addons = form.querySelector('[data-fd-addons]'), atc = form.querySelector('[data-fd-atc]');
  const sample = atc && atc.type === 'button', bar = document.querySelector('[data-gd-sticky]');
  const money = new Intl.NumberFormat(document.documentElement.lang || 'en', { style: 'currency', currency: form.dataset.currency });
  const designs = all('[name="fd-design"]', form);
  const design = () => designs.find(d => d.checked);
  const units = card => all('[data-fd-unit]:checked', card);

  const sync = () => {
    const main = design();
    cards.forEach(card => {
      const input = card.querySelector('[name="id"]'), picks = units(card), same = picks.every(p => p.value === picks[0].value);
      const chosen = picks.length ? designs.find(d => d.value === picks[0].value) : main;
      const id = picks.length && !same ? input.dataset.mixed : input.dataset.ids.split(',')[chosen ? Number(chosen.dataset.index) : 0];
      input.value = id || '';
      input.disabled = !id && !sample;
    });
    let input = form.querySelector('[name="id"]:checked');
    if (!input || input.disabled) { input = form.querySelector('[name="id"]:not(:disabled)'); if (input) input.checked = true; }
    if (atc) atc.disabled = !input;
    if (!input) { if (atc) atc.textContent = 'Sold out'; return; }
    const card = input.closest('[data-fd-card]'), picks = units(card);
    cards.forEach(c => { c.classList.toggle('on', c === card); const u = c.querySelector('[data-fd-units]'); if (u) u.hidden = c !== card; });
    if (addons.parentElement !== card.querySelector('[data-fd-slot]')) card.querySelector('[data-fd-slot]').append(addons);
    const names = picks.length ? picks.map(p => p.value) : main ? [main.value] : [];
    const mixed = names.some(n => n !== names[0]);
    const label = form.querySelector('[data-fd-design-label]');
    if (label) label.textContent = mixed ? names.join(' + ') : names[0] || '';
    // Every bundle says what is in it, so the cart, checkout and packing list all match.
    const props = names.length > 1 ? names.map((n, i) => [`Unit ${i + 1}`, n]) : [];
    if (form.dataset.gift) props.push(['Free gift', `${cards.indexOf(card) + 1} × ${form.dataset.gift}`]);
    if (props.length) form.dataset.properties = JSON.stringify(Object.fromEntries(props));
    else delete form.dataset.properties;
    const extra = all('[data-gd-addon]:checked', form).reduce((n, a) => n + Number(a.dataset.cents), 0);
    const total = money.format((Number(input.dataset.cents) + extra) / 100), full = Number(input.dataset.fullCents) + extra;
    if (atc) atc.textContent = `Add to cart · ${total}`;
    bar.querySelector('[data-gd-price]').textContent = total;
    bar.querySelector('[data-gd-full]').textContent = input.dataset.full ? money.format(full / 100) : '';
  };

  // The top choice and every card that isn't deliberately mixed always show the same design.
  const uniform = card => { const picks = units(card); return picks.every(p => p.value === picks[0].value); };
  const setCard = (card, value) => all('[data-fd-unit]', card).forEach(u => { u.checked = u.value === value; });
  designs.forEach(d => d.addEventListener('click', () => {
    cards.forEach(c => setCard(c, d.value));
    const slide = d.dataset.media ? all('[data-gd-gallery] .gd-slide').findIndex(s => s.dataset.media === d.dataset.media) : -1;
    if (slide > -1) show(slide);
    sync();
  }));
  form.addEventListener('change', e => {
    if (e.target.dataset.fdUnit) {
      const card = e.target.closest('[data-fd-card]');
      if (uniform(card)) {
        const value = e.target.value;
        cards.filter(c => c !== card && uniform(c)).forEach(c => setCard(c, value));
        designs.forEach(d => { d.checked = d.value === value; });
      }
    }
    sync();
  });
  sync();
})();
