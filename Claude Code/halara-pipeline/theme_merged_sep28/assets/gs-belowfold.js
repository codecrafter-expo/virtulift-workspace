/*
  gs-belowfold.js
  Purpose : Behaviour for the below-the-fold sections of the GS-style PDP template:
            product information tabs, Get The Look carousel, collection card video and the
            lazily loaded tabbed recommendations. ES module, no dependencies, no build step.
  Owner   : BELOWFOLD
  Elements: <gs-product-tabs>   (sections/gs-product-tabs)   tab selection by event, SKU line, Size Guide prompt
            <gs-get-the-look>   (sections/gs-get-the-look)   carousel fallback wiring
            <gs-recommendations>(sections/gs-recommendations) lazy panels via the Section Rendering API
            <gs-autoplay-video> (Designed For media, feature cards, collection card) play/pause + IO autoplay
  Emits   : gs:sheet:open {id:'gs-size-guide'} (Size Guide prompt in the Description tab)
  Consumes: gs:tabs:select {id} (product tabs), gs:variant:change {variant, productId} (SKU line)
  Shared  : resolves assets/gs-ui.js at runtime (the module URL that gs-main-product loads) so the
            custom elements it defines are known before deciding on fallbacks, and uses its
            fetchSection when present. When <gs-tabs> / <gs-carousel> are not defined it wires a
            minimal tabs / carousel behaviour on the same markup hooks:
              tabs     : [role=tab][data-gs-tab=name] + [data-gs-tab-panel=name] (+ optional .gs-tabs__indicator)
              carousel : [data-gs-carousel-track] > [data-gs-carousel-slide], [data-gs-carousel-prev], [data-gs-carousel-next], [data-gs-carousel-nav]
  Globals : window.GS.belowfold { ui, selectTab, wireTabs, wireCarousel }
*/

const GS = (window.GS = window.GS || {});
const BF = (GS.belowfold = GS.belowfold || {});

const END_THRESHOLD = 15; // px: "at end" tolerance for carousel arrows
const DEFINE_WAIT = 1500; // ms: how long to wait for gs-ui's custom elements before wiring fallbacks

const reduceMotion = () =>
  typeof window.matchMedia === 'function' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const designMode = () => Boolean(window.Shopify && window.Shopify.designMode);
const toInt = (value, fallback) => {
  const n = parseInt(value, 10);
  return Number.isFinite(n) ? n : fallback;
};
const cssEscape = (value) =>
  window.CSS && typeof window.CSS.escape === 'function'
    ? window.CSS.escape(String(value))
    : String(value).replace(/["\\]/g, '\\$&');

function debounce(fn, wait) {
  let timer = 0;
  return function debounced(...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), wait);
  };
}

function readJSON(node) {
  if (!node) return null;
  try {
    return JSON.parse(node.textContent);
  } catch (error) {
    return null;
  }
}

/* ------------------------------------------------------------
   gs-ui bridge
   ------------------------------------------------------------ */

let uiPromise = null;

function loadUI() {
  if (uiPromise) return uiPromise;
  uiPromise = (async () => {
    const tag = document.querySelector('script[type="module"][src*="gs-ui"]');
    if (tag && tag.src) {
      try {
        const mod = await import(tag.src);
        if (mod) return mod;
      } catch (error) {
        /* gs-ui.js could not be resolved: local helpers are used */
      }
    }
    return GS;
  })().then((ui) => {
    BF.ui = ui;
    return ui;
  });
  return uiPromise;
}

/* Resolves true when the custom element is defined within `ms`, else false. */
function whenDefined(name, ms) {
  if (customElements.get(name)) return Promise.resolve(true);
  return Promise.race([
    customElements.whenDefined(name).then(() => true),
    new Promise((resolve) => setTimeout(() => resolve(Boolean(customElements.get(name))), ms))
  ]);
}

function emit(name, detail) {
  return document.dispatchEvent(new CustomEvent(name, { detail, bubbles: true, cancelable: true }));
}

function on(name, handler) {
  document.addEventListener(name, handler);
  return () => document.removeEventListener(name, handler);
}

