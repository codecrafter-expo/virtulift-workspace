/*
  gs-plp.js
  Purpose : Behaviour for sections/gs-plp.liquid (templates collection.gs-plp / collection.gs-plp-shop). Defines
            <gs-plp>.
            Shared: filter & sort panel (desktop sticky sidebar accordions; mobile bottom sheet opened from the
            sticky Sort | count | Filter bar, focus trap, Escape, backdrop), description "See more", tile and Top 10
            carousels (arrows only when the track overflows), desktop hover size row (add to bag), wishlist
            (gs-ui.js), sticky offsets that follow the theme header.
            Client sources ("colourways" = this collection, one card per colour; "demo" = assets/gs-plp-demo.json):
            filters and sorts in the browser with the reference rules — OR inside a group, AND across groups,
            options counted without their own group (disjunctive), options ordered by count (fixed order for
            Product Type, Size, Discount, Price), zero-count options hidden, groups without options hidden,
            "Show more" after N options, Discount sort only when discounted products are in the results, chips,
            Clear All (filters + sort), 60 cards per page, Load More + auto-load, ?page=N (0-based) with Load
            Previous, "Viewing x - y of z", scroll to the listing after a change, one history entry per change
            (Back/Forward restore the state). URL params use the reference names (sortBy, collections,
            sizeInStock, features, fit, garmentRise, activities, range, canonicalColour, discountPercentage,
            price).
            "collection" source: form changes -> Section Rendering API (no reload), Load More appends the next
            Shopify page.
  Depends : gs-ui.js (window.GS: lockScroll, unlockScroll, trapFocus, releaseFocus, toast, cartAdd, debounce,
            prefersReducedMotion).
*/

const win = window;
const doc = document;

const ready = () =>
  win.GS && win.GS.trapFocus
    ? Promise.resolve(win.GS)
    : new Promise((resolve) => doc.addEventListener('gs:ui:ready', () => resolve(win.GS), { once: true }));

const esc = (value) =>
  String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const fill = (tpl, map) => String(tpl || '').replace(/\{(\w+)\}/g, (m, k) => (k in map ? map[k] : m));
