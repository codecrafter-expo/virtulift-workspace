/* ==========================================================================
   pdp-reviews.js - Vuori-structure review module (sections/pdp-reviews.liquid)

   Loaded ONLY when template.suffix == 'vuori' (one gated line in
   layout/theme.liquid), deferred. No network calls: everything renders from
   the <script type="application/json" data-pdp-reviews-data> island the
   section emits ({ jm: judgeme.review_widget_data, config: {...} }).

   The section server-renders the ZERO state (heading, one line, one CTA).
   When jm.number_of_reviews > 0 this file hides the zero state and builds the
   POPULATED state ONCE from DOM templates: summary (score 56/500, stars,
   "Based on n reviews", CTA), the fit meter (only when a mean exists),
   Review Highlights (count >= 20 and a non-empty ai_summary_text only, never
   generated here), the filter bar Sort By . Rating . Body Type . Height .
   Size . Length (44px selects), "Showing n results", the review cards and
   "Load more" (per_page from jm.pagination, default 5).

   API (also used by QA while the store has 0 reviews):
     window.PdpReviews.init()            idempotent; initialises every [data-pdp-reviews]
     window.PdpReviews.render(mock, root) rebuilds the populated DOM from a jm-shaped object
                                         (reviews: {id, rating, title, body, reviewer:{name},
                                         created_at, verified, custom_fields:{fit,height,
                                         body_type,size,color,length}})
     window.PdpReviews.reset(root)       back to the island's own state (zero when count = 0)
   Events: 'pdp-reviews:render' bubbles from the section root after each build.

   Custom form field mapping (documented in the section header): per review the
   value for fit / height / body_type / size / color / length is looked up in
   review.custom_fields | customFields | custom_form_answers | form_answers |
   answers | cf (object keyed by field, or array of {title|question|label|name,
   value|answer}), then in top-level cf_* keys (the import CSV columns). Keys
   are normalised: lower-case, alphanumerics only, "colour" -> "color", and a
   leading "cf" is dropped, with aliases per field (e.g. bodytype | bodyshape |
   build; size | sizepurchased; color | colorpurchased).
   ========================================================================== */
