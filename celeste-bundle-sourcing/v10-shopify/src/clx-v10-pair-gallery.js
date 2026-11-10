/* V10 pair cards only. The main gallery, thumbnails and colour map are never mutated. */
(function () {
  'use strict';
  if (window.CelesteV10PairGallery) return;

  const blackWalking = 'https://cdn.shopify.com/s/files/1/0670/5181/4963/files/clx-v8-black-walking-reference.png?v=1793964678&width=760';
  const mounted = new WeakMap();
  const roles = ['paid', 'free', 'paid2', 'free2', 'paid3', 'free3'];

  function transformUrls(colour, urls) {
    const pairUrls = urls.slice();
    if (colour === 'Black') {
      if (pairUrls.length) pairUrls[0] = blackWalking;
      else pairUrls.push(blackWalking);
    }
    return pairUrls;
  }

  function mount(root, role) {
    if (!root || !root.closest('.clx-v10') || !roles.includes(role)) return;
    const strip = root.querySelector('[data-clx-strip="' + role + '"]');
    const stage = strip && strip.closest('.clx-alo__stage');
    if (!stage) return;
    if (mounted.has(strip)) { mounted.get(strip).refresh(); return; }

    const pairNumber = roles.indexOf(role) + 1;
    const uniqueId = 'v10-pair-photos-' + root.dataset.sectionId + '-' + role;
    if (!strip.id) strip.id = uniqueId;
    strip.setAttribute('role', 'group');
    strip.setAttribute('aria-roledescription', 'carousel');
    stage.classList.add('v10-pair-gallery');

    function arrow(direction) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'v10-pair-gallery-arrow v10-pair-gallery-arrow--' + direction;
      button.dataset.v10PairArrow = direction;
      button.setAttribute('aria-controls', strip.id);
      button.setAttribute('aria-label', (direction === 'previous' ? 'Previous' : 'Next') + ' photo for pair ' + pairNumber);
      button.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="' + (direction === 'previous' ? 'M15 5 8 12l7 7' : 'm9 5 7 7-7 7') + '"/></svg>';
      stage.appendChild(button);
      return button;
    }
    const previous = arrow('previous');
    const next = arrow('next');
    const status = document.createElement('span');
    status.className = 'v10-pair-gallery-status';
    status.setAttribute('aria-live', 'polite');
    status.setAttribute('aria-atomic', 'true');
    stage.appendChild(status);
    let index = 0, target = null, settleTimer = 0, width = strip.clientWidth;

    function count() { return strip.children.length; }
    function current() {
      return Math.max(0, Math.min(count() - 1, Math.round(strip.scrollLeft / (strip.clientWidth || 1))));
    }
    function colour() {
      const label = root.querySelector('[data-clx-picked="' + role + '"]');
      return label ? label.textContent.trim() : '';
    }
    function update(announce) {
      const last = Math.max(0, count() - 1);
      const active = target === null ? index : target;
      previous.setAttribute('aria-disabled', String(active <= 0));
      next.setAttribute('aria-disabled', String(active >= last));
      previous.hidden = next.hidden = count() < 2;
      strip.dataset.v10PairImage = String(index + 1);
      if (announce) status.textContent = colour() + ', pair ' + pairNumber + ', photo ' + (index + 1) + ' of ' + count();
    }
    function settle() {
      clearTimeout(settleTimer);
      target = null;
      index = current();
      update(true);
    }
    function move(delta) {
      if (!strip.clientWidth || count() < 2) return;
      const desired = Math.max(0, Math.min(count() - 1, (target === null ? current() : target) + delta));
      if (desired === current() && target === null) return;
      target = desired;
      update(false);
      strip.scrollTo({left: desired * strip.clientWidth, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
      clearTimeout(settleTimer);
      settleTimer = setTimeout(settle, 180);
    }
    previous.addEventListener('click', function () { move(-1); });
    next.addEventListener('click', function () { move(1); });
    strip.addEventListener('keydown', function (event) {
      if (event.target !== strip || !['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
      event.preventDefault();
      move(event.key === 'ArrowLeft' ? -1 : 1);
    });
    strip.addEventListener('scroll', function () {
      index = current();
      update(false);
      clearTimeout(settleTimer);
      settleTimer = setTimeout(settle, 140);
    }, {passive: true});
    // Let the browser handle both horizontal swipe and vertical page scroll.
    // No touchmove handlers, pointer capture, or preventDefault on touch events.
    strip.addEventListener('pointerdown', function () { target = null; clearTimeout(settleTimer); }, {passive: true});
    strip.addEventListener('wheel', function () { target = null; }, {passive: true});

    function refresh() {
      clearTimeout(settleTimer);
      target = null;
      index = 0;
      // Cancel an unfinished smooth scroll before a new colour's images are used.
      strip.scrollTo({left: 0, behavior: 'instant'});
      strip.setAttribute('aria-label', colour() + ' photographs for pair ' + pairNumber);
      status.textContent = '';
      update(false);
    }
    if (window.ResizeObserver) {
      new ResizeObserver(function () {
        const nextWidth = strip.clientWidth;
        if (!nextWidth || nextWidth === width) return;
        width = nextWidth;
        clearTimeout(settleTimer);
        index = target === null ? index : target;
        target = null;
        strip.scrollTo({left: index * width, behavior: 'instant'});
        update(false);
      }).observe(strip);
    }
    mounted.set(strip, {refresh: refresh});
    refresh();
  }

  window.CelesteV10PairGallery = {transformUrls: transformUrls, mount: mount};
})();
