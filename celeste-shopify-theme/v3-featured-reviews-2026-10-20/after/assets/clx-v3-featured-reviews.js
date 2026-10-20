/* V3 customer-photo reviews. Does not access the legacy review widget, cart or aggregates. */
(() => {
  'use strict';
  if (window.CelesteV3FeaturedReviews) {
    window.CelesteV3FeaturedReviews.init(document);
    return;
  }

  function init(scope) {
    const sections = [];
    if (scope.matches && scope.matches('[data-v3-featured-reviews]')) sections.push(scope);
    sections.push(...scope.querySelectorAll('[data-v3-featured-reviews]'));
    sections.forEach(initSection);
  }

  function initSection(section) {
    if (section.dataset.featuredReady === 'true') return;
    section.dataset.featuredReady = 'true';
    const cards = Array.from(section.querySelectorAll('[data-featured-review]'));
    const more = section.querySelector('[data-featured-more]');
    const status = section.querySelector('[data-featured-status]');
    const dialog = section.querySelector('[data-featured-dialog]');
    const fullPhoto = section.querySelector('[data-featured-full-photo]');
    const caption = section.querySelector('[data-featured-caption]');
    const close = section.querySelector('[data-featured-close]');
    const photoError = section.querySelector('[data-featured-photo-error]');
    const batchSize = 6;
    let visibleCount = Math.min(batchSize, cards.length);
    let lastTrigger = null;

    function renderVisibility() {
      cards.forEach((card, index) => { card.hidden = index >= visibleCount; });
      if (more) more.hidden = visibleCount >= cards.length;
      if (status) status.textContent = cards.length
        ? `Showing ${visibleCount} of ${cards.length} featured reviews`
        : '';
    }

    if (more) {
      more.addEventListener('click', () => {
        const firstNew = cards[visibleCount];
        visibleCount = Math.min(visibleCount + batchSize, cards.length);
        renderVisibility();
        if (firstNew) {
          firstNew.setAttribute('tabindex', '-1');
          firstNew.focus({ preventScroll: true });
          firstNew.scrollIntoView({ behavior: 'auto', block: 'nearest' });
        }
      });
    }

    function restoreFocus() {
      if (lastTrigger && lastTrigger.isConnected && !lastTrigger.closest('[hidden]')) {
        lastTrigger.focus({ preventScroll: true });
      }
      lastTrigger = null;
    }

    function closePhoto() {
      if (dialog && dialog.open) dialog.close();
    }

    section.addEventListener('click', event => {
      const trigger = event.target.closest('[data-featured-photo]');
      if (!trigger || !section.contains(trigger) || !dialog || !fullPhoto) return;
      const src = trigger.dataset.fullSrc;
      if (!src) return;
      lastTrigger = trigger;
      fullPhoto.hidden = false;
      if (photoError) photoError.hidden = true;
      fullPhoto.alt = trigger.dataset.photoAlt || 'Customer photo from the linked review';
      fullPhoto.src = src;
      if (caption) caption.textContent = trigger.dataset.photoCaption || '';
      dialog.showModal();
      if (close) close.focus({ preventScroll: true });
    });

    if (fullPhoto) {
      fullPhoto.addEventListener('error', () => {
        fullPhoto.hidden = true;
        if (photoError) photoError.hidden = false;
      });
    }
    if (close) close.addEventListener('click', closePhoto);
    if (dialog) {
      dialog.addEventListener('cancel', event => {
        event.preventDefault();
        closePhoto();
      });
      dialog.addEventListener('close', restoreFocus);
      dialog.addEventListener('click', event => {
        if (event.target === dialog) closePhoto();
      });
      dialog.addEventListener('keydown', event => {
        if (event.key !== 'Tab') return;
        const focusable = Array.from(dialog.querySelectorAll('button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'))
          .filter(element => !element.hidden && element.getClientRects().length);
        if (!focusable.length) {
          event.preventDefault();
          return;
        }
        const first = focusable[0];
        const last = focusable[focusable.length - 1];
        if (event.shiftKey && (document.activeElement === first || !dialog.contains(document.activeElement))) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && (document.activeElement === last || !dialog.contains(document.activeElement))) {
          event.preventDefault();
          first.focus();
        }
      });
    }
    section.addEventListener('shopify:section:unload', closePhoto);
    renderVisibility();
  }

  window.CelesteV3FeaturedReviews = { init };
  init(document);
  document.addEventListener('shopify:section:load', event => init(event.target));
})();