(function () {
  'use strict';
  if (window.PdpReviews) return;

  var HEIGHTS = ["5'0\" and under", "5'1\" - 5'4\"", "5'5\" - 5'8\"", "5'9\" - 6'0\"", "6'1\" and above"];
  var BODY_TYPES = ['Slim', 'Athletic', 'Average', 'Curvy', 'Full-figured'];
  var FIT_OPTIONS = ['They run small', 'True to size', 'They run big'];
  var FIT_SCORE = { theyrunsmall: 1, runssmall: 1, small: 1, truetosize: 3, true: 3, theyrunbig: 5, runsbig: 5, big: 5, large: 5 };
  var SORTS = [['recent', 'Most Recent'], ['oldest', 'Oldest'], ['highest', 'Highest Rating'], ['lowest', 'Lowest Rating']];
  var ALIASES = {
    fit: ['fit', 'howwasthefit', 'sizing', 'fitrating', 'howdoesitfit'],
    height: ['height', 'yourheight', 'reviewerheight'],
    body_type: ['bodytype', 'body', 'bodyshape', 'build'],
    size: ['size', 'sizepurchased', 'sizeworn', 'purchasedsize', 'sizebought'],
    color: ['color', 'colorpurchased', 'shade', 'colorway'],
    length: ['length', 'inseam']
  };
  var STAR_PATH = 'M12 2.6l2.83 6.08 6.67.79-4.93 4.56 1.31 6.57L12 17.36l-5.88 3.24 1.31-6.57L2.5 9.47l6.67-.79z';
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var SVG_NS = 'http://www.w3.org/2000/svg';

  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function text(v) { return v == null ? '' : String(v).trim(); }
  function num(v) { var n = parseFloat(v); return isFinite(n) ? n : null; }
  function norm(v) { return text(v).toLowerCase().replace(/colour/g, 'color').replace(/[^a-z0-9]+/g, ''); }
  function matchKey(label, key) {
    var k = norm(label).replace(/^cf/, '');
    return ALIASES[key].indexOf(k) !== -1;
  }

  /* ---- defensive Judge.me field access ------------------------------------ */
  function pickValue(v) {
    if (v && typeof v === 'object' && !Array.isArray(v)) v = v.value != null ? v.value : v.answer;
    if (Array.isArray(v)) return v.map(text).filter(Boolean).join(', ');
    return text(v);
  }
  function fromCollection(coll, key) {
    if (!coll) return '';
    if (Array.isArray(coll)) {
      for (var i = 0; i < coll.length; i++) {
        var it = coll[i];
        if (!it || typeof it !== 'object') continue;
        var label = it.title || it.question || it.label || it.name || it.key || it.cf_question_title;
        if (label && matchKey(label, key)) return pickValue(it.value != null ? it.value : (it.answer != null ? it.answer : it.values));
      }
      return '';
    }
    if (typeof coll === 'object') {
      for (var k in coll) if (has(coll, k) && matchKey(k, key)) return pickValue(coll[k]);
    }
    return '';
  }
  function cf(review, key) {
    if (!review || typeof review !== 'object') return '';
    var sources = [review.custom_fields, review.customFields, review.custom_form_answers, review.form_answers, review.answers, review.cf];
    for (var i = 0; i < sources.length; i++) {
      var v = fromCollection(sources[i], key);
      if (v) return v;
    }
    for (var k in review) {
      if (has(review, k) && /^cf_/i.test(k) && matchKey(k, key)) {
        var tv = pickValue(review[k]);
        if (tv) return tv;
      }
    }
    return '';
  }
  function reviewerName(r) {
    var rv = r.reviewer;
    if (rv && typeof rv === 'object') return text(rv.name || rv.display_name || rv.first_name);
    return text(r.reviewer_name || r.author || r.name || rv);
  }
  function isVerified(r) {
    var v = r.verified;
    return v === true || v === 'buyer' || v === 'verified' || r.verified_buyer === true || r.verified_buyer === 'true';
  }
  function fitScore(v) {
    var n = num(v);
    if (n !== null && n >= 1 && n <= 5) return n;
    return FIT_SCORE[norm(v)] || null;
  }
  function parseDate(v) {
    if (!v) return null;
    var d = new Date(v);
    return isNaN(d.getTime()) ? null : d;
  }
  function fmtDate(v) {
    var d = parseDate(v);
    if (!d) return text(v);
    var dateOnly = /^\d{4}-\d{2}-\d{2}$/.test(text(v));
    var y = dateOnly ? d.getUTCFullYear() : d.getFullYear();
    var m = dateOnly ? d.getUTCMonth() : d.getMonth();
    var day = dateOnly ? d.getUTCDate() : d.getDate();
    return MONTHS[m] + ' ' + day + ', ' + y;
  }
  function fmtMean(m) { return String(Math.round(m * 100) / 100); }

  /* ---- DOM helpers ---------------------------------------------------------- */
  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    if (attrs) {
      for (var k in attrs) {
        if (!has(attrs, k)) continue;
        var v = attrs[k];
        if (v == null || v === false) continue;
        if (k === 'text') n.textContent = v;
        else if (k === 'class') n.className = v;
        else n.setAttribute(k, v === true ? '' : String(v));
      }
    }
    if (kids) {
      [].concat(kids).forEach(function (c) {
        if (c == null) return;
        n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
      });
    }
    return n;
  }
  function svgStar(on) {
    var s = document.createElementNS(SVG_NS, 'svg');
    s.setAttribute('viewBox', '0 0 24 24');
    s.setAttribute('aria-hidden', 'true');
    s.setAttribute('focusable', 'false');
    s.setAttribute('class', 'pdp-rv__star' + (on ? '' : ' pdp-rv__star--off'));
    var p = document.createElementNS(SVG_NS, 'path');
    p.setAttribute('d', STAR_PATH);
    s.appendChild(p);
    return s;
  }
  function stars(rating, variant) {
    var value = num(rating) || 0;
    var full = Math.max(0, Math.min(5, Math.round(value)));
    var wrap = el('span', { class: 'pdp-rv__stars' + (variant ? ' pdp-rv__stars--' + variant : ''), role: 'img', 'aria-label': (Math.round(value * 10) / 10) + ' out of 5 stars' });
    for (var i = 1; i <= 5; i++) wrap.appendChild(svgStar(i <= full));
    return wrap;
  }
  function uniq(list) {
    var seen = {}, out = [];
    list.forEach(function (v) {
      var t = text(v);
      if (!t) return;
      var k = norm(t);
      if (seen[k]) return;
      seen[k] = 1;
      out.push(t);
    });
    return out;
  }

  /* ---- model ---------------------------------------------------------------- */
  function toModel(r) {
    var fitRaw = cf(r, 'fit');
    var created = text(r.created_at || r.date || r.published_at);
    var d = parseDate(created);
    return {
      id: r.id,
      rating: Math.round(num(r.rating) || 0),
      title: text(r.title),
      body: text(r.body || r.content || r.text),
      name: reviewerName(r) || 'Anonymous',
      verified: isVerified(r),
      created: created,
      ts: d ? d.getTime() : 0,
      fit: fitRaw,
      fitScore: fitScore(fitRaw),
      height: cf(r, 'height'),
      bodyType: cf(r, 'body_type'),
      size: cf(r, 'size'),
      color: cf(r, 'color'),
      length: cf(r, 'length')
    };
  }
  // Judge.me's custom_form_filters_and_averages shape is not published; look for a node whose
  // title/name matches the Fit field and carries a numeric average between 1 and 5.
  function findFitAverage(node, depth) {
    depth = depth || 0;
    if (!node || depth > 4) return null;
    if (Array.isArray(node)) {
      for (var i = 0; i < node.length; i++) { var r = findFitAverage(node[i], depth + 1); if (r) return r; }
      return null;
    }
    if (typeof node !== 'object') return null;
    var label = node.title || node.question || node.label || node.name || node.key;
    if (label && matchKey(label, 'fit')) {
      var raw = node.average != null ? node.average : (node.avg != null ? node.avg : (node.mean != null ? node.mean : node.average_value));
      var avg = num(raw);
      if (avg !== null && avg >= 1 && avg <= 5) return { mean: avg, count: num(node.count || node.total || node.frequency) || 0, source: 'judgeme' };
    }
    for (var k in node) {
      if (has(node, k) && node[k] && typeof node[k] === 'object') { var rr = findFitAverage(node[k], depth + 1); if (rr) return rr; }
    }
    return null;
  }
  function fitMean(jm, models, config) {
    var agg = findFitAverage(jm && jm.custom_form_filters_and_averages);
    if (agg) return agg;
    var fs = config && config.fit_score;
    if (fs && num(fs.mean) !== null) return { mean: num(fs.mean), count: num(fs.count) || 0, source: 'metafield' };
    var sum = 0, n = 0;
    models.forEach(function (m) { if (m.fitScore !== null) { sum += m.fitScore; n++; } });
    return n ? { mean: sum / n, count: n, source: 'reviews' } : null;
  }

  /* ---- templates ------------------------------------------------------------ */
  function buildFit(fm) {
    var pct = Math.max(0, Math.min(100, (fm.mean - 1) / 4 * 100));
    var track = el('div', { class: 'pdp-rv__fit-track', 'aria-hidden': 'true' });
    for (var i = 0; i < 5; i++) track.appendChild(el('span', { class: 'pdp-rv__fit-tick', style: 'left:' + (i * 25) + '%' }));
    track.appendChild(el('span', { class: 'pdp-rv__fit-marker', 'data-pdp-reviews-fit-marker': true, style: 'left:' + (Math.round(pct * 100) / 100) + '%' }));
    return el('div', {
      class: 'pdp-rv__fit',
      'data-pdp-reviews-fit': true,
      'data-fit-mean': fmtMean(fm.mean),
      'data-fit-count': fm.count,
      'data-fit-source': fm.source,
      role: 'img',
      'aria-label': 'How was the fit?: ' + fmtMean(fm.mean) + ' out of 5'
    }, [
      el('p', { class: 'pdp-rv__fit-label', text: 'How was the fit?' }),
      track,
      el('ul', { class: 'pdp-rv__fit-anchors' }, FIT_OPTIONS.map(function (t) { return el('li', { text: t }); }))
    ]);
  }
  function buildSummary(jm, models, config) {
    var count = num(jm.number_of_reviews);
    if (count === null) count = models.length;
    var score = num(jm.average_rating);
    if (score === null) {
      var sum = 0;
      models.forEach(function (m) { sum += m.rating; });
      score = models.length ? sum / models.length : 0;
    }
    var summary = el('div', { class: 'pdp-rv__summary', 'data-pdp-reviews-summary': true });
    summary.appendChild(el('div', { class: 'pdp-rv__score-wrap' }, [
      el('p', { class: 'pdp-rv__score', 'data-pdp-reviews-score': true, text: (Math.round(score * 10) / 10).toFixed(1) }),   /* half-up: 4.35 -> 4.4 */
      stars(score, 'summary'),
      el('p', { class: 'pdp-rv__count', 'data-pdp-reviews-count': true, text: 'Based on ' + count + ' review' + (count === 1 ? '' : 's') }),
      el('a', { class: 'pdp-btn pdp-rv__cta jdgm-write-rev-link', href: config.write_review_url || '/pages/contact', 'data-pdp-reviews-write': true, text: 'Write a review' })
    ]));
    var fm = fitMean(jm, models, config);
    if (fm) summary.appendChild(buildFit(fm));
    var hl = text(jm.ai_summary_text);
    if (config.show_highlights !== false && count >= 20 && hl) {
      summary.appendChild(el('div', { class: 'pdp-rv__hl', 'data-pdp-reviews-highlights': true }, [
        el('h3', { class: 'pdp-rv__hl-heading' }, ['Review Highlights', ' ', el('span', { class: 'pdp-rv__ai', text: 'powered by AI' })]),
        el('p', { class: 'pdp-rv__hl-text', text: hl })
      ]));
    }
    return summary;
  }
  function buildSelect(key, label, options) {
    var sel = el('select', { class: 'pdp-rv__select', 'data-pdp-reviews-filter': key, 'aria-label': label, 'data-active': 'false' });
    sel.appendChild(el('option', { value: '', text: label }));
    options.forEach(function (o) { sel.appendChild(el('option', { value: o[0], text: o[1] })); });
    return el('div', { class: 'pdp-rv__filter' }, [sel]);
  }
  function buildFilters(models, config) {
    var pair = function (v) { return [v, v]; };
    var sizes = uniq((config.size_options || []).concat(models.map(function (m) { return m.size; })));
    var lengths = uniq((config.length_options || []).concat(models.map(function (m) { return m.length; })));
    var heights = uniq(HEIGHTS.concat(models.map(function (m) { return m.height; })));
    var bodies = uniq(BODY_TYPES.concat(models.map(function (m) { return m.bodyType; })));
    var bar = el('div', { class: 'pdp-rv__filters', 'data-pdp-reviews-filters': true, role: 'group', 'aria-label': 'Sort and filter reviews' }, [
      buildSelect('sort', 'Sort By', SORTS),
      buildSelect('rating', 'Rating', [5, 4, 3, 2, 1].map(function (n) { return [String(n), n + ' star' + (n === 1 ? '' : 's')]; })),
      buildSelect('body_type', 'Body Type', bodies.map(pair)),
      buildSelect('height', 'Height', heights.map(pair)),
      buildSelect('size', 'Size', sizes.map(pair)),
      buildSelect('length', 'Length', lengths.map(pair))
    ]);
    if (!lengths.length) {
      // the product has no length option and no review answered one: keep the control (spec order) but inert
      var lenSel = bar.querySelector('[data-pdp-reviews-filter="length"]');
      lenSel.disabled = true;
      lenSel.setAttribute('title', 'No length options for this product');
    }
    return bar;
  }
  function metaList(items) {
    var kids = items.filter(Boolean);
    return kids.length ? el('ul', { class: 'pdp-rv__meta' }, kids) : null;
  }
  function metaItem(label, value) {
    if (!value) return null;
    return el('li', { class: 'pdp-rv__meta-item' }, [
      el('span', { class: 'pdp-rv__meta-label', text: label + ': ' }),
      el('span', { class: 'pdp-rv__meta-value', text: value })
    ]);
  }
  function buildCard(m, config) {
    var aside = el('div', { class: 'pdp-rv__card-aside' }, [
      el('div', { class: 'pdp-rv__card-head' }, [
        m.created ? el('time', { class: 'pdp-rv__date', datetime: m.created, text: fmtDate(m.created) }) : null,
        el('span', { class: 'pdp-rv__name', text: m.name }),
        m.verified ? el('span', { class: 'pdp-rv__verified', text: 'Verified buyer' }) : null
      ]),
      metaList([metaItem('Height', m.height), metaItem('Body Type', m.bodyType)])
    ]);
    var main = el('div', { class: 'pdp-rv__card-main' }, [
      stars(m.rating),
      m.title ? el('h3', { class: 'pdp-rv__title', text: m.title }) : null,
      m.body ? el('p', { class: 'pdp-rv__text', text: m.body }) : null,
      metaList([metaItem('Fit', m.fit), metaItem('Size', m.size), metaItem(config.colour_label || 'Color', m.color), metaItem('Length', m.length)])
    ]);
    return el('li', {
      class: 'pdp-rv__card',
      'data-pdp-review': true,
      'data-review-id': m.id,
      'data-rating': m.rating,
      'data-fit': norm(m.fit),
      'data-fit-score': m.fitScore,
      'data-height': norm(m.height),
      'data-body-type': norm(m.bodyType),
      'data-size': norm(m.size),
      'data-color': norm(m.color),
      'data-length': norm(m.length),
      'data-date': m.created,
      tabindex: '-1'
    }, [aside, main]);
  }

  /* ---- mount ---------------------------------------------------------------- */
  function mount(root, jm, config) {
    var inner = root.querySelector('[data-pdp-reviews-root]') || root;
    var zero = root.querySelector('[data-pdp-reviews-zero]');
    var old = root.querySelector('[data-pdp-reviews-body]');
    if (old) old.parentNode.removeChild(old);

    var reviews = Array.isArray(jm.reviews) ? jm.reviews : [];
    var models = reviews.map(toModel);
    var perPage = Math.max(1, parseInt(jm.pagination && jm.pagination.per_page, 10) || 5);

    var body = el('div', { class: 'pdp-rv__body', 'data-pdp-reviews-body': true });
    body.appendChild(buildSummary(jm, models, config));
    var filters = buildFilters(models, config);
    body.appendChild(filters);
    var results = el('p', { class: 'pdp-rv__results', 'data-pdp-reviews-results': true, 'aria-live': 'polite' });
    body.appendChild(results);
    var list = el('ul', { class: 'pdp-rv__list', 'data-pdp-reviews-list': true, role: 'list' });
    body.appendChild(list);
    var more = el('button', { type: 'button', class: 'pdp-rv__more', 'data-pdp-reviews-more': true, text: 'Load more' });
    body.appendChild(more);

    var cards = models.map(function (m) { return { m: m, node: buildCard(m, config) }; });
    var state = { page: 1, visible: models.length, shown: 0 };

    function selected() {
      var out = {};
      [].slice.call(filters.querySelectorAll('[data-pdp-reviews-filter]')).forEach(function (s) {
        out[s.getAttribute('data-pdp-reviews-filter')] = s.value;
        s.setAttribute('data-active', s.value ? 'true' : 'false');
      });
      return out;
    }
    function apply() {
      var f = selected();
      var vis = cards.filter(function (c) {
        var m = c.m;
        if (f.rating && String(m.rating) !== f.rating) return false;
        if (f.body_type && norm(m.bodyType) !== norm(f.body_type)) return false;
        if (f.height && norm(m.height) !== norm(f.height)) return false;
        if (f.size && norm(m.size) !== norm(f.size)) return false;
        if (f.length && norm(m.length) !== norm(f.length)) return false;
        return true;
      });
      var sort = f.sort || 'recent';
      vis.sort(function (a, b) {
        if (sort === 'highest') return (b.m.rating - a.m.rating) || (b.m.ts - a.m.ts);
        if (sort === 'lowest') return (a.m.rating - b.m.rating) || (b.m.ts - a.m.ts);
        if (sort === 'oldest') return a.m.ts - b.m.ts;
        return b.m.ts - a.m.ts;
      });
      var shown = vis.slice(0, state.page * perPage);
      while (list.firstChild) list.removeChild(list.firstChild);
      if (!shown.length) list.appendChild(el('li', { class: 'pdp-rv__empty', text: 'No reviews match these filters.' }));
      shown.forEach(function (c) { list.appendChild(c.node); });
      results.textContent = 'Showing ' + vis.length + ' result' + (vis.length === 1 ? '' : 's');
      more.hidden = shown.length >= vis.length;
      state.visible = vis.length;
      state.shown = shown.length;
      root.setAttribute('data-visible-count', String(vis.length));
      root.setAttribute('data-shown-count', String(shown.length));
    }
    filters.addEventListener('change', function () { state.page = 1; apply(); });
    more.addEventListener('click', function () {
      var firstNew = state.shown;
      state.page += 1;
      apply();
      var target = list.children[firstNew];
      if (target && target.focus) target.focus({ preventScroll: true });
    });

    apply();
    if (zero) zero.hidden = true;
    inner.appendChild(body);
    var total = num(jm.number_of_reviews);
    root.setAttribute('data-review-count', String(total === null ? models.length : total));
    root.setAttribute('data-pdp-reviews-state', 'populated');
    root.__pdpReviews = { jm: jm, config: config, apply: apply, state: state, perPage: perPage };
    root.dispatchEvent(new CustomEvent('pdp-reviews:render', { bubbles: true, detail: { count: models.length, total: total } }));
    return root;
  }

  /* ---- init / public API ---------------------------------------------------- */
  function readIsland(root) {
    var node = root.querySelector('[data-pdp-reviews-data]');
    if (!node) return null;
    try { return JSON.parse(node.textContent); } catch (e) { return null; }
  }
  function roots() { return [].slice.call(document.querySelectorAll('[data-pdp-reviews]')); }
  function initRoot(root) {
    if (root.__pdpReviewsInit) return;
    root.__pdpReviewsInit = true;
    var data = readIsland(root) || {};
    root.__pdpReviewsConfig = data.config || {};
    var jm = data.jm;
    var count = jm ? num(jm.number_of_reviews) : null;
    if (jm && count > 0) mount(root, jm, root.__pdpReviewsConfig);
    else root.setAttribute('data-pdp-reviews-state', 'zero');
  }
  function init() { roots().forEach(initRoot); }
  function render(mock, root) {
    root = root || roots()[0];
    if (!root) return null;
    if (!root.__pdpReviewsInit) initRoot(root);
    var jm = mock || (readIsland(root) || {}).jm;
    if (!jm) return null;
    if (!(num(jm.number_of_reviews) > 0) && !(Array.isArray(jm.reviews) && jm.reviews.length)) return reset(root);   /* never paint a populated 0.0 */
    return mount(root, jm, root.__pdpReviewsConfig || {});
  }
  function reset(root) {
    root = root || roots()[0];
    if (!root) return null;
    var body = root.querySelector('[data-pdp-reviews-body]');
    if (body) body.parentNode.removeChild(body);
    var zero = root.querySelector('[data-pdp-reviews-zero]');
    if (zero) zero.hidden = false;
    var data = readIsland(root) || {};
    var islandCount = data.jm ? num(data.jm.number_of_reviews) : null;
    root.setAttribute('data-review-count', String(islandCount === null ? 0 : islandCount));
    root.removeAttribute('data-visible-count');
    root.removeAttribute('data-shown-count');
    root.__pdpReviews = null;
    root.__pdpReviewsInit = false;
    initRoot(root);
    return root;
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  document.addEventListener('shopify:section:load', init);
  window.PdpReviews = { init: init, render: render, reset: reset };
})();
