(() => {
  const g = document.querySelector('[data-gd-gallery]');
  if (g) {
    const slides = g.querySelector('.gd-slides'), items = [...slides.children], thumbs = [...g.querySelectorAll('.gd-thumbs button')];
    thumbs.forEach((t, i) => t.addEventListener('click', () => slides.scrollTo({ left: items[i].offsetLeft - items[0].offsetLeft, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' })));
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) thumbs.forEach((t, i) => items[i] === e.target ? t.setAttribute('aria-current', 'true') : t.removeAttribute('aria-current'));
    }), { root: slides, threshold: 0.6 });
    items.forEach(i => io.observe(i));
  }
  const z = document.querySelector('.gd-zoom');
  document.querySelectorAll('[data-gd-zoom]').forEach(b => b.addEventListener('click', () => { z.querySelector('img').src = b.dataset.gdZoom; z.showModal(); }));
  z && z.addEventListener('click', e => { if (e.target.tagName !== 'IMG') z.close(); });
  const form = document.getElementById('gd-form'), bar = document.querySelector('[data-gd-sticky]');
  if (!form || !bar) return;
  const sync = () => { const r = form.querySelector('[name=id]:checked'); if (!r) return; bar.querySelector('[data-gd-price]').textContent = r.dataset.price; bar.querySelector('[data-gd-full]').textContent = r.dataset.full; };
  form.addEventListener('change', sync); sync();
  new IntersectionObserver(([e]) => { const on = !e.isIntersecting && e.boundingClientRect.top < 0; bar.classList.toggle('on', on); bar.inert = !on; document.body.style.paddingBottom = on ? '76px' : ''; }).observe(form.querySelector('.gd-atc'));
})();