function parseSectionHTML(input) {
  if (!input) return null;
  if (typeof input === 'string') {
    const doc = new DOMParser().parseFromString(input, 'text/html');
    return doc.querySelector('[id^="shopify-section-"]') || doc.body;
  }
  if (input.nodeType === 9) return input.querySelector('[id^="shopify-section-"]') || input.body;
  if (input.nodeType === 1 || input.nodeType === 11) return input;
  return null;
}

async function fetchSection(url, timeout) {
  const ui = BF.ui;
  if (ui && typeof ui.fetchSection === 'function') {
    const request = ui.fetchSection(url);
    // A rejection that lands after the timeout race has settled must not surface as unhandled
    if (request && typeof request.catch === 'function') request.catch(() => {});
    const result = await Promise.race([
      request,
      new Promise((resolve, reject) => setTimeout(() => reject(new Error('gs-belowfold: timeout')), timeout))
    ]);
    return parseSectionHTML(result);
  }
  const controller = typeof AbortController === 'function' ? new AbortController() : null;
  const timer = setTimeout(() => controller && controller.abort(), timeout);
  try {
    const response = await fetch(url, {
      headers: { Accept: 'text/html' },
      signal: controller ? controller.signal : undefined
    });
    if (!response.ok) throw new Error('gs-belowfold: HTTP ' + response.status);
    return parseSectionHTML(await response.text());
  } finally {
    clearTimeout(timer);
  }
}

/* ------------------------------------------------------------
   Tabs fallback (used only when <gs-tabs> from gs-ui.js is not defined)
   ------------------------------------------------------------ */

function getTabs(tabsEl) {
  return Array.from(tabsEl.querySelectorAll('[role="tab"]')).filter((tab) => tab.closest('gs-tabs') === tabsEl);
}

function panelFor(tabsEl, tab) {
  const id = tab.getAttribute('aria-controls');
  if (id) {
    const byId = tabsEl.querySelector('#' + cssEscape(id));
    if (byId) return byId;
  }
  const name = tab.dataset.gsTab;
  return name ? tabsEl.querySelector('[data-gs-tab-panel="' + cssEscape(name) + '"]') : null;
}

function updateIndicator(tabsEl) {
  const indicator = tabsEl.querySelector('.gs-tabs__indicator, [data-gs-tabs-indicator]');
  const selected = getTabs(tabsEl).find((tab) => tab.getAttribute('aria-selected') === 'true');
  if (!indicator || !selected) return;
  indicator.style.width = selected.offsetWidth + 'px';
  indicator.style.transform = 'translateX(' + selected.offsetLeft + 'px)';
  tabsEl.classList.add('is-ready');
}

function selectTab(tabsEl, tab, options = {}) {
  if (!tabsEl || !tab) return;
  getTabs(tabsEl).forEach((candidate) => {
    const isSelected = candidate === tab;
    candidate.setAttribute('aria-selected', isSelected ? 'true' : 'false');
    candidate.tabIndex = isSelected ? 0 : -1;
    const panel = panelFor(tabsEl, candidate);
    if (panel) panel.hidden = !isSelected;
  });
  const list = tab.closest('[role="tablist"]');
  if (list) {
    const left = tab.offsetLeft;
    const right = left + tab.offsetWidth;
    const behavior = reduceMotion() ? 'auto' : 'smooth';
    if (left < list.scrollLeft) list.scrollTo({ left, behavior });
    else if (right > list.scrollLeft + list.clientWidth) list.scrollTo({ left: right - list.clientWidth, behavior });
  }
  if (options.focus) tab.focus({ preventScroll: true });
  if (tabsEl.dataset.gsBfTabs === 'fallback') updateIndicator(tabsEl);
}

