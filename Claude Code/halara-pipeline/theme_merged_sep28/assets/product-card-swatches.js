/**
 * Product card colour swatches.
 *
 * Hovering (or focusing) a swatch previews that colour's photo in the card;
 * clicking, tapping or pressing Enter/Space selects it: the swatch is marked
 * pressed, the photo stays, and both card links point at that variant.
 *
 * Everything is delegated from `document`, so cards injected later (a
 * filtered collection grid, a "load more", a re-rendered section in the theme
 * editor) work without any re-binding, and the file is safe to load more than
 * once. The markup contract lives in snippets/product-card.liquid:
 *
 *   [data-product-card]                 the card root
 *   [data-card-image]                   the main <img>; data-card-image-default holds its original src
 *   [data-card-link]                    the media link and the title link
 *   .product-card__swatch-button        one <button> per colour, carrying
 *                                       data-image / data-image-srcset / data-variant-url
 */
(function () {
  'use strict';

  if (window.__celesteProductCardSwatches) return;
  window.__celesteProductCardSwatches = true;

  var CARD = '[data-product-card]';
  var SWATCH = '.product-card__swatch-button';
  var IMAGE = '[data-card-image]';
  var LINK = '[data-card-link]';
  var DEFAULT_SRC = 'data-card-image-default';
  var DEFAULT_SRCSET = 'data-card-image-default-srcset';

  function swatchFrom(target) {
    if (!target || typeof target.closest !== 'function') return null;
    return target.closest(SWATCH);
  }

  function cardOf(el) {
    return el.closest(CARD);
  }

  /*
   * The default src is stamped by Liquid; the default srcset is captured here
   * the first time we touch the image, before anything has been swapped.
   */
  function rememberDefault(img) {
    if (!img.hasAttribute(DEFAULT_SRC)) img.setAttribute(DEFAULT_SRC, img.getAttribute('src') || '');
    if (!img.hasAttribute(DEFAULT_SRCSET)) img.setAttribute(DEFAULT_SRCSET, img.getAttribute('srcset') || '');
  }

  function applyImage(card, src, srcset) {
    var img = card.querySelector(IMAGE);
    if (!img || !src) return;
    rememberDefault(img);
    if (img.getAttribute('src') !== src) img.setAttribute('src', src);
    if (srcset) {
      if (img.getAttribute('srcset') !== srcset) img.setAttribute('srcset', srcset);
    } else {
      img.removeAttribute('srcset');
    }
  }

  function showSwatchImage(card, swatch) {
    applyImage(card, swatch.getAttribute('data-image'), swatch.getAttribute('data-image-srcset'));
  }

  function showDefaultImage(card) {
    var img = card.querySelector(IMAGE);
    if (!img) return;
    rememberDefault(img);
    applyImage(card, img.getAttribute(DEFAULT_SRC), img.getAttribute(DEFAULT_SRCSET));
  }

  function preview(swatch) {
    var card = cardOf(swatch);
    if (!card || !swatch.hasAttribute('data-image')) return;
    showSwatchImage(card, swatch);
    card.classList.add('is-previewing');
  }

  function restore(swatch) {
    var card = cardOf(swatch);
    if (!card) return;
    var selected = card.querySelector(SWATCH + '.is-selected');
    if (selected && selected.hasAttribute('data-image')) {
      showSwatchImage(card, selected);
    } else {
      showDefaultImage(card);
    }
    card.classList.remove('is-previewing');
  }

  function select(swatch) {
    var card = cardOf(swatch);
    if (!card) return;

    var all = card.querySelectorAll(SWATCH);
    for (var i = 0; i < all.length; i++) {
      var on = all[i] === swatch;
      all[i].classList.toggle('is-selected', on);
      all[i].setAttribute('aria-pressed', on ? 'true' : 'false');
    }
    card.classList.add('has-selection');

    if (swatch.hasAttribute('data-image')) showSwatchImage(card, swatch);

    var url = swatch.getAttribute('data-variant-url');
    if (url) {
      var links = card.querySelectorAll(LINK);
      for (var j = 0; j < links.length; j++) links[j].setAttribute('href', url);
    }

    card.dispatchEvent(
      new CustomEvent('card-swatch:select', {
        bubbles: true,
        detail: {
          value: swatch.getAttribute('data-swatch-value'),
          variantId: swatch.getAttribute('data-variant-id'),
          url: url,
        },
      })
    );
  }

  /*
   * enter/leave do not bubble, but a capturing listener on document still sees
   * every one of them, with event.target set to the element entered or left.
   * Touch pointers are ignored here: a tap fires enter -> leave -> click in a
   * burst, and only the click (select) should have an effect.
   */
  var ENTER = window.PointerEvent ? 'pointerenter' : 'mouseenter';
  var LEAVE = window.PointerEvent ? 'pointerleave' : 'mouseleave';

  document.addEventListener(
    ENTER,
    function (event) {
      if (event.pointerType === 'touch') return;
      var swatch = swatchFrom(event.target);
      if (swatch) preview(swatch);
    },
    true
  );

  document.addEventListener(
    LEAVE,
    function (event) {
      if (event.pointerType === 'touch') return;
      var swatch = swatchFrom(event.target);
      if (swatch) restore(swatch);
    },
    true
  );

  document.addEventListener('focusin', function (event) {
    var swatch = swatchFrom(event.target);
    if (swatch) preview(swatch);
  });

  document.addEventListener('focusout', function (event) {
    var swatch = swatchFrom(event.target);
    if (swatch) restore(swatch);
  });

  /* Click covers mouse, tap, and Enter/Space on a real <button>. */
  document.addEventListener('click', function (event) {
    var swatch = swatchFrom(event.target);
    if (!swatch) return;
    event.preventDefault();
    event.stopPropagation();
    select(swatch);
  });

  /* Fallback for a swatch rendered as role="button" rather than <button>. */
  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Enter' && event.key !== ' ' && event.key !== 'Spacebar') return;
    var swatch = swatchFrom(event.target);
    if (!swatch || swatch.tagName === 'BUTTON') return;
    event.preventDefault();
    select(swatch);
  });
})();