const titleCase = (s) => String(s || '').replace(/(^|[\s(*/-])([a-z])/g, (m, p, c) => p + c.toUpperCase());
const slug = (s) => String(s || '').toLowerCase().replace(/[™®©]/g, '').replace(/['’]/g, '').trim()
  .replace(/[^a-z0-9/%.]+/g, '-').replace(/^-+|-+$/g, '');
const uniq = (list) => [...new Set(list)];
const lines = (text) => String(text || '').split(/\r?\n|<br\s*\/?>/i).map((l) => l.trim()).filter(Boolean);
const KEEP_PARAMS = ['view', 'preview_theme_id', 'preview_key', '_ab', '_fd', '_sc'];
const SORT_PARAM = 'sortBy';
const PAGE_PARAM = 'page';

const svg = (paths, size) =>
  `<svg class="gs-icon" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${paths}</svg>`;
const HEART = 'M12 20.5s-8-4.9-8-10.4A4.4 4.4 0 0 1 12 7.4a4.4 4.4 0 0 1 8 2.7c0 5.5-8 10.4-8 10.4Z';
const ICON = {
  check: svg('<path d="M20 6 9 17l-5-5"/>', 14),
  chevron: svg('<path d="m6 9 6 6 6-6"/>', 16),
  close: svg('<path d="M18 6 6 18M6 6l12 12"/>', 16),
  heart: svg(`<path d="${HEART}"/>`, 20),
  heartFill: svg(`<path d="${HEART}" fill="currentColor" stroke="currentColor"/>`, 20),
  bagAdd: svg('<path d="M6 7h12l1 13H5L6 7Z"/><path d="M9 7a3 3 0 0 1 6 0"/><path d="M12 11v6M9 14h6"/>', 20),
  star: svg('<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1L3.2 9.5l6.1-.9L12 3Z" fill="currentColor" stroke="none"/>', 10),
};

/* Reference colour filter swatches */
const SWATCH = {
  black: '#000000', white: '#ffffff', grey: '#767a7f', gray: '#767a7f', brown: '#5c230e', blue: '#005c7c',
  green: '#006644', pink: '#dc679c', purple: '#7c548c', red: '#d54537', orange: '#e65722', yellow: '#fdf160',
  multi: 'linear-gradient(135deg,#dc679c,#fdf160,#006644,#005c7c)', plain: '#9fa3a8', teal: '#008080',
  cream: '#f2e8d5', navy: '#1f2a44',
};

/* Colour name -> family. The last family word in the name wins ("Grass Grey Green" -> green); for prints the first. */
const FAMILY_WORDS = {
  black: ['black', 'carbon', 'onyx', 'jet', 'noir', 'ebony', 'raven', 'licorice', 'black oyster'],
  grey: ['grey', 'gray', 'ash', 'smoke', 'smoky', 'silver', 'steel', 'stone', 'charcoal', 'iron', 'slate', 'graphite',
    'pewter', 'woodsmoke', 'quarry', 'storm', 'heather', 'marl', 'eiffel tower', 'fog', 'cement', 'concrete', 'shadow'],
  white: ['white', 'ivory', 'chalk', 'snow', 'pearl', 'cream', 'bone', 'antarctica', 'oyster', 'moonbeam', 'vanilla',
    'cloud'],
  brown: ['brown', 'fudge', 'coffee', 'chocolate', 'mocha', 'espresso', 'hazelnut', 'walnut', 'chestnut', 'sepia',
    'java', 'oak', 'taupe', 'tan', 'toffee', 'camel', 'buckskin', 'bison', 'burro', 'kashmir', 'sand', 'beige',
    'clay', 'argan', 'earthy', 'cedar', 'nude', 'latte', 'cocoa', 'caramel', 'cinnamon', 'pinecone', 'silt', 'khaki',
    'mink', 'wood', 'hay', 'mushroom', 'truffle', 'andorra'],
  blue: ['blue', 'navy', 'indigo', 'denim', 'azure', 'sapphire', 'ocean', 'cyan', 'peacoat', 'blueberry', 'vallarta',
    'whale', 'hydro', 'topaz', 'cobalt', 'cornflower', 'nights', 'aqua', 'sky', 'stratified sea', 'sea spray', 'xenon',
    'midnight', 'navy peony'],
  green: ['green', 'olive', 'sage', 'moss', 'mint', 'palm', 'peacock', 'forest', 'pine', 'viridian', 'asparagus',
    'woodland', 'emerald', 'jade', 'iguana', 'teal', 'june bug', 'lime', 'pistachio', 'dark sea', 'military'],
  pink: ['pink', 'rose', 'blush', 'fuchsia', 'berry', 'raspberry', 'peony', 'candy', 'flamingo', 'magenta', 'begonia',
    'bubblegum', 'anemone', 'watermelon'],
  purple: ['purple', 'lavender', 'lilac', 'plum', 'violet', 'orchid', 'iris', 'mauve', 'prune', 'grape', 'amethyst',
    'elderberry', 'ume', 'aster', 'blackberry', 'overture'],
  red: ['red', 'burgundy', 'maroon', 'wine', 'cherry', 'crimson', 'scarlet', 'mahogany', 'poppy', 'salsa', 'cinnabar',
    'amaranth', 'sinopia', 'brick', 'pompeian', 'rouge', 'ruby', 'merlot', 'oxblood'],
  orange: ['orange', 'coral', 'peach', 'apricot', 'rust', 'ginger', 'sunset', 'apple butter', 'tangerine', 'melon',
    'terracotta', 'copper', 'coral cloud'],
  yellow: ['yellow', 'mustard', 'gold', 'lemon', 'butter', 'honey', 'sun'],
};
const PRINT_WORDS = /leopard|stripe|camo|print|zebra|animal|marble|tie.?dye|floral|check|ripple|spot|dot/;
const FAMILY_REGEX = Object.entries(FAMILY_WORDS).flatMap(([family, words]) =>
  words.map((w) => ({ family, len: w.length, re: new RegExp(`(^|[^a-z])${w.replace(/ /g, '[\\s-]+')}(?=[^a-z]|$)`, 'g') })));

const SIZE_ORDER = ['xxxs', 'xxs', 'xs', 's', 'm', 'l', 'xl', 'xxl', '3xl', '4xl', '5xl', 'one-size'];
const SIZE_ALIAS = {
  '2xs': 'xxs', 'x-small': 'xs', xsmall: 'xs', 'extra small': 'xs', small: 's', medium: 'm', large: 'l',
  'x-large': 'xl', xlarge: 'xl', 'extra large': 'xl', '2xl': 'xxl', 'xx-large': 'xxl', xxlarge: 'xxl', xxxl: '3xl',
  os: 'one-size', onesize: 'one-size', 'one size': 'one-size', 'default title': 'one-size',
};
const normSize = (label) => {
  let v = String(label || '').toLowerCase().replace(/\(.*?\)/g, '').trim();
  v = SIZE_ALIAS[v] || v.replace(/\s+/g, '');
  return SIZE_ALIAS[v] || v;
};
const sizeLabel = (value) => (value === 'one-size' ? 'One Size' : String(value).toUpperCase());

const FIXED_ORDER = new Set(['collections', 'sizeInStock', 'price', 'discountPercentage']);
const BASE_ATTRS = ['features', 'fit', 'garmentRise', 'activities', 'range'];
const DEFAULT_GROUPS = [
  ['collections', 'Product Type'], ['sizeInStock', 'Size'], ['features', 'Features'], ['fit', 'Fit'],
  ['garmentRise', 'Rise'], ['activities', 'Activity'], ['range', 'Collection'], ['canonicalColour', 'Color'],
  ['discountPercentage', 'Discount'], ['price', 'Price'],
];

class GsPlp extends HTMLElement {
  async connectedCallback() {
    if (this._init) return;
    this._init = true;
    this.GS = await ready();
    this.panel = this.querySelector('[data-gs-plp-panel]');
    this.backdrop = this.querySelector('[data-gs-plp-backdrop]');
    this.form = this.querySelector('[data-gs-plp-form]');
    this.results = this.querySelector('[data-gs-plp-results]');
    this.status = this.querySelector('[data-gs-plp-status]');
    this.mq = win.matchMedia('(min-width: 1024px)');
    this.openState = new Map();
    this.showAll = new Set();
    this.perPage = parseInt(this.dataset.perPage, 10) || 60;
    this.client = this.dataset.source === 'demo' || this.dataset.source === 'colourways';
    this.bindCommon();
    this.setupDescription();
    this.setupSticky();
    this.setupCarousels();
    if (this.client) {
      await this.initClient();
    } else {
      this.initNative();
    }
  }

  label(name, fallback) {
    const key = 'l' + name.replace(/(^|-)([a-z])/g, (m, p, c) => c.toUpperCase());
    return this.dataset[key] || fallback;
  }

  money(value) {
    const n = Number(value) || 0;
    const amount = Number.isInteger(n) ? String(n) : n.toFixed(2);
    const format = this.dataset.moneyFormat || '${{amount}}';
    return format.replace(/\{\{\s*amount[a-z_]*\s*\}\}/, amount);
  }

  announce(text) {
    if (!this.status) return;
    this.status.textContent = '';
    win.setTimeout(() => { this.status.textContent = text; }, 50);
  }

  reducedMotion() {
    return this.GS.prefersReducedMotion ? this.GS.prefersReducedMotion() : false;
  }

  /* ------------------------------------------------------------ shared UI */

  bindCommon() {
    this.addEventListener('click', (event) => {
      const t = event.target;
      const open = t.closest('[data-gs-plp-open]');
      if (open) { this.openPanel(open.dataset.gsPlpOpen, open); return; }
      if (t.closest('[data-gs-plp-close]') || t.closest('[data-gs-plp-backdrop]')) { this.closePanel(); return; }
      const toggle = t.closest('.gs-plp-group__toggle');
      if (toggle) { this.toggleGroup(toggle); return; }
      const more = t.closest('[data-gs-plp-more]');
      if (more) { this.toggleDescription(more); return; }
      const tab = t.closest('[data-gs-plp-tab]');
      if (tab) { this.selectTab(tab); return; }
      const scroll = t.closest('[data-gs-plp-scroll]');
      if (scroll) { this.scrollTrack(scroll); return; }
      const add = t.closest('[data-gs-plp-add]');
      if (add) { event.preventDefault(); event.stopPropagation(); this.addVariant(add); return; }
      const demoAdd = t.closest('[data-gs-plp-demo-add]');
      if (demoAdd) {
        event.preventDefault();
        event.stopPropagation();
        this.GS.toast(this.label('demo-cart', 'Demo product: it can be viewed but not added to the bag.'));
        return;
      }
      if (t.closest('[data-gs-plp-clear]')) { event.preventDefault(); this.clearAll(); }
    });
    this.addEventListener('keydown', (event) => {
      const tab = event.target.closest('[data-gs-plp-tab]');
      if (!tab) return;
      const tabs = [...tab.parentElement.querySelectorAll('[data-gs-plp-tab]')];
      let next = null;
      if (event.key === 'ArrowRight') next = tabs[(tabs.indexOf(tab) + 1) % tabs.length];
      if (event.key === 'ArrowLeft') next = tabs[(tabs.indexOf(tab) - 1 + tabs.length) % tabs.length];
      if (event.key === 'Home') next = tabs[0];
      if (event.key === 'End') next = tabs[tabs.length - 1];
      if (next) { event.preventDefault(); this.selectTab(next); next.focus(); }
    });
    doc.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && this.isOpen()) this.closePanel();
    });
    const onMq = () => { if (this.mq.matches && this.isOpen()) this.closePanel(); };
    if (this.mq.addEventListener) this.mq.addEventListener('change', onMq);
    this.querySelectorAll('.gs-plp-group').forEach((g) => {
      const btn = g.querySelector('.gs-plp-group__toggle');
      if (btn) this.openState.set(g.dataset.gsPlpGroup, btn.getAttribute('aria-expanded') === 'true');
    });
  }

  setupDescription() {
    const desc = this.querySelector('[data-gs-plp-description]');
    const more = this.querySelector('[data-gs-plp-more]');
    if (!desc || !more) return;
    const check = () => {
      if (desc.dataset.clamped !== 'true') return;
      more.hidden = desc.scrollHeight <= desc.clientHeight + 2;
    };
    check();
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(check);
    win.addEventListener('resize', this.GS.debounce(check, 150));
  }

  toggleDescription(button) {
    const desc = this.querySelector('[data-gs-plp-description]');
    const expanded = button.getAttribute('aria-expanded') === 'true';
    desc.dataset.clamped = expanded ? 'true' : 'false';
    button.setAttribute('aria-expanded', String(!expanded));
    if (!button.dataset.more) button.dataset.more = button.textContent;
    button.textContent = expanded ? button.dataset.more : (button.dataset.less || button.dataset.more);
  }

  selectTab(tab) {
    const index = tab.dataset.gsPlpTab;
    this.querySelectorAll('[data-gs-plp-tab]').forEach((t) => {
      const on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
    });
    this.querySelectorAll('[data-gs-plp-tabpanel]').forEach((p) => { p.hidden = p.dataset.gsPlpTabpanel !== index; });
  }

  /* Sticky offsets: the mobile toolbar and desktop sidebar sit under whatever part of the theme header is pinned. */
  setupSticky() {
    const candidates = () => doc.querySelectorAll(
      '.shopify-section-group-header-group, .shopify-section-group-header-group > *, header, sticky-header, [data-sticky-header]');
    let frame = 0;
    const measure = () => {
      frame = 0;
      let bottom = 0;
      candidates().forEach((el) => {
        if (this.contains(el)) return;
        const cs = win.getComputedStyle(el);
        if (cs.position !== 'sticky' && cs.position !== 'fixed') return;
        if (cs.visibility === 'hidden' || cs.display === 'none' || Number(cs.opacity) === 0) return;
        const r = el.getBoundingClientRect();
        /* Ignore drawers and overlays (full-height fixed layers); a pinned header is a short bar at the top. */
        if (r.height <= 0 || r.height > win.innerHeight * 0.4 || r.top > 1 || r.bottom <= 0) return;
        if (r.bottom > bottom) bottom = r.bottom;
      });
      const value = `${Math.max(0, Math.round(bottom))}px`;
      if (value !== this._stickyTop) {
        this._stickyTop = value;
        this.style.setProperty('--gs-plp-sticky-top', value);
      }
    };
    const schedule = () => { if (!frame) frame = win.requestAnimationFrame(measure); };
    win.addEventListener('scroll', schedule, { passive: true });
    win.addEventListener('resize', schedule);
    measure();
    win.setTimeout(measure, 600);
  }

  setupCarousels() {
    this.querySelectorAll('[data-gs-plp-carousel]').forEach((section) => {
      const track = section.querySelector('[data-gs-plp-track]');
      if (!track || track.gsBound) return;
      track.gsBound = true;
      track.addEventListener('scroll', this.GS.debounce(() => this.updateArrows(section), 60), { passive: true });
      if (win.ResizeObserver) new ResizeObserver(() => this.updateArrows(section)).observe(track);
      track.addEventListener('focusin', (event) => {
        const item = event.target.closest('li');
        if (!item) return;
        const tr = track.getBoundingClientRect();
        const ir = item.getBoundingClientRect();
        if (ir.left < tr.left - 1 || ir.right > tr.right + 1) {
          track.scrollBy({ left: ir.left < tr.left ? ir.left - tr.left : ir.right - tr.right, behavior: 'auto' });
        }
      });
      this.updateArrows(section);
    });
  }

  scrollTrack(button) {
    const section = button.closest('[data-gs-plp-carousel]');
    const track = section && section.querySelector('[data-gs-plp-track]');
    if (!track) return;
    const dir = Number(button.dataset.gsPlpScroll) || 1;
    const item = track.firstElementChild;
    const gap = parseFloat(win.getComputedStyle(track).columnGap) || 0;
    const step = item ? item.getBoundingClientRect().width + gap : track.clientWidth * 0.8;
    track.scrollBy({ left: dir * step, behavior: this.reducedMotion() ? 'auto' : 'smooth' });
  }

  updateArrows(section) {
    const sections = section ? [section] : [...this.querySelectorAll('[data-gs-plp-carousel]')];
    sections.forEach((sec) => {
      const track = sec && sec.querySelector('[data-gs-plp-track]');
      const arrows = sec && sec.querySelector('[data-gs-plp-arrows]');
      if (!track || !arrows) return;
      const overflow = track.scrollWidth > track.clientWidth + 2;
      arrows.hidden = !overflow;
      const [prev, next] = arrows.querySelectorAll('[data-gs-plp-scroll]');
      if (prev) prev.disabled = track.scrollLeft <= 2;
      if (next) next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 2;
    });
  }

  toggleGroup(button, force) {
    const group = button.closest('.gs-plp-group');
    const body = group.querySelector('.gs-plp-group__body');
    const open = force !== undefined ? force : button.getAttribute('aria-expanded') !== 'true';
    button.setAttribute('aria-expanded', String(open));
    if (body) body.hidden = !open;
    this.openState.set(group.dataset.gsPlpGroup, open);
  }

  restoreGroups() {
    this.querySelectorAll('.gs-plp-group').forEach((g) => {
      const key = g.dataset.gsPlpGroup;
      const btn = g.querySelector('.gs-plp-group__toggle');
      if (btn && this.openState.has(key)) this.toggleGroup(btn, this.openState.get(key));
    });
  }

  isOpen() {
    return this.panel.classList.contains('is-open');
  }

  openPanel(mode, trigger) {
    if (this.mq.matches) {
      this.panel.scrollIntoView({ behavior: 'smooth', block: 'start' });
      return;
    }
    const sortOnly = mode === 'sort';
    this.sortOnly = sortOnly;
    this.panel.classList.toggle('is-sort-only', sortOnly);
    const title = this.panel.querySelector('[data-gs-plp-panel-title]');
    if (title) title.textContent = sortOnly ? title.dataset.sort : title.dataset.filter;
    /* Every opening starts from "Sort By expanded, other groups closed, scrolled to the top" (reference). */
    this.querySelectorAll('.gs-plp-group').forEach((g) => {
      const btn = g.querySelector('.gs-plp-group__toggle');
      if (btn) this.toggleGroup(btn, g.hasAttribute('data-gs-plp-sort-group'));
    });
    const area = this.panel.querySelector('[data-gs-plp-scroll-area]');
    if (area) area.scrollTop = 0;
    this.backdrop.hidden = false;
    requestAnimationFrame(() => this.backdrop.classList.add('is-visible'));
    this.panel.classList.add('is-open');
    this.panel.setAttribute('role', 'dialog');
    this.panel.setAttribute('aria-modal', 'true');
    this.trigger = trigger;
    this.querySelectorAll('[data-gs-plp-open]').forEach((b) => b.setAttribute('aria-expanded', String(b === trigger)));
    this.GS.lockScroll();
    this.GS.trapFocus(this.panel, { returnTo: trigger });
    win.setTimeout(() => {
      if (this.panel.contains(doc.activeElement)) return;
      const first = this.panel.querySelector('.gs-plp-panel__sheet-head [data-gs-plp-clear]:not([disabled]), .gs-plp-group:not([hidden]) .gs-plp-group__toggle');
      const target = sortOnly ? this.panel.querySelector('[data-gs-plp-sort-group] input:checked') || first : first;
      if (target) target.focus({ preventScroll: true });
    }, 50);
  }

  closePanel() {
    if (!this.isOpen()) return;
    this.panel.classList.remove('is-open');
    this.panel.removeAttribute('role');
    this.panel.removeAttribute('aria-modal');
    this.backdrop.classList.remove('is-visible');
    win.setTimeout(() => { if (!this.isOpen()) this.backdrop.hidden = true; }, 400);
    this.querySelectorAll('[data-gs-plp-open]').forEach((b) => b.setAttribute('aria-expanded', 'false'));
    this.GS.unlockScroll();
    this.GS.releaseFocus(this.panel, { restore: true });
    if (this.trigger) this.trigger.focus({ preventScroll: true });
    if (this.pendingScroll) {
      this.pendingScroll = false;
      win.requestAnimationFrame(() => this.scrollToListing());
    }
  }

  async addVariant(button) {
    if (button.disabled || button.classList.contains('is-loading')) return;
    button.classList.add('is-loading');
    button.setAttribute('aria-busy', 'true');
    try {
      await this.GS.cartAdd([{ id: Number(button.dataset.gsPlpAdd), quantity: 1 }]);
    } catch (error) {
      this.GS.toast((error && error.message) || 'Something went wrong, please try again', { variant: 'error' });
    } finally {
      button.classList.remove('is-loading');
      button.setAttribute('aria-busy', 'false');
    }
  }

  setCounts(total) {
    const countEl = this.querySelector('[data-gs-plp-count]');
    if (countEl) countEl.textContent = fill(this.label('count', '{n} Products'), { n: total });
    const toolbar = this.querySelector('[data-gs-plp-toolbar-count]');
    if (toolbar) toolbar.textContent = fill(this.label('toolbar-count', '{n} products'), { n: total });
    this.querySelectorAll('[data-gs-plp-see]').forEach((b) => { b.textContent = fill(this.label('see', 'See Products ({n})'), { n: total }); });
  }

  keepParams(target) {
    const current = new URLSearchParams(win.location.search);
    KEEP_PARAMS.forEach((k) => { if (current.has(k)) target.set(k, current.get(k)); });
    return target;
  }

  /* Reference: after a refinement the listing anchor is scrolled to the middle of the viewport (instant). */
  scrollToListing() {
    const anchor = this.querySelector('[data-gs-plp-anchor]') || this.results;
    if (!anchor) return;
    const top = anchor.getBoundingClientRect().top + win.scrollY;
    const offset = this.mq.matches ? 137 : 85;
    const target = Math.max(0, Math.round(top - (win.innerHeight + offset) / 2));
    if (Math.abs(target - win.scrollY) > 2) win.scrollTo({ top: target, behavior: 'auto' });
  }

  /* ------------------------------------------------------------ Shopify data source */

  initNative() {
    this.form.addEventListener('change', (event) => {
      if (event.target.matches('[data-gs-plp-sort-link]')) {
        win.location.href = event.target.value;
        return;
      }
      this.nativeUpdate();
    });
    this.form.addEventListener('submit', (event) => { event.preventDefault(); this.nativeUpdate(); });
    this.addEventListener('click', (event) => {
      const link = event.target.closest('[data-gs-plp-more-link]');
      if (link) { event.preventDefault(); this.nativeLoadMore(link); }
    });
    win.addEventListener('popstate', () => this.nativeUpdate({ push: false, params: new URLSearchParams(win.location.search) }));
  }

  formParams() {
    const params = new URLSearchParams();
    for (const [key, value] of new FormData(this.form)) {
      if (key === 'sort_by_link' || value === '') continue;
      params.append(key, value);
    }
    return this.keepParams(params);
  }

  async fetchSection(params) {
    const query = new URLSearchParams(params);
    query.set('section_id', this.dataset.sectionId);
    if (this.abortCtl) this.abortCtl.abort();
    this.abortCtl = new AbortController();
    const ctl = this.abortCtl;
    const timer = win.setTimeout(() => ctl.abort(), 8000);
    try {
      const res = await fetch(`${win.location.pathname}?${query}`, { signal: ctl.signal, credentials: 'same-origin' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const html = await res.text();
      return new DOMParser().parseFromString(html, 'text/html').querySelector('gs-plp');
    } finally {
      win.clearTimeout(timer);
    }
  }

  async nativeUpdate({ push = true, params } = {}) {
    const query = params || this.formParams();
    const focused = doc.activeElement && this.form.contains(doc.activeElement)
      ? { name: doc.activeElement.name, value: doc.activeElement.value } : null;
    this.results.classList.add('is-loading');
    let fresh;
    try {
      fresh = await this.fetchSection(query);
    } catch (error) {
      if (error.name !== 'AbortError') {
        this.results.classList.remove('is-loading');
        this.GS.toast('Something went wrong, please try again', { variant: 'error' });
      }
      return;
    }
    if (!fresh) { win.location.search = query.toString(); return; }
    const swap = (selector) => {
      const a = this.querySelector(selector);
      const b = fresh.querySelector(selector);
      if (a && b) a.replaceWith(b);
    };
    swap('[data-gs-plp-groups]');
    swap('[data-gs-plp-results]');
    swap('[data-gs-plp-count]');
    swap('[data-gs-plp-toolbar-count]');
    this.results = this.querySelector('[data-gs-plp-results]');
    const see = fresh.querySelector('[data-gs-plp-see]');
    this.querySelectorAll('[data-gs-plp-see]').forEach((b) => { if (see) b.textContent = see.textContent; });
    const freshClear = fresh.querySelector('.gs-plp-panel [data-gs-plp-clear]');
    this.querySelectorAll('.gs-plp-panel [data-gs-plp-clear]').forEach((b) => { b.disabled = freshClear ? freshClear.disabled : false; });
    this.restoreGroups();
    if (focused) {
      const el = [...this.form.elements].find((e) => e.name === focused.name && (e.type !== 'checkbox' && e.type !== 'radio' || e.value === focused.value));
      if (el) el.focus({ preventScroll: true });
    }
    const url = `${win.location.pathname}${query.toString() ? `?${query}` : ''}`;
    if (push) win.history.pushState({ gsPlp: true }, '', url);
    const toolbar = this.querySelector('[data-gs-plp-toolbar-count]');
    this.announce(toolbar ? toolbar.textContent.trim() : '');
  }

  async nativeLoadMore(link) {
    link.setAttribute('aria-busy', 'true');
    const url = new URL(link.href, win.location.origin);
    let fresh;
    try {
      fresh = await this.fetchSection(this.keepParams(url.searchParams));
    } catch (error) {
      if (error.name !== 'AbortError') win.location.href = link.href;
      return;
    }
    const grid = this.querySelector('[data-gs-plp-grid]');
    const freshGrid = fresh && fresh.querySelector('[data-gs-plp-grid]');
    if (!grid || !freshGrid) { win.location.href = link.href; return; }
    const first = freshGrid.firstElementChild;
    grid.append(...freshGrid.children);
    const pag = this.querySelector('[data-gs-plp-pagination]');
    const freshPag = fresh.querySelector('[data-gs-plp-pagination]');
    if (pag && freshPag) pag.replaceWith(freshPag);
    const focusTarget = first && first.querySelector('a[href]:not([tabindex="-1"])');
    if (focusTarget) focusTarget.focus({ preventScroll: true });
  }

  clearAll() {
    if (this.client) {
      if (!this.state) return;
      this.applyChange(() => {
        this.state.sel = {};
        this.state.order = [];
        this.state.sort = this.defaultSort();
      }, { focus: 'clear' });
      return;
    }
    this.form.querySelectorAll('input[type=checkbox]').forEach((i) => { i.checked = false; });
    this.form.querySelectorAll('input[type=number]').forEach((i) => { i.value = ''; });
    this.nativeUpdate();
  }

  /* ------------------------------------------------------------ client data sources */

  async initClient() {
    try {
      this.data = this.dataset.source === 'demo' ? await this.loadDemo() : await this.loadColourways();
    } catch (error) {
      const grid = this.querySelector('[data-gs-plp-grid]');
      if (grid) {
        grid.removeAttribute('aria-busy');
        grid.innerHTML = `<li class="gs-plp-empty"><p role="alert">Products could not be loaded. Please refresh the page.</p></li>`;
      }
      return;
    }
    const d = this.data;
    this.byHandle = new Map();
    d.products.forEach((p) => { if (!this.byHandle.has(p.h)) this.byHandle.set(p.h, p); });
    this.labels = {};
    this.optionOrder = {};
    d.groups.forEach((g) => {
      this.labels[g.attr] = this.labels[g.attr] || {};
      this.optionOrder[g.attr] = g.options.map((o) => o.value);
      g.options.forEach((o) => { this.labels[g.attr][o.value] = o.label; });
    });
    this.promos = [...this.querySelectorAll('template[data-gs-plp-promo-tpl]')]
      .map((t) => ({ position: parseInt(t.dataset.position, 10) || 0, html: t.innerHTML }))
      .sort((a, b) => a.position - b.position);
    this.state = { sort: this.defaultSort(), sel: {}, order: [], start: 0, end: 0 };
    this.readUrl({ normalise: true });

    this.form.addEventListener('change', (event) => this.onFormChange(event));
    this.form.addEventListener('submit', (event) => event.preventDefault());
    this.addEventListener('click', (event) => this.onClientClick(event));
    doc.addEventListener('click', (event) => {
      const link = event.target.closest('.gs-plp-seo a[href]');
      if (link) this.onFilterLink(event, link);
    });
    win.addEventListener('popstate', () => {
      this.readUrl({ normalise: false });
      this.renderAll();
    });

    this.fillTileImages();
    this.renderTop10();
    this.renderAll();
    this.setupAutoload();
  }

  async loadDemo() {
    const res = await fetch(this.dataset.demoUrl, { credentials: 'omit' });
    const data = await res.json();
    data.sorts.forEach((s) => { if (s.key === 'discountHTL') s.discount = true; });
    /* Active products with variant ids sell like any store product (hover sizes, quick add); drafts stay view-only. */
    data.products.forEach((p) => {
      if (p.st !== 'ACTIVE' || !(p.sz || []).some((s) => s[2])) return;
      p.real = true;
      p.pid = p.id;
      p.pc = Math.round((Number(p.p) || 0) * 100);
      p.cpc = Math.round((Number(p.cp) || 0) * 100);
      p.sz = p.sz.map((s) => [s[0], !!s[1], s[2], s[3], s[4]]);
    });
    return data;
  }

  /* ---- colourways: this collection, one record per colour */

  async loadColourways() {
    const script = this.querySelector('script[data-gs-plp-data]');
    let raw = script ? JSON.parse(script.textContent) : null;
    /* ?page=N is our listing page (0-based). Shopify reads the same param for its own pagination, so a server render
       on a later page holds the wrong slice: fetch page 1 (and any further pages) through the Section Rendering API. */
    if (!raw || raw.page !== 1) raw = await this.fetchData(1);
    const items = raw.items.slice();
    for (let page = 2; page <= (raw.pages || 1); page += 1) {
      const more = await this.fetchData(page);
      items.push(...more.items);
    }
    raw.items = items;
    return this.buildColourways(raw);
  }

  async fetchData(page) {
    const query = new URLSearchParams();
    const current = new URLSearchParams(win.location.search);
    KEEP_PARAMS.forEach((k) => { if (current.get(k)) query.set(k, current.get(k)); });
    query.set('section_id', this.dataset.sectionId);
    query.set('page', String(page));
    const res = await fetch(`${win.location.pathname}?${query}`, { credentials: 'same-origin' });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const html = await res.text();
    const node = new DOMParser().parseFromString(html, 'text/html').querySelector('script[data-gs-plp-data]');
    if (!node) throw new Error('No product data');
    return JSON.parse(node.textContent);
  }

  config() {
    const ds = this.dataset;
    const groups = lines(ds.groupTitles).map((l) => {
      const i = l.indexOf('=');
      return i > 0 ? [l.slice(0, i).trim(), l.slice(i + 1).trim()] : null;
    }).filter((g) => g && g[0] && g[1]);
    const rules = lines(ds.keywordRules).map((l) => l.split('|')).filter((p) => p.length >= 3).map(([attr, value, words]) => ({
      attr: attr.trim(),
      value: value.trim(),
      fallback: words.trim() === '*',
      words: words.split(',').map((w) => w.trim().toLowerCase()).filter(Boolean),
    })).filter((r) => r.attr && r.value);
    const colourMap = {};
    lines(ds.colourMap).forEach((l) => {
      const i = l.lastIndexOf('=');
      if (i > 0) colourMap[l.slice(0, i).trim().toLowerCase()] = l.slice(i + 1).trim().toLowerCase();
    });
    const ladder = String(ds.priceLadder || '').split(',').map((r) => r.trim().split('-').map(Number))
      .filter(([lo, hi]) => Number.isFinite(lo) && Number.isFinite(hi) && hi > lo);
    return {
      groups: groups.length ? groups : DEFAULT_GROUPS,
      rules,
      colourMap,
      ladder: ladder.length ? ladder : [[0, 20], [20, 30], [30, 50], [50, 75], [75, 100], [100, 150], [150, 250]],
      hideSoldOut: ds.hideSoldOut !== 'false',
      saleTag: ds.saleTag !== 'false',
      newDays: parseInt(ds.newDays, 10) || 0,
      relevance: ds.relevance || 'interleaved',
      panelLimit: parseInt(ds.panelLimit, 10) || 16,
    };
  }

  colourFamily(name, cfg) {
    const n = String(name || '').toLowerCase().trim();
    if (!n) return '';
    if (cfg.colourMap[n]) return cfg.colourMap[n];
    const hits = [];
    FAMILY_REGEX.forEach(({ family, re, len }) => {
      re.lastIndex = 0;
      let m = re.exec(n);
      while (m) {
        hits.push({ family, index: m.index + m[1].length, len });
        m = re.exec(n);
      }
    });
    /* A longer phrase wins over the words inside it ("navy peony" -> blue, not pink). */
    const kept = hits.filter((h) => !hits.some((o) => o !== h && o.len > h.len
      && o.index <= h.index && o.index + o.len >= h.index + h.len));
    if (!kept.length) return 'multi';
    kept.sort((a, b) => a.index - b.index || b.len - a.len);
    return PRINT_WORDS.test(n) ? kept[0].family : kept[kept.length - 1].family;
  }

  buildColourways(raw) {
    const cfg = this.config();
    const now = Date.now() / 1000;
    const labels = {};
    const addLabel = (attr, value, text) => {
      labels[attr] = labels[attr] || {};
      if (!labels[attr][value]) labels[attr][value] = text;
    };
    const ptOrder = [];
    (raw.pt || []).map((l) => String(l).trim()).filter(Boolean).forEach((l) => {
      const [handle, ...rest] = l.split('|');
      const h = handle.trim();
      if (!h || ptOrder.includes(h)) return;
      ptOrder.push(h);
      addLabel('collections', h, rest.join('|').trim() || titleCase(h.replace(/-/g, ' ')));
    });
    const split = (str) => String(str || '').split(/[|,]/).map((x) => x.trim()).filter(Boolean);
    const fallbackFit = (value) => cfg.rules.some((r) => r.fallback && r.attr === 'fit' && r.value === value);
    const records = [];

    raw.items.forEach((it, pi) => {
      const tags = (it.tags || []).map((t) => String(t));
      const tagVals = (...prefixes) => tags.filter((t) => {
        const low = t.toLowerCase();
        return prefixes.some((p) => low.startsWith(`${p}:`));
      }).map((t) => t.slice(t.indexOf(':') + 1).trim()).filter(Boolean);
      const mf = it.mf || {};
      const base = {
        features: [...split(mf.features), ...tagVals('feature', 'features')],
        fit: [...split(mf.fit), ...tagVals('fit')],
        garmentRise: [...split(mf.garmentRise), ...tagVals('rise')],
        activities: [...split(mf.activities), ...tagVals('activity', 'activities')],
        range: [...split(mf.range), ...tagVals('range', 'collection')],
      };
      if (!base.range.length) {
        const m = String(it.t || '').match(/([A-Za-z0-9][A-Za-z0-9'’ -]*?)\s*[™®]/);
        if (m) {
          const name = m[1].replace(/^celeste\s+l['’]amour\s+/i, '').trim();
          if (name) base.range.push(name);
        }
      }
      /* Keyword rules look at the title and at the product's own feature / fit / activity values. */
      const haystack = [it.t, ...Object.values(base).flat()].join(' | ').toLowerCase();
      cfg.rules.forEach((r) => {
        if (r.fallback || !BASE_ATTRS.includes(r.attr)) return;
        if (r.words.some((w) => haystack.includes(w))) base[r.attr] = base[r.attr].concat(r.value);
      });
      cfg.rules.forEach((r) => {
        if (r.fallback && BASE_ATTRS.includes(r.attr) && !base[r.attr].length) base[r.attr] = [r.value];
      });
      const facets = {};
      Object.entries(base).forEach(([attr, values]) => {
        const out = [];
        values.forEach((v) => {
          const key = slug(v);
          if (!key) return;
          addLabel(attr, key, v);
          out.push(key);
        });
        if (out.length) facets[attr] = uniq(out);
      });
      const badge = tagVals('badge')[0] || '';
      const promo = it.promo && String(it.promo).length <= 24 ? String(it.promo) : '';
      const isNew = it.new === true || tags.some((t) => /^new$/i.test(t))
        || (cfg.newDays > 0 && it.ca > 0 && now - it.ca < cfg.newDays * 86400);
      const fitLabel = base.fit.find((v) => !fallbackFit(v)) || base.fit[0] || '';
      const pt = (it.pt || []).map((h) => String(h).trim()).filter(Boolean);

      (it.cs || []).forEach((c, ci) => {
        if (cfg.hideSoldOut && !c.a) return;
        const price = (Number(c.p) || 0) / 100;
        const compare = (Number(c.cp) || 0) / 100;
        const discount = compare > price ? Math.round(((compare - price) / compare) * 100) : 0;
        const f = { ...facets };
        if (pt.length) f.collections = pt;
        const sizes = uniq((c.sz || []).filter((s) => s[1]).map((s) => normSize(s[0])).filter(Boolean));
        if (sizes.length) f.sizeInStock = sizes;
        const family = this.colourFamily(c.c, cfg);
        if (family) f.canonicalColour = [family];
        if (discount > 0) f.discountPercentage = [String(discount)];
        let tag = '';
        let tk = '';
        if (promo) { tag = promo; tk = 'promo'; }
        else if (cfg.saleTag && discount > 0) { tag = fill(this.label('off', '{n}% Off'), { n: discount }); tk = 'sale'; }
        else if (badge) { tag = badge; tk = 'badge'; }
        else if (isNew) { tag = this.label('new', 'New'); tk = 'new'; }
        const url = String(it.u || '#');
        records.push({
          id: `${it.id}-${ci}`,
          pid: it.id,
          h: it.h,
          t: it.t,
          c: c.c || '',
          fit: fitLabel,
          p: price,
          cp: compare,
          pc: Number(c.p) || 0,
          cpc: Number(c.cp) || 0,
          d: discount,
          tag,
          tk,
          r: Number(it.r) || 0,
          rc: Number(it.rc) || 0,
          img: c.img || [],
          u: c.v ? `${url}${url.includes('?') ? '&' : '?'}variant=${c.v}` : url,
          sz: (c.sz || []).map((s) => [s[0], !!s[1], s[2], s[3], s[4]]),
          v: ['default'],
          o: {},
          f,
          ca: Number(it.ca) || 0,
          pi,
          ci,
          real: true,
        });
      });
    });

    /* Relevancy: the collection's order; colours mixed across products (round robin) or kept together. */
    let rel;
    if (cfg.relevance === 'grouped') {
      rel = records.slice().sort((a, b) => a.pi - b.pi || a.ci - b.ci);
    } else {
      const byProduct = new Map();
      records.forEach((r) => {
        if (!byProduct.has(r.pi)) byProduct.set(r.pi, []);
        byProduct.get(r.pi).push(r);
      });
      const queues = [...byProduct.keys()].sort((a, b) => a - b).map((k) => byProduct.get(k));
      rel = [];
      for (let round = 0; queues.some((q) => q.length > round); round += 1) {
        queues.forEach((q) => { if (q[round]) rel.push(q[round]); });
      }
    }
    rel.forEach((r, i) => {
      r.o.relevance = i + 1;
      r.o.price_low_to_high = i + 1;
      r.o.price_high_to_low = i + 1;
    });
    records.slice().sort((a, b) => b.ca - a.ca || a.o.relevance - b.o.relevance).forEach((r, i) => { r.o.newest = i + 1; });
    records.slice().sort((a, b) => b.d - a.d || a.o.relevance - b.o.relevance).forEach((r, i) => { r.o.highest_discount = i + 1; });

    const groups = cfg.groups.map(([attr, title]) => {
      let order = [];
      if (attr === 'collections') order = ptOrder;
      else if (attr === 'sizeInStock') order = SIZE_ORDER;
      else if (attr === 'price') order = cfg.ladder.map(([lo, hi]) => `${lo}-${hi}`);
      const known = labels[attr] || {};
      const values = uniq([...order, ...Object.keys(known)]);
      return {
        attr,
        title,
        options: values.map((value) => ({
          value,
          label: known[value] || (attr === 'sizeInStock' ? sizeLabel(value) : value),
        })),
      };
    });
    const facetKeys = groups.map((g) => g.attr);
    const titles = groups.map((g) => g.title);
    const sort = (key, id, label, extra = {}) => ({ key, id, label, view: 'default', facetable: facetKeys, groups: titles, ...extra });
    return {
      title: '',
      default_sort: 'relevance',
      facets: facetKeys,
      groups,
      sorts: [
        sort('sortLTH', 'price_low_to_high', this.label('sort-lth', 'Price: Low to High')),
        sort('sortHTL', 'price_high_to_low', this.label('sort-htl', 'Price: High to Low')),
        sort('relevance', 'relevance', this.label('sort-relevance', 'Relevancy')),
        sort('newest', 'newest', this.label('sort-newest', 'Newest')),
        sort('discountHTL', 'highest_discount', this.label('sort-discount', 'Discount: High to Low'), { discount: true }),
      ],
      price_buckets: { default: cfg.ladder },
      panel_limit: cfg.panelLimit,
      top10: raw.top10 || [],
      products: records,
    };
  }

  /* ---- state <-> URL */

  defaultSort() {
    return (this.data && this.data.default_sort) || 'relevance';
  }

  pageCount(total) {
    return Math.max(1, Math.ceil(total / this.perPage));
  }

  readUrl({ normalise }) {
    const params = new URLSearchParams(win.location.search);
    const sortKeys = new Set(this.data.sorts.map((s) => s.key));
    const sort = params.get(SORT_PARAM);
    const sortOk = sortKeys.has(sort);
    this.state.sort = sortOk ? sort : this.defaultSort();
    this.state.sel = {};
    this.state.order = [];
    const facetKeys = new Map(this.data.facets.map((k) => [k.toLowerCase(), k]));
    [...params.keys()].forEach((rawKey) => {
      if (rawKey === SORT_PARAM) {
        if (sortOk && !this.state.order.includes(SORT_PARAM)) this.state.order.push(SORT_PARAM);
        return;
      }
      const key = facetKeys.get(rawKey.toLowerCase());
      if (!key || this.state.sel[key]) return;
      const vals = uniq(params.getAll(rawKey).join(',').split(',').map((v) => v.trim().toLowerCase()).filter(Boolean));
      if (vals.length) {
        this.state.sel[key] = vals;
        this.state.order.push(key);
      }
    });
    const total = this.search(this.state.sel, this.sortDef()).length;
    const rawPage = params.get(PAGE_PARAM);
    let page = parseInt(rawPage, 10);
    const validPage = rawPage !== null && String(page) === rawPage && page >= 0 && page < this.pageCount(total);
    if (!validPage) page = 0;
    this.state.start = page;
    this.state.end = page;
    if (normalise) {
      const canonical = this.urlFor();
      const current = `${win.location.pathname}${win.location.search}`;
      if (decodeURIComponent(canonical) !== decodeURIComponent(current)) win.history.replaceState({ gsPlp: true }, '', canonical);
    }
  }

  urlFor({ page } = {}) {
    const params = new URLSearchParams();
    this.state.order.forEach((key) => {
      if (key === SORT_PARAM) {
        if (this.state.sort !== this.defaultSort()) params.set(SORT_PARAM, this.state.sort);
      } else if (this.state.sel[key] && this.state.sel[key].length) {
        params.set(key, this.state.sel[key].join(','));
      }
    });
    if (this.state.sort !== this.defaultSort() && !params.has(SORT_PARAM)) params.set(SORT_PARAM, this.state.sort);
    const p = page === undefined ? this.state.start : page;
    if (p > 0) params.set(PAGE_PARAM, String(p));
    this.keepParams(params);
    const qs = params.toString();
    return `${win.location.pathname}${qs ? `?${qs}` : ''}`;
  }

  /* One history entry per accepted change; the page param is replaced (not pushed) on Load More / Previous. */
  applyChange(mutate, { focus = null, closeSortSheet = false } = {}) {
    mutate();
    this.state.start = 0;
    this.state.end = 0;
    win.history.pushState({ gsPlp: true }, '', this.urlFor({ page: 0 }));
    this.renderAll({ keepFocus: focus });
    if (closeSortSheet && this.isOpen() && this.sortOnly) {
      this.pendingScroll = true;
      this.closePanel();
    } else if (this.isOpen()) {
      this.pendingScroll = true;
    } else {
      this.scrollToListing();
    }
  }

  onFormChange(event) {
    const input = event.target;
    if (input.name === SORT_PARAM) {
      const value = input.value;
      this.applyChange(() => {
        this.state.sort = value;
        this.state.order = this.state.order.filter((k) => k !== SORT_PARAM);
        this.state.order.push(SORT_PARAM);
      }, { focus: { name: input.name, value }, closeSortSheet: true });
      return;
    }
    const attr = input.dataset.attr;
    if (!attr) return;
    const value = input.value;
    const checked = input.checked;
    this.applyChange(() => {
      const current = this.state.sel[attr] || [];
      const next = checked ? uniq(current.concat(value)) : current.filter((v) => v !== value);
      if (next.length) {
        this.state.sel[attr] = next;
        if (!this.state.order.includes(attr)) this.state.order.push(attr);
      } else {
        delete this.state.sel[attr];
        this.state.order = this.state.order.filter((k) => k !== attr);
      }
    }, { focus: { name: input.name, value } });
  }

  onClientClick(event) {
    const t = event.target;
    const chip = t.closest('[data-gs-plp-chip]');
    if (chip) {
      event.preventDefault();
      const { attr, value } = chip.dataset;
      const chips = [...this.querySelectorAll('[data-gs-plp-chip]')];
      const index = chips.indexOf(chip);
      this.applyChange(() => {
        const next = (this.state.sel[attr] || []).filter((v) => v !== value);
        if (next.length) this.state.sel[attr] = next;
        else {
          delete this.state.sel[attr];
          this.state.order = this.state.order.filter((k) => k !== attr);
        }
      }, { focus: { chipIndex: index } });
      return;
    }
    const showMore = t.closest('[data-gs-plp-showmore]');
    if (showMore) {
      event.preventDefault();
      const attr = showMore.dataset.gsPlpShowmore;
      if (this.showAll.has(attr)) this.showAll.delete(attr);
      else this.showAll.add(attr);
      this.renderGroups({ showMore: attr });
      return;
    }
    const clearFilters = t.closest('[data-gs-plp-clear-filters]');
    if (clearFilters) {
      event.preventDefault();
      this.applyChange(() => {
        this.state.sel = {};
        this.state.order = this.state.order.filter((k) => k === SORT_PARAM);
      }, { focus: 'clear' });
      return;
    }
    const more = t.closest('[data-gs-plp-load-more]');
    if (more) { event.preventDefault(); this.loadMore({ focus: true }); return; }
    const prev = t.closest('[data-gs-plp-load-prev]');
    if (prev) { event.preventDefault(); this.loadPrevious(); return; }
    const link = t.closest('[data-gs-plp-demo-filter], a[data-gs-plp-link]');
    if (link) this.onFilterLink(event, link);
  }

  /* In-page filter links: tiles, promo tiles, header and SEO links such as "?collections=flare-leggings". */
  onFilterLink(event, link) {
    if (!this.state || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.button > 0) return;
    let params;
    if (link.dataset.gsPlpDemoFilter) {
      params = new URLSearchParams(link.dataset.gsPlpDemoFilter.trim());
    } else {
      const href = link.getAttribute('href') || '';
      const url = new URL(href, win.location.href);
      if (url.origin !== win.location.origin || url.pathname !== win.location.pathname) return;
      params = url.searchParams;
    }
    const facetKeys = new Map(this.data.facets.map((k) => [k.toLowerCase(), k]));
    const sel = {};
    const order = [];
    params.forEach((value, rawKey) => {
      const key = facetKeys.get(rawKey.toLowerCase());
      if (!key) return;
      const vals = value.split(',').map((v) => v.trim().toLowerCase()).filter(Boolean);
      if (!vals.length) return;
      sel[key] = uniq((sel[key] || []).concat(vals));
      if (!order.includes(key)) order.push(key);
    });
    const sortKey = params.get(SORT_PARAM);
    const sortOk = this.data.sorts.some((s) => s.key === sortKey);
    if (!order.length && !sortOk) return;
    event.preventDefault();
    this.applyChange(() => {
      this.state.sel = sel;
      this.state.order = order;
      if (sortOk) this.state.sort = sortKey;
      if (this.state.sort !== this.defaultSort()) this.state.order.push(SORT_PARAM);
    });
  }

  /* ---- search */

  sortDef() {
    return this.data.sorts.find((s) => s.key === this.state.sort) || this.data.sorts.find((s) => s.key === 'relevance');
  }

  buckets(view) {
    return this.data.price_buckets[view] || this.data.price_buckets.default || [];
  }

  /* Price ranges are half-open [lo, hi); a price equal to hi belongs to the next range when there is one. */
  valuesOf(p, attr, view) {
    if (attr === 'price') {
      const ladder = this.buckets(view);
      return ladder.filter(([lo, hi]) => p.p >= lo && (p.p < hi || (p.p === hi && !ladder.some(([l]) => l === hi))))
        .map(([lo, hi]) => `${lo}-${hi}`);
    }
    return p.f[attr] || [];
  }

  search(sel, sd) {
    const attrs = Object.keys(sel);
    if (attrs.some((a) => !sd.facetable.includes(a))) return [];
    const list = this.data.products.filter((p) => p.v.includes(sd.view)
      && attrs.every((a) => this.valuesOf(p, a, sd.view).some((v) => sel[a].includes(v))));
    const pos = (p) => (p.o && p.o[sd.id]) || 1e9;
    if (sd.id === 'price_low_to_high') return list.sort((a, b) => a.p - b.p || pos(a) - pos(b));
    if (sd.id === 'price_high_to_low') return list.sort((a, b) => b.p - a.p || pos(a) - pos(b));
    return list.sort((a, b) => pos(a) - pos(b));
  }

  optionLabel(attr, value) {
    if (attr === 'price') {
      const [lo, hi] = value.split('-');
      return `${this.money(lo)} - ${this.money(hi)}`;
    }
    const known = this.labels[attr] && this.labels[attr][value];
    if (known && known !== value) return known;
    if (attr === 'discountPercentage') return `${value}%`;
    if (attr === 'sizeInStock') return sizeLabel(value);
    if (attr === 'canonicalColour') return titleCase(value);
    return known || value;
  }

  /* ---- rendering */

  renderAll(opts = {}) {
    this.renderGroups(opts);
    this.renderChips();
    this.renderResults();
    this.restoreFocus(opts.keepFocus);
  }

  restoreFocus(keepFocus) {
    if (!keepFocus) return;
    let el = null;
    if (keepFocus === 'clear') {
      el = this.mq.matches
        ? this.panel.querySelector('.gs-plp-panel__desktop-head .gs-plp-panel__heading')
        : this.panel.querySelector('[data-gs-plp-panel-title]');
      if (el) el.setAttribute('tabindex', '-1');
      if (!this.mq.matches && !this.isOpen()) el = this.querySelector('[data-gs-plp-grid] .gs-plp-card__title-link, [data-gs-plp-grid] button');
    } else if (keepFocus.chipIndex !== undefined) {
      const chips = [...this.querySelectorAll('[data-gs-plp-chip]')];
      el = chips[Math.min(keepFocus.chipIndex, chips.length - 1)] || this.querySelector('[data-gs-plp-groups] .gs-plp-group__toggle');
    } else {
      el = [...this.form.querySelectorAll('input')].find((i) => i.name === keepFocus.name && i.value === keepFocus.value);
    }
    if (el) el.focus({ preventScroll: true });
  }

  renderGroups({ showMore } = {}) {
    const sd = this.sortDef();
    const sel = this.state.sel;
    const uid = this.id;
    const sortOpen = this.openState.has('sortBy') ? this.openState.get('sortBy') : true;
    const panelTitle = this.querySelector('[data-gs-plp-panel-title]');
    const sortLabel = (panelTitle && panelTitle.dataset.sort) || 'Sort By';
    const limit = this.data.panel_limit || 16;

    /* Discount sort only when discounted products are in the current results (or it is selected). */
    const relevance = this.data.sorts.find((s) => s.key === 'relevance') || sd;
    const hasDiscount = this.search(sel, relevance).some((p) => p.d > 0);
    const sorts = this.data.sorts.filter((s) => !s.discount || hasDiscount || s.key === this.state.sort);

    let html = `<div class="gs-plp-group" data-gs-plp-group="sortBy" data-gs-plp-sort-group>
      <h3 class="gs-plp-group__heading"><button type="button" class="gs-plp-group__toggle" aria-expanded="${sortOpen}" aria-controls="${uid}-g-sort">
        <span>${esc(sortLabel)}</span><span class="gs-plp-group__chevron">${ICON.chevron}</span></button></h3>
      <div class="gs-plp-group__body" id="${uid}-g-sort"${sortOpen ? '' : ' hidden'}>
      <fieldset class="gs-plp-group__fieldset"><legend class="gs-visually-hidden">${esc(sortLabel)}</legend>
      <ul class="gs-plp-group__list" role="list">
      ${sorts.map((s) => `<li><label class="gs-plp-opt gs-plp-opt--radio">
        <input type="radio" name="${SORT_PARAM}" value="${esc(s.key)}"${s.key === this.state.sort ? ' checked' : ''}>
        <span class="gs-plp-opt__box" aria-hidden="true"></span><span class="gs-plp-opt__label">${esc(s.label)}</span></label></li>`).join('')}
      </ul></fieldset></div></div>`;

    this.data.groups.forEach((g) => {
      const attr = g.attr;
      if (!sd.groups.includes(g.title) || !sd.facetable.includes(attr)) return;
      const others = {};
      Object.entries(sel).forEach(([a, v]) => { if (a !== attr) others[a] = v; });
      const base = this.search(others, sd);
      const counts = new Map();
      base.forEach((p) => this.valuesOf(p, attr, sd.view).forEach((v) => counts.set(v, (counts.get(v) || 0) + 1)));
      const selected = sel[attr] || [];
      selected.forEach((v) => { if (!counts.has(v)) counts.set(v, 0); });
      let values = [...counts.keys()];
      if (attr === 'price') {
        const order = this.buckets(sd.view).map(([lo, hi]) => `${lo}-${hi}`);
        values.sort((a, b) => order.indexOf(a) - order.indexOf(b));
      } else if (FIXED_ORDER.has(attr)) {
        const order = this.optionOrder[attr] || [];
        const idx = (v) => (order.indexOf(v) === -1 ? 999 : order.indexOf(v));
        values.sort((a, b) => idx(a) - idx(b) || (attr === 'discountPercentage' ? Number(a) - Number(b) : a.localeCompare(b)));
      } else {
        values.sort((a, b) => counts.get(b) - counts.get(a) || a.localeCompare(b));
      }
      if (!values.length) return;
      const expanded = this.showAll.has(attr);
      const hiddenCount = values.filter((v, i) => i >= limit && !selected.includes(v)).length;
      if (!expanded) values = values.filter((v, i) => i < limit || selected.includes(v));
      const open = this.openState.has(attr) ? this.openState.get(attr) : false;
      const isColour = attr === 'canonicalColour';
      const bodyId = `${uid}-g-${attr}`;
      html += `<div class="gs-plp-group" data-gs-plp-group="${esc(attr)}">
        <h3 class="gs-plp-group__heading"><button type="button" class="gs-plp-group__toggle" aria-expanded="${open}" aria-controls="${bodyId}">
          <span>${esc(g.title)}${selected.length ? ` <span class="gs-plp-group__active">(${selected.length})</span>` : ''}</span>
          <span class="gs-plp-group__chevron">${ICON.chevron}</span></button></h3>
        <div class="gs-plp-group__body" id="${bodyId}"${open ? '' : ' hidden'}>
        <fieldset class="gs-plp-group__fieldset"><legend class="gs-visually-hidden">${esc(g.title)}</legend>
        <ul class="gs-plp-group__list" role="list">
        ${values.map((v) => {
          const sw = isColour ? (SWATCH[v] || '') : '';
          return `<li><label class="gs-plp-opt${sw ? ' gs-plp-opt--swatch' : ''}">
            <input type="checkbox" name="${esc(attr)}" data-attr="${esc(attr)}" value="${esc(v)}"${selected.includes(v) ? ' checked' : ''}>
            <span class="gs-plp-opt__box" aria-hidden="true">${ICON.check}</span>
            ${sw ? `<span class="gs-plp-opt__swatch${v === 'white' ? ' is-light' : ''}" style="--swatch:${sw}" aria-hidden="true"></span>` : ''}
            <span class="gs-plp-opt__label">${esc(this.optionLabel(attr, v))}</span></label></li>`;
        }).join('')}
        </ul></fieldset>
        ${hiddenCount > 0 || expanded ? `<button type="button" class="gs-plp-group__more" data-gs-plp-showmore="${esc(attr)}" aria-expanded="${expanded}">${esc(expanded ? this.label('show-less', 'Show less') : fill(this.label('show-more', 'Show more ({n})'), { n: hiddenCount }))}</button>` : ''}
        </div></div>`;
    });

    const holder = this.querySelector('[data-gs-plp-groups]');
    holder.innerHTML = html;
    if (showMore) {
      const btn = holder.querySelector(`[data-gs-plp-showmore="${showMore}"]`);
      if (btn) btn.focus({ preventScroll: true });
    }
  }

  renderChips() {
    const holder = this.querySelector('[data-gs-plp-chips]');
    const chips = [];
    this.state.order.forEach((attr) => {
      (this.state.sel[attr] || []).forEach((value) => chips.push({ attr, value, label: this.optionLabel(attr, value) }));
    });
    if (holder) {
      holder.hidden = !chips.length;
      holder.innerHTML = chips.length ? `<ul class="gs-plp-chips__list" role="list">${chips.map((c) => `<li>
        <button type="button" class="gs-plp-chip" data-gs-plp-chip data-attr="${esc(c.attr)}" data-value="${esc(c.value)}"
          aria-label="${esc(fill(this.label('remove', 'Remove filter: {label}'), { label: c.label }))}">
          <span>${esc(c.label)}</span>${ICON.close}</button></li>`).join('')}</ul>` : '';
    }
    const active = chips.length > 0 || this.state.sort !== this.defaultSort();
    this.querySelectorAll('.gs-plp-panel [data-gs-plp-clear]').forEach((b) => { b.disabled = !active; });
  }

  imgUrl(src, width) {
    if (!src) return '';
    const clean = String(src).replace(/([?&])width=\d+(&?)/, (m, p, amp) => (amp ? p : '')).replace(/[?&]$/, '');
    return `${clean}${clean.includes('?') ? '&' : '?'}width=${width}`;
  }

  cardHtml(p, { badge = 0, eager = false } = {}) {
    const url = p.u || '#';
    const [img1, img2, ...extraImgs] = p.img || [];
    const sizes = '(min-width: 1440px) 20vw, (min-width: 1024px) 35vw, (min-width: 768px) 33vw, 50vw';
    const name = p.c ? `${p.t}, ${p.c}` : p.t;
    const imgTag = (img, cls, lazy, alt) => (img ? `<img class="gs-plp-card__img ${cls}" src="${this.imgUrl(img[0], 720)}"
      srcset="${[360, 540, 720, 900, 1200].map((w) => `${this.imgUrl(img[0], w)} ${w}w`).join(', ')}" sizes="${sizes}"
      width="${img[1] || 1200}" height="${img[2] || 1500}" alt="${esc(alt)}" loading="${lazy ? 'lazy' : 'eager'}" decoding="async">` : '');
    const rating = p.rc > 0 && p.r > 0 ? String(Math.round(p.r * 10) / 10).replace(/\.0$/, '') : '';
    const sub = [p.fit ? titleCase(p.fit) : '', p.c].filter(Boolean).join(' · ');
    const sale = p.cp && p.cp > p.p;
    const selectLabel = this.label('select-size', 'Select size');
    const addLabel = this.label('add', 'Add to bag');
    const quickLabel = this.label('quick-add', 'Quick add');
    let quick = '';
    let sizeRow = '';
    if (p.real) {
      const variants = (p.sz || []).map(([size, ok, id, price, compare]) => ({
        id, title: size, option1: size, option2: null, option3: null, available: ok, price, compare_at_price: compare || null,
      }));
      if (variants.some((v) => v.available)) {
        quick = `<gs-quick-add class="gs-plp-card__qa" data-gs-product-title="${esc(p.t)}" data-gs-product-url="${esc(url)}"
          data-gs-plp-sub="${esc(sub)}" data-gs-plp-tag="${esc(p.tag || '')}"
          data-gs-product-image="${img1 ? esc(this.imgUrl(img1[0], 240)) : ''}" data-gs-product-price="${p.pc}" data-gs-product-compare="${p.cpc}"
          data-gs-option-names="Size" data-gs-label-title="${esc(quickLabel)}" data-gs-label-select="${esc(selectLabel)}" data-gs-label-add="${esc(addLabel)}">
          <button type="button" class="gs-quick-add__trigger" aria-label="${esc(`${quickLabel}: ${name}`)}" aria-haspopup="dialog">${ICON.bagAdd}</button>
          <script type="application/json" data-gs-variants>${JSON.stringify(variants).replace(/</g, '\\u003c')}</script>
        </gs-quick-add>`;
        sizeRow = `<div class="gs-plp-card__sizes"><p class="gs-plp-card__sizes-label">${esc(selectLabel)}</p><div class="gs-plp-card__size-list">
          ${p.sz.map(([size, ok, id]) => `<button type="button" class="gs-plp-size" data-gs-plp-add="${esc(id)}"${ok ? '' : ' disabled'}
            aria-label="${esc(`${addLabel}: ${name}, ${size}`)}">${esc(sizeLabel(normSize(size)))}</button>`).join('')}
        </div></div>`;
      }
    } else {
      quick = `<div class="gs-plp-card__qa"><button type="button" class="gs-plp-card__qa-button" data-gs-plp-demo-add aria-label="${esc(`${quickLabel}: ${p.t}`)}">${ICON.bagAdd}</button></div>`;
      sizeRow = p.sz && p.sz.length ? `<div class="gs-plp-card__sizes"><p class="gs-plp-card__sizes-label">${esc(selectLabel)}</p><div class="gs-plp-card__size-list">
        ${p.sz.map(([size, ok]) => `<button type="button" class="gs-plp-size" data-gs-plp-demo-add${ok ? '' : ' disabled'}>${esc(size)}</button>`).join('')}
      </div></div>` : '';
    }
    return `<article class="gs-plp-card" data-gs-plp-card data-product-id="${esc(p.pid || p.id)}" data-handle="${esc(p.h)}"${p.c ? ` data-colour="${esc(p.c)}"` : ''}>
      <div class="gs-plp-card__media">
        <a class="gs-plp-card__frame" href="${esc(url)}" tabindex="-1" aria-hidden="true">
          ${imgTag(img1, 'gs-plp-card__img--primary', !eager, name)}${imgTag(img2, 'gs-plp-card__img--secondary', true, '')}${extraImgs.map((img) => imgTag(img, 'gs-plp-card__img--extra', true, '')).join('')}
        </a>
        ${badge ? `<span class="gs-plp-top10__badge">${badge}</span>` : ''}
        ${p.tag ? `<span class="gs-plp-card__tag gs-plp-card__tag--${esc(p.tk || 'default')}">${esc(p.tag)}</span>` : ''}
        <gs-wishlist-button class="gs-plp-card__wishlist" data-gs-product-id="${esc(p.pid || p.id)}">
          <button type="button" class="gs-wishlist gs-wishlist--card" aria-pressed="false" aria-label="${esc(`Save to wishlist: ${name}`)}">
            <span class="gs-wishlist__icon gs-wishlist__icon--outline">${ICON.heart}</span>
            <span class="gs-wishlist__icon gs-wishlist__icon--fill">${ICON.heartFill}</span>
          </button>
        </gs-wishlist-button>
        ${quick}
        ${sizeRow}
      </div>
      <div class="gs-plp-card__info">
        <a class="gs-plp-card__title-link" href="${esc(url)}"><h3 class="gs-plp-card__title">${esc(p.t)}</h3></a>
        ${rating ? `<span class="gs-plp-card__rating"><span class="gs-visually-hidden">Rated</span>${ICON.star}${rating}<span class="gs-visually-hidden"> out of 5</span></span>` : ''}
        ${sub ? `<p class="gs-plp-card__sub">${esc(sub)}</p>` : ''}
        <p class="gs-plp-card__price${sale ? ' is-sale' : ''}"><span>${sale ? '<span class="gs-visually-hidden">Sale price</span>' : ''}${this.money(p.p)}</span>${sale ? `<s><span class="gs-visually-hidden">Regular price</span>${this.money(p.cp)}</s>` : ''}</p>
      </div>
    </article>`;
  }

  cardsHtml(list, offset) {
    return list.map((p, i) => `<li data-card>${this.cardHtml(p, { eager: offset === 0 && i < 4 })}</li>`).join('');
  }

  currentList() {
    return this.search(this.state.sel, this.sortDef());
  }

  renderResults() {
    const list = this.currentList();
    this.list = list;
    const total = list.length;
    const per = this.perPage;
    const pages = this.pageCount(total);
    this.state.start = Math.min(this.state.start, pages - 1);
    this.state.end = Math.min(Math.max(this.state.end, this.state.start), pages - 1);
    const from = this.state.start * per;
    const to = Math.min((this.state.end + 1) * per, total);
    const grid = this.querySelector('[data-gs-plp-grid]');
    grid.removeAttribute('aria-busy');
    this.extraPromos = [];
    if (!total) {
      grid.innerHTML = `<li class="gs-plp-empty">
        <h2 class="gs-plp-empty__title">${esc(this.label('empty-title', 'No results found'))}</h2>
        <p>${esc(this.label('empty-text', 'Try removing some filters.'))}</p>
        <button type="button" class="gs-plp-pagination__more" data-gs-plp-clear-filters>${esc(this.label('clear-filters', 'Clear all filters'))}</button></li>`;
    } else {
      let html = this.cardsHtml(list.slice(from, to), from);
      if (this.state.start === 0 && this.promos.length) {
        const [first, ...rest] = this.promos;
        html += `<li class="gs-plp-grid__promo gs-plp-grid__promo--flow">${first.html}</li>`;
        this.extraPromos = rest;
      }
      grid.innerHTML = html;
      this.placeExtraPromos(grid);
    }
    this.fillTileImages(grid);
    this.renderPagination(total, from, to);
    this.setCounts(total);
    this.announce(fill(this.label('toolbar-count', '{n} products'), { n: total }));
    const title = this.querySelector('[data-gs-plp-title]');
    if (title && !title.textContent.trim() && this.data.title) title.textContent = this.data.title;
    win.requestAnimationFrame(() => this.checkAutoload());
  }

  placeExtraPromos(grid) {
    (this.extraPromos || []).forEach((promo) => {
      const cards = grid.querySelectorAll(':scope > li[data-card]');
      const before = cards[promo.position - 1];
      if (!before) return;
      const li = doc.createElement('li');
      li.className = 'gs-plp-grid__promo gs-plp-grid__promo--inline';
      li.innerHTML = promo.html;
      before.before(li);
    });
  }

  renderPagination(total, from, to) {
    const prev = this.querySelector('[data-gs-plp-prev]');
    if (prev) {
      prev.hidden = !(total && this.state.start > 0);
      prev.innerHTML = prev.hidden ? '' : `<button type="button" class="gs-plp-pagination__more gs-plp-pagination__more--secondary" data-gs-plp-load-prev>${esc(this.label('load-previous', 'Load Previous'))}</button>`;
    }
    const pag = this.querySelector('[data-gs-plp-pagination]');
    const hasMore = to < total;
    pag.innerHTML = total ? `${hasMore ? `<button type="button" class="gs-plp-pagination__more" data-gs-plp-load-more>${esc(this.label('load-more', 'Load More'))}</button>` : ''}
      <p class="gs-plp-pagination__text">${esc(fill(this.label('viewing', 'Viewing {from} - {to} of {total} products'), { from: from + 1, to, total }))}</p>` : '';
  }

  loadMore({ focus = false } = {}) {
    const list = this.list || this.currentList();
    const per = this.perPage;
    const total = list.length;
    if ((this.state.end + 1) * per >= total || this.loading) return;
    this.loading = true;
    this.state.end += 1;
    const from = this.state.end * per;
    const to = Math.min(from + per, total);
    const grid = this.querySelector('[data-gs-plp-grid]');
    const promo = grid.querySelector(':scope > .gs-plp-grid__promo--flow');
    const tmp = doc.createElement('ul');
    tmp.innerHTML = this.cardsHtml(list.slice(from, to), from);
    const firstNew = tmp.firstElementChild;
    if (promo) promo.before(...tmp.children);
    else grid.append(...tmp.children);
    this.renderPagination(total, this.state.start * per, to);
    win.history.replaceState({ gsPlp: true }, '', this.urlFor({ page: this.state.end }));
    if (focus && firstNew) {
      const link = firstNew.querySelector('.gs-plp-card__title-link');
      if (link) link.focus({ preventScroll: true });
    }
    this.announce(fill(this.label('viewing', 'Viewing {from} - {to} of {total} products'), { from: this.state.start * per + 1, to, total }));
    this.loading = false;
    win.requestAnimationFrame(() => this.checkAutoload());
  }

  loadPrevious() {
    if (this.state.start <= 0) return;
    const list = this.list || this.currentList();
    const per = this.perPage;
    const grid = this.querySelector('[data-gs-plp-grid]');
    const anchorCard = grid.querySelector(':scope > li[data-card]');
    const before = anchorCard ? anchorCard.getBoundingClientRect().top : 0;
    this.state.start -= 1;
    const from = this.state.start * per;
    const tmp = doc.createElement('ul');
    tmp.innerHTML = this.cardsHtml(list.slice(from, from + per), from);
    const lastNew = tmp.lastElementChild;
    grid.prepend(...tmp.children);
    if (this.state.start === 0 && this.promos.length && !grid.querySelector('.gs-plp-grid__promo--flow')) {
      const li = doc.createElement('li');
      li.className = 'gs-plp-grid__promo gs-plp-grid__promo--flow';
      li.innerHTML = this.promos[0].html;
      grid.append(li);
      this.fillTileImages(li);
    }
    const to = Math.min((this.state.end + 1) * per, list.length);
    this.renderPagination(list.length, from, to);
    if (anchorCard) {
      const delta = anchorCard.getBoundingClientRect().top - before;
      if (delta) win.scrollBy({ top: delta, behavior: 'auto' });
    }
    win.history.replaceState({ gsPlp: true }, '', this.urlFor({ page: this.state.start }));
    const target = this.querySelector('[data-gs-plp-load-prev]') || (lastNew && lastNew.querySelector('.gs-plp-card__title-link'));
    if (target) target.focus({ preventScroll: true });
  }

  setupAutoload() {
    this.sentinel = this.querySelector('[data-gs-plp-sentinel]');
    if (!this.sentinel || this.dataset.autoload === 'false' || !('IntersectionObserver' in win)) return;
    this.observer = new IntersectionObserver((entries) => {
      if (entries.some((e) => e.isIntersecting)) this.checkAutoload();
    }, { rootMargin: '0px 0px 300px 0px' });
    this.observer.observe(this.sentinel);
    /* Fast scrolls can jump past the sentinel without an intersection event. */
    let ticking = false;
    win.addEventListener('scroll', () => {
      if (ticking) return;
      ticking = true;
      win.setTimeout(() => { ticking = false; this.checkAutoload(); }, 200);
    }, { passive: true });
  }

  /* Auto-load only after the shopper has scrolled (so a short first screen does not load everything). */
  checkAutoload() {
    if (!this.observer || !this.sentinel || this.isOpen() || !this.list) return;
    if (win.scrollY < 200) return;
    const r = this.sentinel.getBoundingClientRect();
    const near = r.top < win.innerHeight + 300;
    if (near && (this.state.end + 1) * this.perPage < this.list.length) this.loadMore();
  }

  renderTop10() {
    const track = this.querySelector('[data-gs-plp-top10-track]');
    if (!track) return;
    const relevance = this.data.sorts.find((s) => s.key === 'relevance');
    const ranked = this.search({}, relevance);
    let picks = [];
    const handles = (this.data.top10 || []).filter(Boolean);
    if (handles.length && this.dataset.source === 'colourways') {
      const queues = handles.map((h) => ranked.filter((p) => p.h === h)).filter((q) => q.length);
      for (let round = 0; picks.length < 10 && queues.some((q) => q.length > round); round += 1) {
        queues.forEach((q) => { if (q[round] && picks.length < 10) picks.push(q[round]); });
      }
    } else {
      picks = handles.map((h) => this.byHandle.get(h)).filter(Boolean);
    }
    if (picks.length < 10) picks = picks.concat(ranked.filter((p) => !picks.includes(p))).slice(0, 10);
    const section = track.closest('[data-gs-plp-top10]');
    if (section) section.hidden = picks.length < 4;
    track.innerHTML = picks.map((p, i) => `<li class="gs-plp-top10__item">${this.cardHtml(p, { badge: i + 1, eager: i < 2 })}</li>`).join('');
    this.updateArrows(section);
  }

  /* Tiles / promos without an image use the first matching product image. */
  fillTileImages(root = this) {
    if (!this.data) return;
    const relevance = this.data.sorts.find((s) => s.key === 'relevance');
    root.querySelectorAll('[data-gs-plp-demo-image]').forEach((holder) => {
      if (holder.querySelector('img')) return;
      const sel = {};
      const facetKeys = new Map(this.data.facets.map((k) => [k.toLowerCase(), k]));
      new URLSearchParams(String(holder.dataset.gsPlpDemoImage || '').trim()).forEach((value, rawKey) => {
        const key = facetKeys.get(rawKey.toLowerCase());
        const vals = value.split(',').map((v) => v.trim().toLowerCase()).filter(Boolean);
        if (key && vals.length) sel[key] = vals;
      });
      const match = this.search(sel, relevance)[0];
      const index = parseInt(holder.dataset.gsPlpImageIndex, 10) || 0;
      const img = match && match.img && (match.img[index] || match.img[0]);
      if (!img) return;
      const im = doc.createElement('img');
      im.src = this.imgUrl(img[0], 900);
      im.srcset = [320, 480, 640, 960].map((w) => `${this.imgUrl(img[0], w)} ${w}w`).join(', ');
      im.sizes = '(min-width: 1024px) 25vw, 67vw';
      im.width = img[1] || 1200;
      im.height = img[2] || 1500;
      im.alt = '';
      im.loading = 'lazy';
      im.decoding = 'async';
      holder.prepend(im);
    });
  }
}

/* Quick-add sheet (built by gs-ui.js and shared with the product page): on this page it takes the reference
   layout - display-font title, tag + "Fit · Colour" line, full-width rows with a circled plus. */
const QA_PLUS = svg('<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>', 18);
function decorateQuickAdd(host, onPlp) {
  const sheet = doc.getElementById('gs-quick-add');
  if (!sheet) return;
  sheet.classList.toggle('gs-plp-qa', onPlp);
  if (!onPlp) return;
  const details = sheet.querySelector('.gs-quick-add__details');
  const title = sheet.querySelector('.gs-quick-add__title');
  if (details && !details.querySelector('.gs-plp-qa__tag') && host.dataset.gsPlpTag) {
    details.insertAdjacentHTML('afterbegin', `<span class="gs-plp-qa__tag">${esc(host.dataset.gsPlpTag)}</span>`);
  }
  if (title && !details.querySelector('.gs-plp-qa__sub') && host.dataset.gsPlpSub) {
    title.insertAdjacentHTML('afterend', `<p class="gs-plp-qa__sub">${esc(host.dataset.gsPlpSub)}</p>`);
  }
  sheet.querySelectorAll('.gs-quick-add__add:not(:disabled) svg').forEach((icon) => { icon.outerHTML = QA_PLUS; });
}
doc.addEventListener('click', (event) => {
  const trigger = event.target instanceof Element && event.target.closest('gs-quick-add button');
  if (!trigger) return;
  const host = trigger.closest('gs-quick-add');
  const onPlp = !!host.closest('gs-plp');
  /* gs-ui.js builds the sheet in the trigger's own click handler, which runs after this capture listener */
  win.requestAnimationFrame(() => decorateQuickAdd(host, onPlp));
}, true);

if (!customElements.get('gs-plp')) customElements.define('gs-plp', GsPlp);