function wireTabs(tabsEl) {
  if (!tabsEl || tabsEl.dataset.gsBfTabs) return;
  tabsEl.dataset.gsBfTabs = 'fallback';

  tabsEl.addEventListener('click', (event) => {
    const tab = event.target.closest('[role="tab"]');
    if (tab && tabsEl.contains(tab) && tab.closest('gs-tabs') === tabsEl) selectTab(tabsEl, tab);
  });

  tabsEl.addEventListener('keydown', (event) => {
    const tab = event.target.closest('[role="tab"]');
    if (!tab || tab.closest('gs-tabs') !== tabsEl) return;
    const tabs = getTabs(tabsEl);
    const index = tabs.indexOf(tab);
    if (index < 0) return;
    let next = null;
    switch (event.key) {
      case 'ArrowRight':
        next = tabs[(index + 1) % tabs.length];
        break;
      case 'ArrowLeft':
        next = tabs[(index - 1 + tabs.length) % tabs.length];
        break;
      case 'Home':
        next = tabs[0];
        break;
      case 'End':
        next = tabs[tabs.length - 1];
        break;
      case 'Enter':
      case ' ':
        event.preventDefault();
        selectTab(tabsEl, tab);
        return;
      default:
        return;
    }
    event.preventDefault();
    if (next) next.focus();
  });

  if ('ResizeObserver' in window) {
    new ResizeObserver(debounce(() => updateIndicator(tabsEl), 40)).observe(tabsEl);
  }
  updateIndicator(tabsEl);
}

/* ------------------------------------------------------------
   Carousel fallback (used only when <gs-carousel> from gs-ui.js is not defined)
   ------------------------------------------------------------ */

function wireCarousel(carousel) {
  if (!carousel || carousel.dataset.gsBfCarousel) return;
  const track = carousel.querySelector('[data-gs-carousel-track], .gs-carousel__track');
  if (!track) return;
  carousel.dataset.gsBfCarousel = 'fallback';

  const prev = carousel.querySelector('[data-gs-carousel-prev]');
  const next = carousel.querySelector('[data-gs-carousel-next]');
  const nav = carousel.querySelector('[data-gs-carousel-nav], .gs-carousel__nav');
  const slides = () => Array.from(track.querySelectorAll('[data-gs-carousel-slide], .gs-carousel__slide'));
  const inset = () => parseFloat(getComputedStyle(track).paddingInlineStart) || 0;
  const slideStart = (slide) => slide.offsetLeft - track.offsetLeft - inset();

  const currentIndex = () => {
    const list = slides();
    let best = 0;
    let bestDistance = Infinity;
    list.forEach((slide, index) => {
      const distance = Math.abs(slideStart(slide) - track.scrollLeft);
      if (distance < bestDistance) {
        bestDistance = distance;
        best = index;
      }
    });
    return best;
  };

  const goTo = (index) => {
    const list = slides();
    if (!list.length) return;
    const target = Math.max(0, Math.min(index, list.length - 1));
    track.scrollTo({ left: slideStart(list[target]), behavior: reduceMotion() ? 'auto' : 'smooth' });
  };

  const sync = () => {
    const overflow = track.scrollWidth > track.clientWidth + 1;
    const atStart = track.scrollLeft <= 1;
    const atEnd = track.scrollLeft + track.clientWidth >= track.scrollWidth - END_THRESHOLD;
    if (prev) prev.setAttribute('aria-disabled', atStart ? 'true' : 'false');
    if (next) next.setAttribute('aria-disabled', atEnd ? 'true' : 'false');
    carousel.toggleAttribute('data-gs-overflowing', overflow);
    if (nav && carousel.dataset.gsArrows !== 'none') nav.hidden = !overflow;
    const active = currentIndex();
    slides().forEach((slide, index) => {
      if (index === active) slide.setAttribute('data-gs-active', 'true');
      else slide.removeAttribute('data-gs-active');
    });
  };

  if (prev) {
    prev.addEventListener('click', () => {
      if (prev.getAttribute('aria-disabled') === 'true') return;
      goTo(currentIndex() - 1);
    });
  }
  if (next) {
    next.addEventListener('click', () => {
      if (next.getAttribute('aria-disabled') === 'true') return;
      goTo(currentIndex() + 1);
    });
  }
  track.addEventListener('scroll', debounce(sync, 40), { passive: true });
  if ('ResizeObserver' in window) new ResizeObserver(debounce(sync, 40)).observe(track);
  sync();
}

