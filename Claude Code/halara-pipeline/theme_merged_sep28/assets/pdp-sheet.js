/*
  pdp-sheet.js - the shared modal shell behaviour for assets/pdp-sheet.css.
  Native <dialog>.showModal(): focus is trapped by the browser (everything
  outside is inert), Escape closes natively (theme.js ignores Escape while a
  dialog is open, so the underlying page drawers stay put), the [scroll-lock]
  attribute lets base.css lock the page scroll without moving it.

  API
    window.PdpSheet.open(dialogEl, triggerEl)   opens, remembers the trigger
    window.PdpSheet.close(dialogEl)
  Delegated markup
    [data-pdp-sheet-open="#DialogId"]   opens that dialog (any element)
    [data-pdp-sheet-close]              inside a .pdp-sheet closes it
    click on the dialog element itself  (= the transparent area / backdrop) closes
  Events (bubble from the dialog)
    'pdp-sheet:open'   after showModal(); detail.trigger
    'pdp-sheet:close'  after the native close; focus already returned to the trigger
  Autofocus: the first [data-pdp-sheet-autofocus] inside, else the close button.
*/
(function () {
  'use strict';
  if (window.PdpSheet) return;

  var openers = new WeakMap();

  function open(dialog, trigger) {
    if (!dialog || typeof dialog.showModal !== 'function') return false;
    if (dialog.open) return true;
    var trig = trigger || (document.activeElement !== document.body ? document.activeElement : null);
    openers.set(dialog, trig);
    if (trig && trig.setAttribute) trig.setAttribute('aria-expanded', 'true');
    dialog.showModal();
    var target = dialog.querySelector('[data-pdp-sheet-autofocus]') || dialog.querySelector('.pdp-sheet__close');
    if (target) target.focus({ preventScroll: true });
    dialog.dispatchEvent(new CustomEvent('pdp-sheet:open', { bubbles: true, detail: { trigger: trig } }));
    return true;
  }

  function close(dialog) {
    if (dialog && dialog.open) dialog.close();
  }

  document.addEventListener('click', function (e) {
    var opener = e.target.closest ? e.target.closest('[data-pdp-sheet-open]') : null;
    if (opener) {
      var sel = opener.getAttribute('data-pdp-sheet-open');
      var target = sel ? document.querySelector(sel) : null;
      if (target) { e.preventDefault(); open(target, opener); }
      return;
    }
    var closer = e.target.closest ? e.target.closest('[data-pdp-sheet-close]') : null;
    if (closer) {
      var d = closer.closest('dialog.pdp-sheet');
      if (d) { e.preventDefault(); close(d); }
      return;
    }
    if (e.target instanceof HTMLDialogElement && e.target.classList.contains('pdp-sheet') && e.target.open) close(e.target);
  });

  // 'close' does not bubble: a capturing listener on the document still sees it.
  document.addEventListener('close', function (e) {
    var d = e.target;
    if (!(d instanceof HTMLDialogElement) || !d.classList.contains('pdp-sheet')) return;
    var trig = openers.get(d);
    openers.delete(d);
    if (trig && trig.setAttribute) trig.setAttribute('aria-expanded', 'false');
    if (trig && document.contains(trig)) trig.focus({ preventScroll: true });
    d.dispatchEvent(new CustomEvent('pdp-sheet:close', { bubbles: true, detail: { trigger: trig || null } }));
  }, true);

  window.PdpSheet = { open: open, close: close };
})();
