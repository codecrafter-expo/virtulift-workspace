/*
  pdp-size-guide.js - Women's Size Guide behaviour (v2 build spec 3.3, Agent C).
  Loaded only on the vuori template, after pdp-vuori.js and pdp-sheet.js.
  The shell (window.PdpSheet) opens/closes the <dialog>; this file owns what
  happens inside snippets/pdp-size-guide.liquid:

    tabs          [data-pdp-sg-tabs] role=tablist; click or Arrow/Home/End
                  moves and activates; panels are [data-pdp-sg-panel=name]
    unit toggle   [data-pdp-sg-unit=in|cm] buttons (aria-pressed) show the
                  matching [data-pdp-sg-table][data-unit] scroller; the choice
                  is remembered in localStorage "pdp-size-unit" (try/catch)
    highlight     .is-selected on every [data-size] header/body cell of the
                  selected size; follows variant:change on the [data-pdp-vuori]
                  root (detail.size is the full option value, "M(8/10)")

  Idempotent init on DOMContentLoaded and shopify:section:load.
  window.PdpSizeGuide = { init, setUnit(unit), selectTab(name), STORAGE_KEY }
*/
(function () {
  'use strict';
  if (window.PdpSizeGuide) return;

  var KEY = 'pdp-size-unit';
  var UNITS = ['in', 'cm'];

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  function readStored() {
    try {
      var u = window.localStorage.getItem(KEY);
      return UNITS.indexOf(u) >= 0 ? u : null;
    } catch (e) { return null; }
  }
  function store(unit) {
    try { window.localStorage.setItem(KEY, unit); } catch (e) { /* storage blocked: the toggle still works for this page */ }
  }
  function shortSize(value) { return value ? String(value).split('(')[0].trim() : ''; }

  function applyUnit(guide, unit, remember) {
    if (UNITS.indexOf(unit) < 0) return false;
    $$('[data-pdp-sg-table]', guide).forEach(function (t) { t.hidden = t.getAttribute('data-unit') !== unit; });
    $$('[data-pdp-sg-unit]', guide).forEach(function (b) {
      var on = b.getAttribute('data-pdp-sg-unit') === unit;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.classList.toggle('is-active', on);
    });
    guide.setAttribute('data-unit', unit);
    if (remember) store(unit);
    return true;
  }

  function selectTab(guide, name, moveFocus) {
    var tabs = $$('[data-pdp-sg-tab]', guide);
    var known = tabs.some(function (t) { return t.getAttribute('data-pdp-sg-tab') === name; });
    if (!known) return false;
    tabs.forEach(function (t) {
      var on = t.getAttribute('data-pdp-sg-tab') === name;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.setAttribute('tabindex', on ? '0' : '-1');
      t.classList.toggle('is-active', on);
      if (on && moveFocus) t.focus({ preventScroll: true });
    });
    $$('[data-pdp-sg-panel]', guide).forEach(function (p) { p.hidden = p.getAttribute('data-pdp-sg-panel') !== name; });
    guide.setAttribute('data-tab', name);
    return true;
  }

  function highlight(guide, size) {
    var short = shortSize(size);
    $$('[data-size]', guide).forEach(function (cell) {
      var on = !!short && cell.getAttribute('data-size') === short;
      cell.classList.toggle('is-selected', on);
      if (cell.tagName === 'TH') {
        if (on) cell.setAttribute('aria-current', 'true'); else cell.removeAttribute('aria-current');
      }
    });
  }

  function currentSize(root) {
    if (!root) return null;
    var checked = $('[data-pdp-sizes] input.pdp-chip-input:checked', root);
    if (checked) return checked.value;
    return root.getAttribute('data-selected-size') || null;
  }

  function initGuide(guide) {
    if (guide.__pdpSizeGuide) return guide.__pdpSizeGuide;
    var root = guide.closest('[data-pdp-vuori]');

    var tablist = $('[data-pdp-sg-tabs]', guide);
    if (tablist) {
      tablist.addEventListener('click', function (e) {
        var tab = e.target.closest ? e.target.closest('[data-pdp-sg-tab]') : null;
        if (tab && tablist.contains(tab)) selectTab(guide, tab.getAttribute('data-pdp-sg-tab'), false);
      });
      tablist.addEventListener('keydown', function (e) {
        var tabs = $$('[data-pdp-sg-tab]', tablist);
        var i = tabs.indexOf(document.activeElement);
        if (i < 0 || !tabs.length) return;
        var next = null;
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = (i + 1) % tabs.length;
        else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = (i - 1 + tabs.length) % tabs.length;
        else if (e.key === 'Home') next = 0;
        else if (e.key === 'End') next = tabs.length - 1;
        if (next === null) return;
        e.preventDefault();
        selectTab(guide, tabs[next].getAttribute('data-pdp-sg-tab'), true);
      });
    }

    var units = $('[data-pdp-sg-units]', guide);
    if (units) {
      units.addEventListener('click', function (e) {
        var b = e.target.closest ? e.target.closest('[data-pdp-sg-unit]') : null;
        if (b && units.contains(b)) applyUnit(guide, b.getAttribute('data-pdp-sg-unit'), true);
      });
    }
    applyUnit(guide, readStored() || guide.getAttribute('data-default-unit') || 'in', false);

    highlight(guide, currentSize(root));
    if (root) {
      root.addEventListener('variant:change', function (e) {
        var d = e.detail || {};
        highlight(guide, d.size !== undefined ? d.size : currentSize(root));
      });
    }

    var api = {
      el: guide,
      setUnit: function (unit) { return applyUnit(guide, unit, true); },
      selectTab: function (name) { return selectTab(guide, name, false); },
      highlight: function (size) { highlight(guide, size); }
    };
    guide.__pdpSizeGuide = api;
    return api;
  }

  function guides() { return $$('[data-pdp-size-guide]'); }
  function init() { guides().forEach(initGuide); }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  document.addEventListener('shopify:section:load', init);

  window.PdpSizeGuide = {
    init: init,
    setUnit: function (unit) { return guides().map(function (g) { return initGuide(g).setUnit(unit); }).some(Boolean); },
    selectTab: function (name) { return guides().map(function (g) { return initGuide(g).selectTab(name); }).some(Boolean); },
    STORAGE_KEY: KEY
  };
})();