/* ------------------------------------------------------------
   <gs-autoplay-video>
   Wraps one <video data-gs-video> and one <button data-gs-video-toggle>.
   Autoplays muted when within 200px of the viewport (unless data-gs-autoplay="false",
   reduced motion or the theme editor), pauses and mutes when it leaves, and keeps the
   button label / icon in sync (labels from data-gs-label-play / data-gs-label-pause).
   ------------------------------------------------------------ */

class GsAutoplayVideo extends HTMLElement {
  connectedCallback() {
    this.video = this.querySelector('video[data-gs-video]');
    this.button = this.querySelector('[data-gs-video-toggle]');
    if (!this.video) return;
    this.autoplay = this.dataset.gsAutoplay !== 'false';
    this.intent = this.autoplay && !reduceMotion() && !designMode();
    this.video.muted = true;
    this.video.defaultMuted = true;

    this.onMediaEvent = () => this.sync();
    ['play', 'pause', 'ended'].forEach((type) => this.video.addEventListener(type, this.onMediaEvent));

    this.onToggle = (event) => {
      event.preventDefault();
      event.stopPropagation();
      if (this.video.paused || this.video.ended) {
        this.intent = true;
        this.play();
      } else {
        this.intent = false;
        this.video.pause();
      }
    };
    if (this.button) this.button.addEventListener('click', this.onToggle);

    if ('IntersectionObserver' in window) {
      this.io = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              if (this.intent) this.play();
            } else if (!this.video.paused) {
              this.video.pause();
              this.video.muted = true;
            }
          });
        },
        { rootMargin: '200px 0px' }
      );
      this.io.observe(this);
    } else if (this.intent) {
      this.play();
    }
    this.sync();
  }

  disconnectedCallback() {
    if (this.io) this.io.disconnect();
    if (this.video) ['play', 'pause', 'ended'].forEach((type) => this.video.removeEventListener(type, this.onMediaEvent));
    if (this.button) this.button.removeEventListener('click', this.onToggle);
  }

  play() {
    const promise = this.video.play();
    if (promise && typeof promise.catch === 'function') {
      promise.catch(() => {
        this.intent = false;
        this.sync();
      });
    }
  }

  sync() {
    const playing = !this.video.paused && !this.video.ended;
    this.dataset.gsState = playing ? 'playing' : 'paused';
    if (!this.button) return;
    const label = playing ? this.button.dataset.gsLabelPause : this.button.dataset.gsLabelPlay;
    if (label) this.button.setAttribute('aria-label', label);
    const playIcon = this.button.querySelector('[data-gs-icon-play]');
    const pauseIcon = this.button.querySelector('[data-gs-icon-pause]');
    if (playIcon) playIcon.hidden = playing;
    if (pauseIcon) pauseIcon.hidden = !playing;
  }
}

/* ------------------------------------------------------------
   <gs-product-tabs>
   ------------------------------------------------------------ */

class GsProductTabs extends HTMLElement {
  connectedCallback() {
    this.productId = String(this.dataset.gsProductId || '');
    this.tabsEl = this.querySelector('gs-tabs');
    this.skuMap = readJSON(this.querySelector('[data-gs-sku-map]'));

    ready.then(async () => {
      if (this.tabsEl && !(await whenDefined('gs-tabs', DEFINE_WAIT))) wireTabs(this.tabsEl);
      const carousels = Array.from(this.querySelectorAll('gs-carousel'));
      if (carousels.length && !(await whenDefined('gs-carousel', DEFINE_WAIT))) carousels.forEach(wireCarousel);
    });

    this.offSelect = on('gs:tabs:select', (event) => this.onSelect(event));
    this.offVariant = on('gs:variant:change', (event) => this.onVariant(event));

    // Size Guide prompt: gs-sheet consumes gs:sheet:open {id, trigger}; trigger = focus return target
    this.onClick = (event) => {
      const button = event.target.closest('[data-gs-bf-size-guide]');
      if (!button || !this.contains(button)) return;
      event.preventDefault();
      emit('gs:sheet:open', { id: button.dataset.gsBfSizeGuide || 'gs-size-guide', trigger: button });
    };
    this.addEventListener('click', this.onClick);
  }

