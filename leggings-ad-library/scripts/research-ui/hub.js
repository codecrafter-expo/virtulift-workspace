/* Research workspace shell. The source pages are presented without restyling. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const PAGE_SIZE = 50;
  const RECENT_KEY = 'leggings-research-recent-v1';
  const base = new URL('./', window.location.href);
  const state = { manifest: null, files: [], byPath: new Map(), sections: [], current: '', query: '', kind: '', page: 0, mode: 'home', recent: [] };
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const number = (value) => Number.isFinite(Number(value)) ? Number(value).toLocaleString('en-US') : '—';
  const bytes = (value) => {
    if (!Number.isFinite(Number(value))) return '';
    const amount = Number(value);
    return amount < 1024 ? `${amount} B` : amount < 1048576 ? `${(amount / 1024).toFixed(1)} KB` : `${(amount / 1048576).toFixed(1)} MB`;
  };
  function validPath(path) {
    return typeof path === 'string' && path.length > 0 && !/^[\/\\]/.test(path) && !/[\\?#\u0000-\u001f]/.test(path) && !path.split('/').some((part) => part === '..' || part === '.' || part === '');
  }
  function extension(path) { return (path.split('/').pop().split('.').pop() || '').toLowerCase(); }
  function fileTitle(file) { return file.title || file.path.split('/').pop(); }
  function kindLabel(file) { return String(file.kind || extension(file.path) || 'file').toUpperCase(); }
  function fileUrl(path) {
    if (!state.byPath.has(path)) throw new Error('This path is not in the research manifest.');
    if (/^(html?|png|jpe?g|gif|webp|svg|avif|bmp|ico|pdf|mp4|webm|mov|mp3|wav|ogg)$/i.test(extension(path))) {
      return new URL(`workspace/${path.split('/').map(encodeURIComponent).join('/')}`, base).href;
    }
    const url = new URL('reader.html', base);
    url.searchParams.set('file', path);
    return url.href;
  }
  function notifyParent(path) {
    if (window.parent !== window) window.parent.postMessage({ type: 'research-location', path }, window.location.origin);
  }
  function setHash(value, replace = false) {
    const hash = value ? `#${encodeURIComponent(value)}` : '';
    if (window.location.hash !== hash) window.history[replace ? 'replaceState' : 'pushState'](null, '', `${window.location.pathname}${window.location.search}${hash}`);
  }
  function closeSidebar() {
    document.body.classList.remove('sidebar-open');
    $('sidebar-backdrop').hidden = true;
    $('open-sidebar').setAttribute('aria-expanded', 'false');
    $('research-sidebar').removeAttribute('role');
    $('research-sidebar').removeAttribute('aria-modal');
  }
  function updateSidebar() {
    const home = state.mode === 'home';
    $('home-button').classList.toggle('current', home);
    if (home) $('home-button').setAttribute('aria-current', 'page'); else $('home-button').removeAttribute('aria-current');
    $('browse-button').classList.toggle('current', state.mode === 'files');
    document.querySelectorAll('[data-research-path]').forEach((link) => {
      const selected = state.mode === 'document' && link.dataset.researchPath === state.current;
      link.classList.toggle('current', selected);
      if (selected) { link.setAttribute('aria-current', 'page'); const details = link.closest('details'); if (details) details.open = true; }
      else link.removeAttribute('aria-current');
    });
  }
  function show(mode) {
    state.mode = mode;
    $('overview').hidden = mode !== 'home';
    $('file-browser').hidden = mode !== 'files';
    $('document-view').hidden = mode !== 'document';
    $('document-actions').hidden = mode !== 'document';
    $('load-error').hidden = true;
    updateSidebar();
  }
  function openHome(replace = false) {
    state.current = '';
    show('home');
    $('view-eyebrow').textContent = 'THE RESEARCH HOME';
    $('view-title').textContent = 'Start here';
    document.title = 'Research workspace · Leggings Ad Library';
    setHash('', replace);
    notifyParent('');
    closeSidebar();
  }
  function remember(path) {
    state.recent = [path, ...state.recent.filter((value) => value !== path)].slice(0, 7);
    try { localStorage.setItem(RECENT_KEY, JSON.stringify(state.recent)); } catch (_) { /* Private browsing can disable storage. */ }
    renderRecent();
  }
  function describeDocument(path) {
    const file = state.byPath.get(path);
    state.current = path;
    $('view-eyebrow').textContent = file.group || 'RESEARCH DOCUMENT';
    $('view-title').textContent = fileTitle(file);
    $('document-path').textContent = path;
    $('document-kind').textContent = kindLabel(file);
    $('document-frame').title = fileTitle(file);
    $('open-full-page').href = fileUrl(path);
    document.title = `${fileTitle(file)} · Research workspace`;
    updateSidebar();
  }
  function openDocument(path, options = {}) {
    if (!state.byPath.has(path)) {
      openHome(true);
      $('load-error').textContent = 'That document is not in this research snapshot. Use the complete file index to find the available version.';
      $('load-error').hidden = false;
      return;
    }
    show('document');
    describeDocument(path);
    setHash(path, Boolean(options.replace));
    if (!options.fromFrame) {
      $('frame-loading').hidden = false;
      $('document-frame').src = fileUrl(path);
      window.scrollTo(0, 0);
    }
    remember(path);
    notifyParent(path);
    closeSidebar();
    $('announcement').textContent = `Opened ${fileTitle(state.byPath.get(path))}.`;
  }
  function documentLink(path, label, className = '') {
    const link = el('a', className, label);
    link.href = `#${encodeURIComponent(path)}`;
    link.dataset.researchPath = path;
    link.addEventListener('click', (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      openDocument(path);
    });
    return link;
  }
  function renderRecent() {
    const recent = state.recent.filter((path) => state.byPath.has(path));
    $('recent-section').hidden = recent.length === 0;
    $('recent-home').hidden = recent.length === 0;
    $('recent-items').replaceChildren();
    $('recent-home-items').replaceChildren();
    recent.slice(0, 5).forEach((path) => {
      const file = state.byPath.get(path);
      const link = documentLink(path, fileTitle(file));
      link.title = path;
      $('recent-items').append(link);
      $('recent-home-items').append(documentLink(path, fileTitle(file), 'recent-chip'));
    });
    updateSidebar();
  }
  function renderSections() {
    $('section-navigation').replaceChildren();
    $('section-cards').replaceChildren();
    state.sections.forEach((section, index) => {
      const items = (section.items || []).filter((item) => state.byPath.has(item.path));
      if (!items.length) return;
      const details = el('details', 'section-nav');
      details.open = index < 3;
      details.append(el('summary', '', section.title || section.id));
      const links = el('div', 'section-links');
      const card = el('section', 'section-card');
      card.append(el('h3', '', section.title || section.id));
      if (section.description) card.append(el('p', '', section.description));
      const list = el('ul');
      items.forEach((item) => {
        const label = item.label || fileTitle(state.byPath.get(item.path));
        links.append(documentLink(item.path, label));
        const li = el('li');
        const link = documentLink(item.path, '');
        link.append(el('span', '', label), el('span', '', '↗'));
        if (item.description) link.title = item.description;
        li.append(link);
        list.append(li);
      });
      details.append(links);
      $('section-navigation').append(details);
      card.append(list);
      $('section-cards').append(card);
    });
  }
  function renderOverview() {
    const counts = state.manifest.counts || {};
    const metrics = [[counts.reviews, 'Amazon reviews'], [counts.supplierReviews, 'Supplier reviews'], [counts.ads, 'Ad records reviewed'], [counts.images, 'Image files'], [counts.html, 'Interactive pages'], [counts.files ?? state.files.length, 'Files in this workspace']];
    $('metric-grid').replaceChildren(...metrics.map(([value, label]) => {
      const metric = el('div', 'metric');
      metric.append(el('strong', '', number(value)), el('span', '', label));
      return metric;
    }));
    const starts = [
      ['landing-page-copy/index.html', 'The landing-page copy', 'The complete draft, phrase-by-phrase reasoning, Schwartz journey audit, and next decisions.', 'Open the copy workbench'],
      ['evidence-explorer.html', 'Explore the evidence', 'Follow the customer observations back to the sources and the competing explanations.', 'Explore the findings'],
      ['decision-dossier/ad-audit/ad-review-browser.html', 'Read the market’s ads', 'Search the captured ad copy and its review notes alongside the original ad library.', 'Open the copy review']
    ].filter(([path]) => state.byPath.has(path));
    if (!starts.length) state.sections.flatMap((section) => section.items || []).filter((item) => state.byPath.has(item.path)).slice(0, 3).forEach((item) => starts.push([item.path, item.label, item.description || 'Open the original research document and follow its connected sources.', 'Open document']));
    $('start-cards').replaceChildren(...starts.map(([path, title, description, action], index) => {
      const card = documentLink(path, '', 'start-card');
      card.append(el('span', 'card-number', `0${index + 1}`), el('h3', '', title), el('p', '', description));
      const link = el('span', 'card-link', action);
      link.append(el('span', '', '↗'));
      card.append(link);
      return card;
    }));
    const date = String(state.manifest.sourceDate || state.manifest.snapshot || 'Saved research snapshot');
    $('snapshot-date').textContent = date;
    $('snapshot-pill').textContent = `Snapshot · ${date}`;
    $('file-count').textContent = number(state.files.length);
  }
  function openFiles(query = state.query, options = {}) {
    state.current = '';
    state.query = query;
    if (!options.keepPage) state.page = 0;
    show('files');
    $('view-eyebrow').textContent = 'ALL SECTIONS · ALL PATHS';
    $('view-title').textContent = 'Complete file index';
    document.title = 'All research files · Research workspace';
    $('sidebar-query').value = state.query;
    $('file-query').value = state.query;
    setHash('@files', Boolean(options.replace));
    notifyParent('@files');
    renderFiles();
    if (options.closeSidebar !== false) closeSidebar();
  }
  function renderFiles() {
    const terms = state.query.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const matches = state.files.filter((file) => (!state.kind || file._kind === state.kind) && terms.every((term) => file._search.includes(term)));
    const pages = Math.max(1, Math.ceil(matches.length / PAGE_SIZE));
    state.page = Math.min(state.page, pages - 1);
    const first = state.page * PAGE_SIZE;
    $('results-title').textContent = terms.length ? 'Search results' : 'All research files';
    $('result-count').textContent = `${number(matches.length)} ${matches.length === 1 ? 'file' : 'files'}${terms.length ? ` matching “${state.query.trim()}”` : ' across the entire saved workflow'}.`;
    const results = matches.slice(first, first + PAGE_SIZE).map((file) => {
      const link = documentLink(file.path, '', 'file-result');
      const body = el('div');
      body.append(el('h3', '', fileTitle(file)), el('code', '', file.path));
      link.append(el('span', 'kind-icon', extension(file.path).slice(0, 6)), body, el('span', 'file-size', bytes(file.bytes)));
      return link;
    });
    if (!results.length) {
      const empty = el('div', 'empty-state');
      empty.append(el('h3', '', 'No files match this search'), el('p', '', 'Try a shorter phrase, a folder name, or another file type.'));
      results.push(empty);
    }
    $('file-results').replaceChildren(...results);
    $('previous-page').disabled = state.page === 0;
    $('next-page').disabled = state.page >= pages - 1;
    $('page-label').textContent = matches.length ? `${number(first + 1)}–${number(Math.min(first + PAGE_SIZE, matches.length))} of ${number(matches.length)} · Page ${state.page + 1} of ${pages}` : 'No results';
  }
  function pathFromFrame() {
    try {
      const url = new URL($('document-frame').contentWindow.location.href);
      if (url.origin !== window.location.origin) return null;
      if (url.pathname === new URL('reader.html', base).pathname) return url.searchParams.get('file');
      const prefix = new URL('workspace/', base).pathname;
      if (url.pathname.startsWith(prefix)) return url.pathname.slice(prefix.length).split('/').map(decodeURIComponent).join('/');
    } catch (_) { /* A source link can leave the same-origin mirror. */ }
    return null;
  }
  function readHash() {
    let path;
    try { path = decodeURIComponent(window.location.hash.slice(1)); } catch (_) { path = '__invalid_hash__'; }
    if (path.startsWith('file=')) path = path.slice(5);
    if (path === '@files') openFiles(state.query, { replace: true });
    else if (path) openDocument(path, { replace: true });
    else openHome(true);
  }
  function wireEvents() {
    const browseAll = () => { state.kind = ''; $('kind-filter').value = ''; openFiles(''); };
    $('home-button').addEventListener('click', () => openHome());
    $('brand-home').addEventListener('click', (event) => { event.preventDefault(); openHome(); });
    $('browse-button').addEventListener('click', browseAll);
    $('browse-from-home').addEventListener('click', browseAll);
    $('sidebar-query').addEventListener('input', (event) => { state.kind = ''; $('kind-filter').value = ''; openFiles(event.target.value, { replace: true, closeSidebar: false }); });
    $('sidebar-query').addEventListener('keydown', (event) => { if (event.key === 'Enter') { closeSidebar(); $('file-query').focus(); } });
    $('file-query').addEventListener('input', (event) => openFiles(event.target.value, { replace: true }));
    $('kind-filter').addEventListener('change', (event) => { state.kind = event.target.value; state.page = 0; renderFiles(); });
    $('clear-search').addEventListener('click', () => { state.kind = ''; $('kind-filter').value = ''; openFiles(''); $('file-query').focus(); });
    $('previous-page').addEventListener('click', () => { state.page--; renderFiles(); $('file-browser').scrollIntoView({ block: 'start' }); });
    $('next-page').addEventListener('click', () => { state.page++; renderFiles(); $('file-browser').scrollIntoView({ block: 'start' }); });
    $('open-sidebar').addEventListener('click', () => { document.body.classList.add('sidebar-open'); $('sidebar-backdrop').hidden = false; $('open-sidebar').setAttribute('aria-expanded', 'true'); $('research-sidebar').setAttribute('role', 'dialog'); $('research-sidebar').setAttribute('aria-modal', 'true'); $('close-sidebar').focus(); });
    $('close-sidebar').addEventListener('click', () => { closeSidebar(); $('open-sidebar').focus(); });
    $('sidebar-backdrop').addEventListener('click', closeSidebar);
    $('copy-link').addEventListener('click', async () => {
      const url = new URL('/', window.location.href);
      url.hash = `/research/${encodeURIComponent(state.current)}`;
      try {
        await navigator.clipboard.writeText(url.href);
        $('copy-link').textContent = 'Link copied';
        $('announcement').textContent = 'Share link copied to the clipboard.';
        setTimeout(() => { $('copy-link').textContent = 'Copy share link'; }, 2000);
      } catch (_) {
        $('announcement').textContent = 'Clipboard access is unavailable. The current address identifies this research document.';
        window.prompt('Copy this research link:', url.href);
      }
    });
    $('document-frame').addEventListener('load', () => {
      $('frame-loading').hidden = true;
      const path = pathFromFrame();
      if (state.mode === 'document' && path && state.byPath.has(path) && path !== state.current) openDocument(path, { fromFrame: true, replace: true });
    });
    window.addEventListener('hashchange', readHash);
    window.addEventListener('message', (event) => {
      if (event.origin !== window.location.origin || !event.data || typeof event.data !== 'object') return;
      if (event.source === $('document-frame').contentWindow && event.data.type === 'research-location' && state.byPath.has(event.data.path)) openDocument(event.data.path, { fromFrame: true, replace: true });
      if (event.source === window.parent && event.data.type === 'research-navigate') {
        if (event.data.path === '@files') openFiles('');
        else if (!event.data.path) openHome();
        else if (state.byPath.has(event.data.path)) openDocument(event.data.path);
      }
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && document.body.classList.contains('sidebar-open')) { closeSidebar(); $('open-sidebar').focus(); }
      if (event.key === 'Tab' && document.body.classList.contains('sidebar-open')) {
        const focusable = [...$('research-sidebar').querySelectorAll('a[href],button,input,summary,select,[tabindex="0"]')].filter((node) => node.getClientRects().length && !node.disabled);
        const first = focusable[0], last = focusable[focusable.length - 1];
        if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
        else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
      }
      if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) && !document.activeElement.isContentEditable) {
        event.preventDefault();
        if (window.matchMedia('(max-width:850px)').matches) { openFiles(''); $('file-query').focus(); }
        else $('sidebar-query').focus();
      }
    });
  }
  async function initialize() {
    try {
      const response = await fetch(new URL('manifest.json', base), { credentials: 'same-origin' });
      if (!response.ok) throw new Error(`The research index returned HTTP ${response.status}.`);
      const manifest = await response.json();
      if (!Array.isArray(manifest.files)) throw new Error('The research index has no file inventory.');
      state.manifest = manifest;
      state.files = manifest.files.filter((file) => file && validPath(file.path)).map((file) => ({ ...file, _kind: String(file.kind || extension(file.path) || 'file'), _search: `${file.title || ''} ${file.path} ${file.group || ''}`.toLocaleLowerCase() }));
      state.files.sort((a, b) => a.path.localeCompare(b.path));
      state.byPath = new Map(state.files.map((file) => [file.path, file]));
      state.sections = Array.isArray(manifest.sections) ? manifest.sections : [];
      try { const stored = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]'); state.recent = Array.isArray(stored) ? stored.filter((path) => state.byPath.has(path)) : []; } catch (_) { state.recent = []; }
      [...new Set(state.files.map((file) => file._kind))].sort().forEach((kind) => { const option = el('option', '', kind); option.value = kind; $('kind-filter').append(option); });
      renderSections();
      renderOverview();
      renderRecent();
      wireEvents();
      readHash();
    } catch (error) {
      $('load-error').textContent = `The research workspace could not load. ${error.message} Refresh the page to try again.`;
      $('load-error').hidden = false;
      $('section-navigation').replaceChildren(el('p', 'sidebar-loading', 'Research index unavailable.'));
      $('snapshot-date').textContent = 'Index unavailable';
      $('overview').hidden = true;
    }
  }
  initialize();
})();
