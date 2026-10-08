/**
 * gs-reviews.js — <gs-reviews> (owner: LEAD, pass 3)
 * Purpose: client behaviour for sections/gs-reviews.liquid over the server-rendered review cards:
 *   sort (recent / oldest / highest / lowest), rating filter (select + snapshot bars), text search (300 ms debounce),
 *   "Load more" paging, "See more" clamps, relative dates, local helpful votes (once per review, localStorage).
 * Events: emits gs:toast {message} (through GS.toast when available). Consumes none.
 * Everything works without this file: the first N cards are visible and the rest are `hidden` server-side.
 */
import { on, emit, debounce, toast } from './gs-ui.js';

const VOTES_KEY = 'gs-review-votes';
const readVotes = () => { try { return JSON.parse(localStorage.getItem(VOTES_KEY) || '{}'); } catch (e) { return {}; } };
const writeVotes = (v) => { try { localStorage.setItem(VOTES_KEY, JSON.stringify(v)); } catch (e) { /* storage unavailable */ } };

const relative = (iso, now = Date.now()) => {
  const t = Date.parse(iso);
  if (Number.isNaN(t)) return '';
  const d = Math.max(0, Math.round((now - t) / 86400000));
  if (d === 0) return 'Today';
  if (d === 1) return '1 day ago';
  if (d < 7) return `${d} days ago`;
  const w = Math.round(d / 7);
  if (w === 1) return '1 week ago';
  if (d < 30) return `${w} weeks ago`;
  const m = Math.round(d / 30);
  if (m === 1) return '1 month ago';
  if (d < 365) return `${m} months ago`;
  const y = Math.round(d / 365);
  return y === 1 ? '1 year ago' : `${y} years ago`;
};

class GsReviews extends HTMLElement {
  connectedCallback() {
    if (this._init) return;
    this._init = true;
    this.list = this.querySelector('[data-gs-list]');
    if (!this.list) return;
    this.cards = Array.from(this.list.querySelectorAll('[data-gs-review]'));
    this.pageSize = parseInt(this.dataset.gsPageSize, 10) || 10;
    this.initial = parseInt(this.dataset.gsInitial, 10) || 2;
    this.total = parseInt(this.dataset.gsTotal, 10) || this.cards.length;
    this.visibleCount = this.initial;
    this.defaultSort = this.dataset.gsDefaultSort || 'recent';
    this.state = { sort: this.defaultSort, rating: '', query: '' };
    this.refs = {
      search: this.querySelector('[data-gs-search]'),
      sort: this.querySelector('[data-gs-sort]'),
      rating: this.querySelector('[data-gs-rating-filter]'),
      clear: this.querySelector('[data-gs-clear]'),
      status: this.querySelector('[data-gs-status]'),
      counter: this.querySelector('[data-gs-counter]'),
      loadMore: this.querySelector('[data-gs-load-more]'),
      empty: this.querySelector('[data-gs-empty]'),
      bars: Array.from(this.querySelectorAll('[data-gs-breakdown-star]')),
    };
    this._bind();
    this._dates();
    this._clamps();
    this._votes();
    this.render();
  }

  _bind() {
    const r = this.refs;
    if (r.search) r.search.addEventListener('input', debounce(() => { this.state.query = r.search.value.trim().toLowerCase(); this.visibleCount = this.pageSize; this.render(); }, 300));
    if (r.sort) r.sort.addEventListener('change', () => { this.state.sort = r.sort.value; this.render(); });
    if (r.rating) r.rating.addEventListener('change', () => { this.state.rating = r.rating.value; this.visibleCount = this.pageSize; this.render(); });
    if (r.clear) r.clear.addEventListener('click', () => this.clear());
    r.bars.forEach((bar) => bar.addEventListener('click', () => {
      const star = bar.getAttribute('data-gs-breakdown-star');
      this.state.rating = this.state.rating === star ? '' : star;
      if (r.rating) r.rating.value = this.state.rating;
      this.visibleCount = this.pageSize;
      this.render();
    }));
    // Reviewer details (sub-ratings, profile): collapsed behind the (i) button below 1024 px, as on the reference.
    this.querySelectorAll('[data-gs-details-toggle]').forEach((btn) => btn.addEventListener('click', () => {
      const open = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      const panel = document.getElementById(btn.getAttribute('aria-controls'));
      if (panel) panel.classList.toggle('is-open', open);
    }));
    if (r.loadMore) r.loadMore.addEventListener('click', () => {
      const before = this.visibleCount;
      this.visibleCount += this.pageSize;
      this.render();
      const next = this._matching()[before];
      if (next) { next.setAttribute('tabindex', '-1'); next.focus({ preventScroll: false }); }
    });
  }

  clear() {
    this.state = { sort: this.defaultSort, rating: '', query: '' };
    const r = this.refs;
    if (r.search) r.search.value = '';
    if (r.sort) r.sort.value = this.defaultSort;
    if (r.rating) r.rating.value = '';
    this.visibleCount = this.initial;
    this.render();
    if (r.search) r.search.focus();
  }