  disconnectedCallback() {
    if (this.offSelect) this.offSelect();
    if (this.offVariant) this.offVariant();
    this.removeEventListener('click', this.onClick);
  }

  /* gs:tabs:select {id, focus} — id is the panel name: designed-for | description | features.
     gs-ui's <gs-tabs> consumes the same event itself; this handler only acts when the tab is
     still unselected afterwards (gs-tabs absent) or when the section is in single-tab mode. */
  onSelect(event) {
    const detail = event.detail || {};
    if (!detail.id) return;
    const tab = this.querySelector('[role="tab"][data-gs-tab="' + cssEscape(detail.id) + '"]');
    if (tab) {
      if (tab.getAttribute('aria-selected') === 'true') return;
      if (this.tabsEl && typeof this.tabsEl.select === 'function') this.tabsEl.select(tab, { focus: !!detail.focus });
      else selectTab(this.tabsEl, tab, { focus: !!detail.focus });
      return;
    }
    // Single-tab mode: the panel is a region without a tab button
    const panel = this.querySelector('[data-gs-tab-panel="' + cssEscape(detail.id) + '"]');
    if (panel && detail.focus) panel.focus({ preventScroll: true });
  }

  /* gs:variant:change {variant, productId} — keeps the "SKU:" line in sync */
  onVariant(event) {
    const detail = event.detail || {};
    if (detail.productId && this.productId && String(detail.productId) !== this.productId) return;
    const skuNode = this.querySelector('[data-gs-sku]');
    const line = this.querySelector('[data-gs-sku-line]');
    if (!skuNode || !line) return;
    const variant = detail.variant;
    if (!variant) return;
    let sku = variant.sku;
    if (!sku && this.skuMap) sku = this.skuMap[String(variant.id)];
    if (sku) {
      skuNode.textContent = sku;
      line.hidden = false;
    } else {
      line.hidden = true;
    }
  }
}

/* ------------------------------------------------------------
   <gs-get-the-look>
   ------------------------------------------------------------ */

class GsGetTheLook extends HTMLElement {
  connectedCallback() {
    ready.then(async () => {
      const carousel = this.querySelector('gs-carousel');
      if (carousel && !(await whenDefined('gs-carousel', DEFINE_WAIT))) wireCarousel(carousel);
    });
  }
}

/* ------------------------------------------------------------
   <gs-recommendations>
   Tabs carry data-gs-recs-url (Section Rendering API URL), data-gs-recs-source
   ("api" | "collection"), data-gs-list (analytics list name) and data-gs-load
   ("approach" = fetch when the section is within data-gs-margin px; "select" = fetch on
   first selection). Responses contain [data-gs-recs-response] > [data-gs-recs-grid] > li.
   ------------------------------------------------------------ */

