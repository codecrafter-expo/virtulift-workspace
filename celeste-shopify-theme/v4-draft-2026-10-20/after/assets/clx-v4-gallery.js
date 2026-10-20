/* V4-only images stay independent of inherited variant imagery and cart state. */
(function () {
  'use strict';
  function init(root) {
    if (!root || root.dataset.galleryReady) return;
    root.dataset.galleryReady = 'true';
    var images = Array.from(root.querySelectorAll('[data-v4-gallery-image]'));
    var buttons = Array.from(root.querySelectorAll('[data-v4-gallery-select]'));
    var status = root.querySelector('[data-v4-gallery-status]');
    var active = 0;
    function select(index, announce) {
      if (!images[index] || !buttons[index]) return;
      active = index;
      images.forEach(function (image, i) {
        image.classList.toggle('is-active', i === active);
      });
      buttons.forEach(function (button, i) {
        button.classList.toggle('is-active', i === active);
        button.setAttribute('aria-pressed', String(i === active));
      });
      if (announce && status) {
        status.textContent = 'Image ' + (active + 1) + ' of ' + images.length + ': ' + buttons[active].textContent.trim() + '. Black leggings shown.';
      }
    }
    buttons.forEach(function (button, index) {
      button.addEventListener('click', function () { select(index, true); });
      button.addEventListener('keydown', function (event) {
        var next = active;
        if (event.key === 'ArrowRight') next = (active + 1) % images.length;
        else if (event.key === 'ArrowLeft') next = (active + images.length - 1) % images.length;
        else if (event.key === 'Home') next = 0;
        else if (event.key === 'End') next = images.length - 1;
        else return;
        event.preventDefault();
        select(next, true);
        buttons[next].focus();
      });
    });
    select(0, false);
  }
  function boot() { document.querySelectorAll('[data-v4-gallery]').forEach(init); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
  document.addEventListener('shopify:section:load', boot);
})();
