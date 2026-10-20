/* Read-only presentation of copy-plan.json. Customer wording remains separate from editorial notes. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const views = ['overview', 'audit', 'copy', 'continuity', 'proof', 'files'];
  const state = { plan: null, view: 'overview', query: '', clean: false, rows: [], observer: null, toastTimer: null, printDetails: [] };
  const list = (value) => Array.isArray(value) ? value : [];
  const text = (value) => value == null ? '' : typeof value === 'string' || typeof value === 'number' ? String(value) : Array.isArray(value) ? value.map(text).join('\n') : JSON.stringify(value, null, 2);
  const sectionTitle = (section) => text(section.title).replace(/^\d+\s*[·.\-–—]\s*/, '');
  const node = (tag, className = '', value) => {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (value !== undefined) element.textContent = text(value);
    return element;
  };
  function safeLink(value) {
    if (typeof value !== 'string' || !value.trim() || /[\u0000-\u001f]/.test(value)) return null;
    const raw = value.trim();
    if (raw.startsWith('//') || raw.includes('\\') || (/^[a-z][a-z\d+.-]*:/i.test(raw) && !/^https:\/\//i.test(raw))) return null;
    try {
      const url = new URL(raw, window.location.href);
      if (url.protocol === 'https:' || url.origin === window.location.origin && ['http:', 'file:'].includes(url.protocol)) return url;
    } catch (_) { /* Invalid links remain readable text. */ }
    return null;
  }
  function anchor(value, label, className = '') {
    const url = safeLink(value);
    if (!url) return node('span', className, label === undefined ? value : label);
    const a = node('a', className, label === undefined ? value : label);
    a.href = url.href;
    if (url.origin !== window.location.origin) { a.target = '_blank'; a.rel = 'noopener'; }
    return a;
  }
  function status(value) {
    const content = text(value) || 'Review required';
    let kind = '';
    if (/pending|needed|required|missing|hold|unverified|not yet|not complete|partial|to do|not started|dependency/i.test(content)) kind = ' pending';
    else if (/complete|ready|confirmed|captured|reviewed|drafted/i.test(content)) kind = ' complete';
    else if (/draft|review|proposed|planning|assumption/i.test(content)) kind = ' review';
    return node('span', `status${kind}${content.length > 24 ? ' long' : ''}`, content);
  }
  function field(label, value, strong = false) {
    const wrap = node('div', 'field');
    wrap.append(node('span', 'field-label', label), node('p', `field-text${strong ? ' strong' : ''}`, value));
    return wrap;
  }
  function headingBlock(title) {
    const block = node('section', 'reasoning-block');
    block.append(node('h4', '', title));
    return block;
  }
  function announce(message) {
    clearTimeout(state.toastTimer);
    $('toast').textContent = message;
    $('toast').hidden = false;
    state.toastTimer = setTimeout(() => { $('toast').hidden = true; }, 2600);
  }
  function customerCopy(section) {
    return list(section.copy).map((block) => {
      const question = section.id === 'faq' && text(block.label).trim().endsWith('?');
      return `${question ? `${text(block.label)}\n` : ''}${text(block.text)}`;
    }).filter(Boolean).join('\n\n');
  }
  async function copyText(value, message) {
    if (!value.trim()) { announce('No customer wording is available for this section yet.'); return; }
    try {
      await navigator.clipboard.writeText(value);
      announce(message);
    } catch (_) {
      $('copy-fallback-text').value = value;
      $('copy-fallback').showModal();
      $('copy-fallback-text').focus();
      $('copy-fallback-text').select();
    }
  }
  function updateHash(view, id = '', replace = false) {
    const hash = `#${view}${id ? `/${encodeURIComponent(id)}` : ''}`;
    if (window.location.hash !== hash) history[replace ? 'replaceState' : 'pushState'](null, '', `${window.location.pathname}${window.location.search}${hash}`);
  }
  function setView(view, options = {}) {
    if (!views.includes(view)) view = 'overview';
    state.view = view;
    views.forEach((name) => {
      const selected = name === view;
      $(`panel-${name}`).hidden = !selected;
      $(`tab-${name}`).setAttribute('aria-selected', String(selected));
      $(`tab-${name}`).tabIndex = selected ? 0 : -1;
    });
    updateHash(view, options.id || '', Boolean(options.replace));
    if (options.scroll) $('workbench-main').scrollIntoView({ block: 'start' });
    if (options.id) {
      const row = state.rows.find((item) => item.id === options.id);
      if (row) {
        if (row.card.hidden) { state.query = ''; $('section-search').value = ''; filterSections(); }
        requestAnimationFrame(() => row.card.scrollIntoView({ block: 'start', behavior: 'auto' }));
        markSection(row.id);
      }
    }
  }
  function readHash() {
    const raw = window.location.hash.slice(1);
    const slash = raw.indexOf('/');
    const view = slash < 0 ? raw : raw.slice(0, slash);
    let id = '';
    try { if (slash >= 0) id = decodeURIComponent(raw.slice(slash + 1)); } catch (_) { /* Ignore an invalid fragment. */ }
    setView(view || 'overview', { id, replace: true });
  }
  function renderOverview(plan) {
    $('workbench-title').textContent = text(plan.title) || 'Landing page copy workbench';
    $('workbench-subtitle').textContent = text(plan.subtitle) || 'The proposed copy, its reasoning, and the proof still to produce.';
    $('workbench-date').textContent = text(plan.date) || 'CELESTE · COPY DEVELOPMENT';
    $('plan-summary').textContent = text(plan.summary);
    document.title = `${text(plan.title) || 'Landing page copy'} · Celeste research`;
    $('metrics').replaceChildren(...list(plan.metrics).map((metric) => {
      const item = node('div', 'metric');
      item.append(node('strong', '', metric.value), node('span', '', metric.label));
      return item;
    }));
    $('hero-headline').textContent = text(plan.hero?.headline);
    $('hero-subhead').textContent = text(plan.hero?.subhead);
    $('hero-offer').textContent = text(plan.hero?.offer);
    $('journey-grid').replaceChildren(...list(plan.journey).map((phase) => {
      const card = node('article', 'journey-card');
      const heading = node('div', 'card-heading');
      heading.append(node('h3', '', phase.phase), status(phase.status));
      card.append(heading, field('Completed work', phase.done), field('Still remaining', phase.remaining));
      return card;
    }));
    const limits = node('ul');
    list(plan.limitations).forEach((item) => limits.append(node('li', '', item)));
    $('limitations').replaceChildren(limits);
  }
  function renderAudit(plan) {
    $('audit-grid').replaceChildren(...list(plan.liveAudit).map((item) => {
      const card = node('article', 'audit-card');
      const title = node('div');
      title.append(node('h3', '', item.part), status(item.priority));
      const decision = field('Editorial decision', item.decision);
      decision.classList.add('decision-column');
      card.append(title, field('Observed on the page', item.observed), decision);
      return card;
    }));
  }
  function renderReasoning(section) {
    const details = node('details', 'reasoning editorial');
    details.append(node('summary', '', 'Why this wording, in this position'));
    const body = node('div', 'reasoning-body');
    if (list(section.rationale).length) {
      const block = headingBlock('The wording, phrase by phrase');
      list(section.rationale).forEach((item) => {
        const row = node('div', 'rationale-row');
        row.append(node('p', 'rationale-phrase', item.phrase), node('p', 'rationale-why', item.why));
        block.append(row);
      });
      body.append(block);
    }
    if (text(section.order)) {
      const block = headingBlock('Its place in the argument');
      block.append(node('p', 'reasoning-note', section.order));
      body.append(block);
    }
    if (list(section.techniques).length) {
      const block = headingBlock('Schwartz techniques in use');
      list(section.techniques).forEach((item) => {
        const card = node('div', 'technique-card');
        const heading = node('div', 'technique-heading');
        heading.append(node('h5', '', item.name), node('span', 'technique-reference', item.reference));
        card.append(heading, node('p', '', item.application));
        block.append(card);
      });
      body.append(block);
    }
    if (list(section.evidence).length) {
      const block = headingBlock('Evidence behind the choice');
      list(section.evidence).forEach((item) => {
        const evidence = node('div', 'evidence-item');
        evidence.append(item.url ? anchor(item.url, item.label || item.url) : node('strong', '', item.label));
        if (item.note) evidence.append(node('p', '', item.note));
        block.append(evidence);
      });
      body.append(block);
    }
    if (text(section.contradiction)) {
      const block = headingBlock('Contradiction or boundary to retain');
      block.append(node('p', 'reasoning-note', section.contradiction));
      body.append(block);
    }
    if (!body.children.length) body.append(node('p', 'reasoning-note', 'Detailed reasoning has not yet been added to this section.'));
    details.append(body);
    return details;
  }
  function renderSections(plan) {
    if (state.observer) state.observer.disconnect();
    state.rows = [];
    $('copy-sections').replaceChildren();
    $('section-jumps').replaceChildren();
    list(plan.sections).forEach((section, index) => {
      const id = text(section.id) || String(index + 1);
      const card = node('article', 'copy-section');
      card.id = `copy-section-${index + 1}`;
      const headingWrap = node('header', 'copy-section-heading');
      const heading = node('div', 'card-heading');
      const title = node('div', 'section-title-group');
      const number = String(index + 1).padStart(2, '0');
      title.append(node('span', 'section-number', number), node('h3', '', sectionTitle(section)));
      heading.append(title, status(section.status));
      headingWrap.append(heading);
      if (section.job) headingWrap.append(node('p', 'section-job editorial', section.job));
      card.append(headingWrap);
      if (section.current) {
        const current = node('div', 'current-note editorial');
        current.append(node('strong', '', 'CURRENT PAGE '), node('span', '', section.current));
        card.append(current);
      }
      const copy = node('div', 'customer-copy');
      list(section.copy).forEach((item) => {
        const block = node('div', 'copy-block');
        const label = text(item.label);
        let style = '';
        if (/headline|^heading$|^h1$|^hero title$/i.test(label)) style = ' heading';
        else if (/subhead|section heading|^h[23]$/i.test(label)) style = ' subheading';
        else if (/^cta$|button|call to action/i.test(label)) style = ' cta';
        if (label) block.append(node(section.id === 'faq' && label.trim().endsWith('?') ? 'h4' : 'span', section.id === 'faq' && label.trim().endsWith('?') ? 'copy-question' : 'copy-label', label));
        block.append(node('p', `copy-text${style}`, item.text));
        copy.append(block);
      });
      card.append(copy);
      const tools = node('div', 'copy-section-tools');
      const copyButton = node('button', 'button secondary', 'Copy this section');
      copyButton.type = 'button';
      copyButton.addEventListener('click', () => copyText(customerCopy(section), `Customer wording copied: ${text(section.title)}`));
      tools.append(node('p', '', 'Copies customer wording only — no editorial notes.'), copyButton);
      card.append(tools);
      if (text(section.proof)) {
        const condition = node('aside', 'module-condition editorial');
        condition.append(node('span', 'field-label', 'Before this module goes live'), node('p', '', section.proof));
        card.append(condition);
      }
      card.append(renderReasoning(section));
      const jump = node('a');
      jump.href = `#copy/${encodeURIComponent(id)}`;
      jump.append(node('span', '', number), document.createTextNode(sectionTitle(section)));
      jump.addEventListener('click', (event) => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        setView('copy', { id });
      });
      state.rows.push({ id, card, jump, section, search: JSON.stringify(section).toLocaleLowerCase() });
      $('section-jumps').append(jump);
      $('copy-sections').append(card);
    });
    filterSections();
    if ('IntersectionObserver' in window) {
      state.observer = new IntersectionObserver((entries) => {
        if (state.view !== 'copy') return;
        const visible = entries.filter((entry) => entry.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length) { const row = state.rows.find((item) => item.card === visible[0].target); if (row) markSection(row.id); }
      }, { rootMargin: '-125px 0px -58% 0px', threshold: 0 });
      state.rows.forEach((row) => state.observer.observe(row.card));
    }
  }
  function markSection(id) {
    state.rows.forEach((row) => {
      row.jump.classList.toggle('active', row.id === id);
      if (row.id === id) row.jump.setAttribute('aria-current', 'location'); else row.jump.removeAttribute('aria-current');
    });
  }
  function filterSections() {
    const terms = state.query.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    state.rows.forEach((row) => {
      const matches = terms.every((term) => row.search.includes(term));
      row.card.hidden = !matches;
      row.jump.hidden = !matches;
      if (matches) count++;
    });
    $('section-count').textContent = `${count} of ${state.rows.length} sections`;
    $('no-sections').hidden = count > 0;
  }
  function setClean(value) {
    state.clean = Boolean(value);
    $('clean-copy').checked = state.clean;
    document.body.classList.toggle('clean-mode', state.clean);
    $('expand-reasoning').hidden = state.clean;
    $('copy-boundary').textContent = state.clean ? 'Customer-copy view. Editorial reasoning, evidence, and operational labels are hidden; turn the toggle off to inspect them.' : 'Draft wording is shown in white. Status, evidence, and production notes are separate and are never included by the copy buttons.';
    try { localStorage.setItem('celeste-copy-workbench-clean-v1', String(state.clean)); } catch (_) { /* Storage may be unavailable. */ }
  }
  function renderRoutes(plan) {
    $('route-grid').replaceChildren(...list(plan.adRoutes).map((route, index) => {
      const card = node('article', 'route-card');
      const top = node('div', 'route-top');
      top.append(node('p', 'eyebrow', `MESSAGE ROUTE ${String(index + 1).padStart(2, '0')}`), node('h3', '', route.route));
      const body = node('div', 'route-body');
      body.append(field('Ad promise', route.adPromise, true), node('div', 'flow-arrow', '↓'), field('Landing-page hero', route.hero, true), field('The first proof to show', route.firstProof));
      const constants = node('div', 'route-constant');
      constants.append(field('Keep comparable in the test', route.holdConstant));
      card.append(top, body, constants);
      return card;
    }));
  }
  function renderProof(plan) {
    $('proof-grid').replaceChildren(...list(plan.proofQueue).map((item) => {
      const card = node('article', 'proof-card');
      if (item.id) card.append(node('span', 'proof-id', item.id));
      const heading = node('div', 'card-heading');
      heading.append(node('h3', '', item.asset), status(item.status));
      const acceptance = node('div', 'acceptance');
      acceptance.append(field('Acceptance check', item.acceptance));
      card.append(heading, field('What this must show', item.shows), acceptance);
      return card;
    }));
    $('next-steps').replaceChildren(...list(plan.nextSteps).map((item, index) => {
      const row = node('article', 'next-step');
      const body = node('div');
      body.append(node('h3', '', item.step), node('p', '', item.action));
      const meta = node('div', 'step-meta');
      meta.append(status(item.status), node('span', 'step-owner', item.owner));
      row.append(node('span', 'step-number', String(index + 1).padStart(2, '0')), body, meta);
      return row;
    }));
  }
  function renderFiles(plan) {
    $('document-grid').replaceChildren(...list(plan.documents).map((item) => {
      const card = anchor(item.path, '', 'document-card');
      const kind = text(item.path).split('.').pop().split(/[?#]/)[0].slice(0, 6);
      const body = node('div');
      body.append(node('h3', '', item.label), node('p', '', item.path));
      card.append(node('span', 'document-icon', kind || 'FILE'), body, node('span', '', '↗'));
      return card;
    }));
  }
  async function load() {
    $('loading').hidden = false;
    $('load-error').hidden = true;
    views.forEach((view) => { $(`panel-${view}`).hidden = true; });
    try {
      const response = await fetch(new URL('copy-plan.json', window.location.href), { credentials: 'same-origin', cache: 'no-cache' });
      if (!response.ok) throw new Error(`The saved plan returned HTTP ${response.status}.`);
      const plan = await response.json();
      if (!plan || typeof plan !== 'object' || !Array.isArray(plan.sections)) throw new Error('The saved plan is missing its copy sections.');
      state.plan = plan;
      renderOverview(plan);
      renderAudit(plan);
      renderSections(plan);
      renderRoutes(plan);
      renderProof(plan);
      renderFiles(plan);
      $('loading').hidden = true;
      setClean(state.clean);
      readHash();
    } catch (error) {
      $('loading').hidden = true;
      $('load-error-text').textContent = `${error.message} Refresh or try again after the plan is saved.`;
      $('load-error').hidden = false;
    }
  }
  document.querySelectorAll('[data-view]').forEach((button) => {
    button.addEventListener('click', () => { if (state.plan) setView(button.dataset.view, { scroll: true }); });
    button.addEventListener('keydown', (event) => {
      const index = views.indexOf(button.dataset.view);
      let next;
      if (event.key === 'ArrowRight') next = (index + 1) % views.length;
      if (event.key === 'ArrowLeft') next = (index - 1 + views.length) % views.length;
      if (event.key === 'Home') next = 0;
      if (event.key === 'End') next = views.length - 1;
      if (next !== undefined) { event.preventDefault(); $(`tab-${views[next]}`).focus(); if (state.plan) setView(views[next]); }
    });
  });
  $('open-copy').addEventListener('click', () => setView('copy', { scroll: true }));
  $('section-search').addEventListener('input', (event) => { state.query = event.target.value; filterSections(); });
  $('clean-copy').addEventListener('change', (event) => setClean(event.target.checked));
  $('expand-reasoning').addEventListener('click', () => {
    const details = state.rows.filter((row) => !row.card.hidden).map((row) => row.card.querySelector('details'));
    const expand = details.some((item) => !item.open);
    details.forEach((item) => { item.open = expand; });
    $('expand-reasoning').textContent = expand ? 'Collapse all reasoning' : 'Expand all reasoning';
  });
  $('copy-all').addEventListener('click', () => {
    if (state.plan) copyText(list(state.plan.sections).map(customerCopy).filter(Boolean).join('\n\n\n'), 'All customer section wording copied. Editorial notes excluded.');
  });
  $('print-page').addEventListener('click', () => window.print());
  $('retry-load').addEventListener('click', load);
  $('close-copy-dialog').addEventListener('click', () => $('copy-fallback').close());
  window.addEventListener('hashchange', () => { if (state.plan) readHash(); });
  window.addEventListener('beforeprint', () => {
    state.printDetails = [];
    if (state.view === 'copy' && !state.clean) state.rows.filter((row) => !row.card.hidden).forEach((row) => { const detail = row.card.querySelector('details'); if (!detail.open) { state.printDetails.push(detail); detail.open = true; } });
  });
  window.addEventListener('afterprint', () => { state.printDetails.forEach((detail) => { detail.open = false; }); state.printDetails = []; });
  try { state.clean = localStorage.getItem('celeste-copy-workbench-clean-v1') === 'true'; } catch (_) { /* Start in annotated mode when storage is unavailable. */ }
  load();
})();