class GsRecommendations extends HTMLElement {
  connectedCallback() {
    this.sectionRoot = this.closest('[data-gs-section-type="gs-recommendations"]') || this;
    this.productId = String(this.dataset.gsProductId || '');
    this.max = toInt(this.dataset.gsMax, 8);
    this.collectionMin = toInt(this.dataset.gsCollectionMin, 4);
    this.margin = toInt(this.dataset.gsMargin, 600);
    this.timeout = toInt(this.dataset.gsTimeout, 8000);
    this.excludeCurrent = this.dataset.gsExcludeCurrent === 'true';
    this.onlyTag = String(this.dataset.gsOnlyTag || '').trim().toLowerCase();
    this.tabsEl = this.querySelector('gs-tabs');
    this.tablist = this.querySelector('[role="tablist"]');
    this.heading = this.querySelector('[data-gs-recs-heading]');
    this.sources = new Map();
    this.started = false;

    this.querySelectorAll('[role="tab"][data-gs-recs-url]').forEach((tab) => {
      const name = tab.dataset.gsTab;
      const panel = name
        ? this.querySelector('[data-gs-recs-panel][data-gs-tab-panel="' + cssEscape(name) + '"]')
        : null;
      if (!name || !panel) return;
      this.sources.set(name, {
        name,
        tab,
        panel,
        url: tab.dataset.gsRecsUrl,
        fallback: tab.dataset.gsRecsFallback || '',
        kind: tab.dataset.gsRecsSource || 'api',
        list: tab.dataset.gsList || '',
        load: tab.dataset.gsLoad || 'select',
        state: 'idle',
        promise: null
      });
    });

    if (!this.sources.size) {
      this.hideAll();
      return;
    }

    ready.then(async () => {
      if (this.tabsEl && !(await whenDefined('gs-tabs', DEFINE_WAIT))) wireTabs(this.tabsEl);
    });

    // Load a panel the first time its tab becomes selected (works with gs-ui's gs-tabs or the fallback)
    this.observer = new MutationObserver((records) => {
      records.forEach((record) => {
        const tab = record.target;
        if (tab.getAttribute('aria-selected') === 'true') this.onTabSelected(tab.dataset.gsTab);
      });
    });
    this.sources.forEach((source) => this.observer.observe(source.tab, { attributes: true, attributeFilter: ['aria-selected'] }));

    if ('IntersectionObserver' in window) {
      this.io = new IntersectionObserver(
        (entries) => {
          if (entries.some((entry) => entry.isIntersecting)) {
            this.io.disconnect();
            this.io = null;
            this.approach();
          }
        },
        { rootMargin: this.margin + 'px 0px' }
      );
      this.io.observe(this);
    } else {
      this.approach();
    }
  }

  disconnectedCallback() {
    if (this.io) this.io.disconnect();
    if (this.observer) this.observer.disconnect();
  }

  selectedSource() {
    for (const source of this.sources.values()) {
      if (source.tab.getAttribute('aria-selected') === 'true') return source;
    }
    return null;
  }

  approach() {
    if (this.started) return;
    this.started = true;
    const selected = this.selectedSource();
    const loads = [];
    this.sources.forEach((source) => {
      if (source.load === 'approach' || source === selected) loads.push(this.load(source));
    });
    Promise.all(loads).then(() => this.settle());
  }

  onTabSelected(name) {
    const source = this.sources.get(name);
    if (!source || source.state !== 'idle') return;
    this.load(source).then(() => this.settle());
  }

  load(source) {
    if (source.promise) return source.promise;
    source.state = 'loading';
    source.panel.dataset.gsState = 'loading';
    source.promise = (async () => {
      const fetchItems = async (url) => {
        try {
          const fragment = await fetchSection(url, this.timeout);
          let response = null;
          if (fragment) {
            response =
              typeof fragment.matches === 'function' && fragment.matches('[data-gs-recs-response]')
                ? fragment
                : fragment.querySelector('[data-gs-recs-response]');
          }
          return response ? Array.from(response.querySelectorAll('[data-gs-recs-grid] > li')) : [];
        } catch (error) {
          return [];
        }
      };
      // Tag-restricted template (e.g. Gymshark demos only): drop anything without the tag, on every tab
      const needle = '|' + this.onlyTag + '|';
      const tagged = (list) => (this.onlyTag ? list.filter((item) => String(item.dataset.gsTags || '').includes(needle)) : list);
      const notCurrent = (list) => (this.productId ? list.filter((item) => String(item.dataset.gsProductId) !== this.productId) : list);
      let items = tagged(await fetchItems(source.url));
      if (this.excludeCurrent && source.kind === 'collection') items = notCurrent(items);
      // API source with nothing left after the tag filter: use the tab's collection fallback
      if (!items.length && source.fallback) items = notCurrent(tagged(await fetchItems(source.fallback)));
      items = items.slice(0, this.max);
      const min = source.kind === 'collection' ? this.collectionMin : 1;
      if (items.length < min) {
        this.removeSource(source);
        return;
      }
      const grid = document.createElement('ul');
      grid.className = 'gs-card-grid gs-bf-recs__grid';
      grid.setAttribute('role', 'list');
      grid.setAttribute('data-gs-recs-grid', '');
      grid.setAttribute('data-gs-list', source.list);
      items.forEach((item, index) => {
        const position = String(index + 1);
        item.dataset.gsPosition = position;
        item.querySelectorAll('[data-gs-position]').forEach((node) => {
          node.dataset.gsPosition = position;
        });
        item.querySelectorAll('[data-gs-list]').forEach((node) => {
          node.dataset.gsList = source.list;
        });
        // The live theme's scroll-reveal (theme.js Motion) only scans nodes present at boot:
        // anything injected later that carries data-reveal must be marked revealed by hand.
        item.querySelectorAll('[data-reveal]').forEach((node) => node.classList.add('is-revealed'));
        grid.appendChild(item);
      });
      source.panel.replaceChildren(grid);
      source.panel.dataset.gsState = 'ready';
      source.state = 'ready';
    })();
    return source.promise;
  }

