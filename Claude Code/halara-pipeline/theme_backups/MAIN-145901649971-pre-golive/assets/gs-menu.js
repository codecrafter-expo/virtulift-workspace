/* assets/gs-menu.js
   Level switching for the reference-style menu (snippets/gs-menu-drawer.liquid). The theme's .drawer handles open,
   close, overlay, Escape, focus trap and scroll lock; this only swaps level 1 <-> level 2 views, moves focus,
   and resets to level 1 whenever the drawer closes. */
(() => {
  const root = document.querySelector('[data-gs-menu]');
  if (!root || root.dataset.gsMenuReady) return;
  root.dataset.gsMenuReady = '1';
  const panel = root.querySelector('.drawer__panel');
  const views = () => [...root.querySelectorAll('[data-gs-menu-view]')];

  const show = (name, focusTarget) => {
    views().forEach((v) => { v.hidden = v.dataset.gsMenuView !== name; });
    root.querySelectorAll('[data-gs-menu-open]').forEach((b) => b.setAttribute('aria-expanded', b.dataset.gsMenuOpen === name ? 'true' : 'false'));
    if (panel) panel.scrollTop = 0;
    if (focusTarget) focusTarget.focus({ preventScroll: true });
  };

  root.addEventListener('click', (e) => {
    const open = e.target.closest('[data-gs-menu-open]');
    if (open) {
      const name = open.dataset.gsMenuOpen;
      const view = root.querySelector(`[data-gs-menu-view="${name}"]`);
      show(name, view && view.querySelector('[data-gs-menu-back]'));
      return;
    }
    const back = e.target.closest('[data-gs-menu-back]');
    if (back) {
      const current = back.closest('[data-gs-menu-view]');
      show('root', current && root.querySelector(`[data-gs-menu-open="${current.dataset.gsMenuView}"]`));
    }
  });

  // back to level 1 once the drawer has closed (theme toggles .is-open / aria-hidden on the drawer)
  new MutationObserver(() => {
    if (!root.classList.contains('is-open')) setTimeout(() => { if (!root.classList.contains('is-open')) show('root'); }, 350);
  }).observe(root, { attributes: true, attributeFilter: ['class'] });
})();
