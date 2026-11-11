/* Mobile layout enhancement: retain native product selectors and cart handlers. */
(() => {
  'use strict';
  const mq = matchMedia('(max-width: 767px)');
  const q = (s, root = document) => root.querySelector(s);
  let mounted = false;
  const accordionState = [];
  const moves = [];
  const move = (el, parent, before = null) => {
    if (!el || !parent) return;
    const marker = document.createComment('mobile-review-original-position');
    el.before(marker); moves.push([el, marker]); parent.insertBefore(el, before);
  };
  function mount() {
    if (!mq.matches || mounted) return;
    const info = q('.m-product-info--wrapper');
    const pack = q('[data-clx-pk]');
    if (!info || !pack) return;
    mounted = true;
    move(q('.pdp-mobile-summary'), info, info.firstChild);
    const buy = q('.clx-pk__buy', pack);
    if (buy) move(q('.clx-pk__ship', pack), pack, buy.nextSibling);
    const content = q('#cl-review-content');
    if (content && !q('.cl-review-story')) {
      const nodes = content.content.cloneNode(true);
      q('#MainContent').append(nodes);
    }
    const mainSection = info.closest('.shopify-section');
    const accordion = q('[class^="ai-product-details-"]');
    const accordionSection = accordion?.closest('.shopify-section');
    const recommendations = q('.pdp-cross-sell-tabs-section');
    const postbuy = q('.cl-review-postbuy');
    if (recommendations && postbuy) move(postbuy, recommendations.parentElement, recommendations.nextSibling);
    // The native theme moves cross-sells into the buy box after its own startup.
    // Follow that move once it settles, without cloning interactive product cards.
    let attempts = 0;
    const settle = setInterval(() => {
      if (!mounted || ++attempts > 20) { clearInterval(settle); return; }
      if (recommendations?.classList.contains('hl-moved') && postbuy) {
        recommendations.after(postbuy); clearInterval(settle);
      }
    }, 250);
    if (mainSection) move(q('.cl-review-story'), mainSection.parentElement, mainSection.nextSibling);
    if (accordionSection) {
      accordionSection.classList.add('cl-review-accordion-section');
      move(q('.cl-review-compare'), accordionSection.parentElement, accordionSection.nextSibling);
      const labels = ['Features','Fabric','Fit','Care'];
      accordionSection.querySelectorAll('[class^="ai-accordion-header-"]').forEach((button, index) => {
        const heading = q('h3', button);
        const expanded = button.getAttribute('aria-expanded') === 'true';
        accordionState.push({button,heading,text:heading?.textContent,expanded});
        if (heading) heading.textContent = labels[index] || heading.textContent;
        if (expanded) button.click();
      });
    }
    const reviews = q('.section-celeste-product-reviews');
    if (reviews) {
      reviews.dataset.originalId = reviews.id;
      // Keep the section ID (and the existing rating links) intact.
      if (!q('#cl-review-reviews')) { const anchor = document.createElement('span'); anchor.id = 'cl-review-reviews'; reviews.prepend(anchor); }
      move(q('.celeste-stl-section'), reviews.parentElement, reviews);
    }
    setupLength();
    if (!q('.cl-review-announcement')) {
      const banner = document.createElement('div'); banner.className = 'cl-review-announcement cl-review-mobile'; banner.textContent = 'BUNDLE & SAVE';
      q('.hl-hdr')?.before(banner);
    }
    document.documentElement.classList.add('cl-review-mounted');
  }
  function restore() {
    if (!mounted) return;
    for (const [el, marker] of moves.splice(0).reverse()) { marker.replaceWith(el); }
    for (const state of accordionState.splice(0)) {
      if (state.heading) state.heading.textContent = state.text;
      if ((state.button.getAttribute('aria-expanded') === 'true') !== state.expanded) state.button.click();
    }
    mounted = false;
    document.documentElement.classList.remove('cl-review-mounted');
  }
  function setupLength() {
    const block = q('.pdp-length-option-block');
    if (!block || q('.cl-review-length', block)) return;
    const buttons = [...block.querySelectorAll('.pdp-option-selector')];
    if (!buttons.length) return;
    const label = document.createElement('label'); label.className = 'cl-review-length cl-review-mobile';
    const caption = document.createElement('span'); caption.textContent = 'Length:';
    const select = document.createElement('select'); select.setAttribute('aria-label', 'Legging length');
    for (const button of buttons) { const option = new Option(button.dataset.optionValue, button.dataset.optionValue); select.add(option); }
    label.append(caption, select); block.prepend(label);
    const sync = () => { const active = buttons.find(b => b.classList.contains('active')); if (active) select.value = active.dataset.optionValue; };
    sync();
    select.addEventListener('change', () => { buttons.find(b => b.dataset.optionValue === select.value)?.click(); sync(); });
    const observer = new MutationObserver(sync);
    for (const button of buttons) observer.observe(button, {attributes: true, attributeFilter: ['class']});
  }
  const update = () => mq.matches ? mount() : restore();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', update, {once:true}); else update();
  mq.addEventListener('change', update);
  document.addEventListener('shopify:section:load', () => { restore(); update(); });
})();