  removeSource(source) {
    const wasSelected = source.tab.getAttribute('aria-selected') === 'true';
    source.state = 'removed';
    source.tab.remove();
    source.panel.remove();
    this.sources.delete(source.name);
    const tabsEl = this.tabsEl;
    if (tabsEl) {
      // gs-ui's <gs-tabs> caches its tab buttons at connect: drop the detached one so arrow-key
      // navigation never targets it (refresh() is used when the element offers one).
      if (typeof tabsEl.refresh === 'function') tabsEl.refresh();
      else if (Array.isArray(tabsEl.tabs)) tabsEl.tabs = tabsEl.tabs.filter((tab) => tab.isConnected);
    }
    if (wasSelected) {
      const next = this.sources.values().next().value;
      if (next) this.select(next);
    } else if (tabsEl) {
      // Re-apply the current selection so the underline indicator is measured against the new layout
      const current = this.selectedSource();
      if (current && typeof tabsEl.select === 'function') tabsEl.select(current.tab);
      else if (tabsEl.dataset.gsBfTabs === 'fallback') updateIndicator(tabsEl);
    }
  }

  /* Programmatic selection without moving focus (a removed source may be swapped at load time) */
  select(source) {
    if (this.tabsEl && typeof this.tabsEl.select === 'function') this.tabsEl.select(source.tab);
    if (source.tab.getAttribute('aria-selected') !== 'true') selectTab(this.tabsEl, source.tab);
  }

  hideAll() {
    this.sectionRoot.hidden = true;
    this.setAttribute('aria-busy', 'false');
  }

  settle() {
    const remaining = Array.from(this.sources.values());
    if (!remaining.length) {
      this.hideAll();
      return;
    }
    if (!this.selectedSource()) this.select(remaining[0]);
    const loading = remaining.some((source) => source.state === 'loading');
    this.setAttribute('aria-busy', loading ? 'true' : 'false');
    const undecided = remaining.some(
      (source) => source.state === 'loading' || (source.state === 'idle' && source.load === 'approach')
    );
    if (!undecided && remaining.length === 1) this.applySingle(remaining[0]);
  }

  /* One qualifying source: show its label as the visible heading instead of a one-tab tablist */
  applySingle(source) {
    if (this.dataset.gsSingle === 'true') return;
    this.dataset.gsSingle = 'true';
    if (this.heading) {
      this.heading.textContent = source.tab.textContent.trim();
      this.heading.classList.remove('gs-sr-only');
      source.panel.setAttribute('aria-labelledby', this.heading.id);
    }
    source.panel.setAttribute('role', 'region');
    if (this.tablist) this.tablist.hidden = true;
  }
}

/* ------------------------------------------------------------
   Boot
   ------------------------------------------------------------ */

const ready = loadUI();

const define = (name, ctor) => {
  if (!customElements.get(name)) customElements.define(name, ctor);
};

define('gs-autoplay-video', GsAutoplayVideo);
define('gs-product-tabs', GsProductTabs);
define('gs-get-the-look', GsGetTheLook);
define('gs-recommendations', GsRecommendations);

BF.selectTab = selectTab;
BF.wireTabs = wireTabs;
BF.wireCarousel = wireCarousel;

export { selectTab, wireTabs, wireCarousel };