  _matching() {
    const { rating, query } = this.state;
    return this._sorted().filter((card) => {
      if (rating && card.getAttribute('data-gs-rating') !== rating) return false;
      if (query && !(card.getAttribute('data-gs-search') || '').includes(query)) return false;
      return true;
    });
  }

  _sorted() {
    const cards = this.cards.slice();
    const key = this.state.sort;
    const date = (c) => Date.parse(c.getAttribute('data-gs-date')) || 0;
    const rating = (c) => parseInt(c.getAttribute('data-gs-rating'), 10) || 0;
    const index = (c) => parseInt(c.getAttribute('data-gs-index'), 10) || 0;
    cards.sort((a, b) => {
      if (key === 'oldest') return date(a) - date(b) || index(a) - index(b);
      if (key === 'highest') return rating(b) - rating(a) || date(b) - date(a);
      if (key === 'lowest') return rating(a) - rating(b) || date(b) - date(a);
      return date(b) - date(a) || index(a) - index(b);
    });
    return cards;
  }

  render() {
    const r = this.refs;
    const matching = this._matching();
    const filtered = !!(this.state.rating || this.state.query);
    const shown = Math.min(this.visibleCount, matching.length);
    // reorder DOM to the sorted order, then show the first `shown` of the matching set
    matching.forEach((card) => this.list.appendChild(card));
    this.cards.forEach((card) => { card.hidden = true; });
    matching.slice(0, shown).forEach((card) => { card.hidden = false; });
    const total = filtered ? matching.length : Math.max(this.total, this.cards.length);
    if (r.counter) r.counter.textContent = (this.dataset.gsLabelRange || '{from}-{to} of {total} reviews')
      .replace('{from}', shown ? 1 : 0).replace('{to}', shown).replace('{total}', total);
    if (r.loadMore) r.loadMore.hidden = shown >= matching.length;
    if (r.empty) r.empty.hidden = matching.length > 0;
    if (r.clear) r.clear.hidden = !filtered;
    if (r.status) r.status.textContent = filtered ? (this.dataset.gsLabelResults || '{n} matching reviews').replace('{n}', matching.length) : '';
    r.bars.forEach((bar) => bar.setAttribute('aria-pressed', bar.getAttribute('data-gs-breakdown-star') === this.state.rating ? 'true' : 'false'));
  }

  _dates() {
    this.querySelectorAll('time[data-gs-relative]').forEach((el) => {
      const rel = relative(el.getAttribute('datetime'));
      if (rel) { el.setAttribute('title', el.textContent); el.textContent = rel; }
    });
  }

  _clamps() {
    const more = this.dataset.gsLabelSeeMore || 'See more';
    const less = this.dataset.gsLabelSeeLess || 'See less';
    this.querySelectorAll('[data-gs-body]').forEach((body) => {
      const text = body.querySelector('[data-gs-text]');
      const btn = body.querySelector('[data-gs-see-more]');
      if (!text || !btn) return;
      body.setAttribute('data-gs-clamped', 'true');
      const check = () => {
        const overflow = text.scrollHeight > text.clientHeight + 2;
        btn.hidden = !overflow && btn.getAttribute('aria-expanded') !== 'true';
      };
      // the card may be hidden at first paint; measure when it becomes visible
      const ro = 'ResizeObserver' in window ? new ResizeObserver(check) : null;
      if (ro) ro.observe(text); else check();
      btn.addEventListener('click', () => {
        const expanded = btn.getAttribute('aria-expanded') === 'true';
        btn.setAttribute('aria-expanded', expanded ? 'false' : 'true');
        body.setAttribute('data-gs-clamped', expanded ? 'true' : 'false');
        btn.textContent = expanded ? more : less;
      });
    });
  }

  _votes() {
    const votes = readVotes();
    this.querySelectorAll('[data-gs-helpful]').forEach((row) => {
      const id = row.getAttribute('data-gs-review-id');
      const buttons = Array.from(row.querySelectorAll('[data-gs-vote]'));
      const mark = (choice) => buttons.forEach((b) => { b.setAttribute('aria-pressed', b.getAttribute('data-gs-vote') === choice ? 'true' : 'false'); b.disabled = true; });
      if (votes[id]) mark(votes[id]);
      buttons.forEach((b) => b.addEventListener('click', () => {
        if (votes[id]) return;
        const choice = b.getAttribute('data-gs-vote');
        const count = b.querySelector('[data-gs-vote-count]');
        if (count) count.textContent = String((parseInt(count.textContent, 10) || 0) + 1);
        votes[id] = choice; writeVotes(votes); mark(choice);
        const message = this.dataset.gsToastVote || 'Thanks for your feedback';
        if (typeof toast === 'function') toast(message); else emit('gs:toast', { message });
      }));
    });
  }
}

if (!customElements.get('gs-reviews')) customElements.define('gs-reviews', GsReviews);
on('gs:tabs:select', () => {}); // keeps the event-bus import live for future filters from other sections
