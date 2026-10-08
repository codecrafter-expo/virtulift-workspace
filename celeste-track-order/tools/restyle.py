# Replaces the {% stylesheet %} body of each cl-track-* section so the page
# matches the live collection/product design system. Values are the ones read
# off MAIN with getComputedStyle; see assets/cl-track.css for the source table.
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "theme", "sections")

HERO = r"""
  /* Shared tokens, buttons and cards live in assets/cl-track.css. */

  .cl-tk-hero { background: var(--tk-canvas); }

  .cl-tk-hero__head { text-align: center; max-width: 640px; margin-inline: auto; }
  .cl-tk-hero__head .cl-tk-eyebrow { justify-content: center; }

  /* Matches the PDP h1 treatment: DM Sans 600, no tracking, #333333. */
  .cl-tk-hero__title {
    margin: 0;
    font-family: var(--tk-font-head);
    font-size: clamp(30px, 5vw, 44px);
    font-weight: 600;
    line-height: 1.18;
    color: var(--tk-ink);
    text-wrap: balance;
  }
  .cl-tk-hero__sub {
    margin: 14px auto 0;
    max-width: 52ch;
    font-family: var(--tk-font-body);
    font-size: 16px; line-height: 1.6;
    color: var(--tk-muted);
    text-wrap: pretty;
  }

  /* ---- lookup card --------------------------------------------------------- */
  .cl-tk-lookup { margin-top: 32px; }
  .cl-tk-lookup__card {
    background: var(--tk-paper);
    border: 1px solid var(--tk-line);
    border-radius: var(--tk-r-lg);
    padding: 22px;
    max-width: 660px;
    margin-inline: auto;
  }
  .cl-tk-lookup__label {
    display: block;
    margin-bottom: 10px;
    font-family: var(--tk-font-ui);
    font-size: 13px; font-weight: 700;
    letter-spacing: 0.12em; text-transform: uppercase;
    color: var(--tk-ink);
  }

  .cl-tk-field {
    display: grid;
    grid-template-columns: auto 1fr;
    align-items: center;
    gap: 10px;
    background: var(--tk-paper);
    border: 1px solid var(--tk-line-2);
    border-radius: var(--tk-r-sm);
    padding: 5px 5px 5px 14px;
    transition: border-color 180ms var(--tk-ease), box-shadow 180ms var(--tk-ease);
  }
  .cl-tk-field:focus-within {
    border-color: var(--tk-green);
    box-shadow: 0 0 0 3px rgb(36 67 23 / 0.12);
  }
  .cl-tk-field__icon { display: inline-flex; color: var(--tk-muted); flex: none; }

  /* Scoped two-deep on purpose. base.css styles input[type='text'] (0,1,1),
     which beats a single class and repaints this field with the theme's
     lavender --color-background and violet --color-text. (0,2,0) wins.
     Monospace is kept for the number itself: it is a code to read back and
     compare character by character, so legibility beats brand consistency
     here. Every other control on the page uses the theme's own fonts. */
  .cl-tk .cl-tk-field__input {
    width: 100%;
    min-height: 46px;
    padding: 0;
    border: 0;
    background-color: transparent;
    outline: none;
    box-shadow: none;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 16px; /* 16px floor: anything smaller zooms the page on iOS focus */
    letter-spacing: 0.04em;
    color: var(--tk-ink);
  }
  .cl-tk .cl-tk-field__input::placeholder { color: var(--tk-muted-2); letter-spacing: 0.02em; }
  .cl-tk .cl-tk-field__input[aria-invalid="true"] { color: var(--tk-alert); }
  .cl-tk .cl-tk-field__input:focus,
  .cl-tk .cl-tk-field__input:focus-visible { outline: none; box-shadow: none; border: 0; }

  .cl-tk-field__go { grid-column: 1 / -1; width: 100%; }

  /* Phone: the composite pill reads badly once the button wraps to its own
     row, because the button ends up sitting inside the field's border. So
     below 640px the wrapper goes transparent and the input carries its own. */
  @media (max-width: 639px) {
    .cl-tk-field {
      grid-template-columns: 1fr;
      gap: 10px;
      padding: 0;
      background: transparent;
      border: 0;
    }
    .cl-tk-field:focus-within { box-shadow: none; }
    .cl-tk-field__icon { display: none; }
    .cl-tk .cl-tk-field__input {
      min-height: 52px;
      padding-inline: 14px;
      background-color: var(--tk-paper);
      border: 1px solid var(--tk-line-2);
      border-radius: var(--tk-r-sm);
    }
    .cl-tk .cl-tk-field__input:focus,
    .cl-tk .cl-tk-field__input:focus-visible {
      border: 1px solid var(--tk-green);
      box-shadow: 0 0 0 3px rgb(36 67 23 / 0.12);
    }
  }

  @media (min-width: 640px) {
    .cl-tk-lookup__card { padding: 26px; }
    .cl-tk-field { grid-template-columns: auto 1fr auto; }
    .cl-tk-field__go { grid-column: auto; width: auto; min-height: 46px; padding-inline: 20px; }
  }

  .cl-tk-hint {
    margin: 10px 2px 0;
    font-family: var(--tk-font-body);
    font-size: 14px; line-height: 1.5; color: var(--tk-muted);
  }
  .cl-tk-error {
    display: flex; gap: 8px;
    margin: 10px 2px 0;
    font-family: var(--tk-font-body);
    font-size: 14px; line-height: 1.5; font-weight: 500;
    color: var(--tk-alert);
  }
  .cl-tk-error[hidden] { display: none; }

  /* ---- recent chips, copied from the collection filter pill ---------------- */
  .cl-tk-recent { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; margin-top: 16px; }
  .cl-tk-recent[hidden] { display: none; }
  .cl-tk-recent__label {
    font-family: var(--tk-font-ui);
    font-size: 12px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase;
    color: var(--tk-muted);
  }
  .cl-tk-recent__chips { display: flex; flex-wrap: wrap; gap: 8px; }
  .cl-tk-chip {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 13px; letter-spacing: 0.03em;
    padding: 8px 14px;
    background: var(--tk-paper);
    border: 0.8px solid var(--tk-line-strong);
    border-radius: 24px;
    color: var(--tk-ink-strong);
    cursor: pointer;
    transition: background-color 160ms var(--tk-ease);
  }
  @media (hover: hover) { .cl-tk-chip:hover { background: var(--tk-canvas); } }

  /* ---- result card --------------------------------------------------------- */
  .cl-tk-result:empty { display: none; }
  .cl-tk-card--result {
    max-width: 660px;
    margin: 18px auto 0;
    animation: cl-tk-rise 360ms var(--tk-ease) both;
  }
  @keyframes cl-tk-rise { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }

  .cl-tk-numrow {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    margin-top: 18px; padding: 13px 15px;
    background: var(--tk-canvas);
    border: 1px solid var(--tk-line);
    border-radius: var(--tk-r-md);
  }
  .cl-tk-numrow__left { display: flex; flex-direction: column; gap: 3px; min-width: 0; }
  .cl-tk-numrow__label {
    font-family: var(--tk-font-ui);
    font-size: 11px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase;
    color: var(--tk-muted);
  }
  .cl-tk-numrow__value {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 14px; letter-spacing: 0.03em; color: var(--tk-ink-strong);
    overflow-wrap: anywhere;
  }
  .cl-tk-copy {
    flex: none;
    display: inline-flex; align-items: center; gap: 6px;
    padding: 9px 13px;
    font-family: var(--tk-font-ui);
    font-size: 13px; font-weight: 500;
    background: var(--tk-paper);
    border: 0.8px solid var(--tk-line-strong);
    border-radius: var(--tk-r-sm);
    color: var(--tk-ink-strong);
    cursor: pointer;
    transition: color 160ms var(--tk-ease), border-color 160ms var(--tk-ease);
  }
  .cl-tk-copy.is-done { color: var(--tk-green); border-color: var(--tk-green); }

  .cl-tk-card__foot {
    margin: 16px 0 0;
    padding-top: 15px;
    border-top: 1px solid var(--tk-line);
    font-family: var(--tk-font-body);
    font-size: 14px; line-height: 1.6; color: var(--tk-muted);
  }

  /* ---- helper disclosure --------------------------------------------------- */
  .cl-tk-helper {
    max-width: 660px;
    margin: 16px auto 0;
    border: 1px solid var(--tk-line);
    border-radius: var(--tk-r-lg);
    background: var(--tk-paper);
    overflow: hidden;
  }
  .cl-tk-helper__summary {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 16px 18px;
    font-family: var(--tk-font-ui);
    font-size: 16px; font-weight: 500;
    color: var(--tk-ink);
    cursor: pointer;
    list-style: none;
  }
  .cl-tk-helper__summary::-webkit-details-marker { display: none; }
  .cl-tk-helper__chev {
    flex: none; width: 9px; height: 9px;
    border-right: 1.6px solid currentColor; border-bottom: 1.6px solid currentColor;
    transform: rotate(45deg) translate(-2px, -2px);
    transition: transform 240ms var(--tk-ease);
    opacity: 0.6;
  }
  .cl-tk-helper[open] .cl-tk-helper__chev { transform: rotate(-135deg) translate(-2px, -2px); }
  .cl-tk-helper__body {
    padding: 0 18px 18px;
    font-family: var(--tk-font-body);
    font-size: 15px; line-height: 1.7; color: var(--tk-muted);
  }
  .cl-tk-helper__body :where(p):first-child { margin-top: 0; }
  .cl-tk-helper__body :where(p):last-child { margin-bottom: 0; }
  .cl-tk-helper__body :where(strong) { color: var(--tk-ink); font-weight: 700; }
  .cl-tk-helper__body :where(a) { color: var(--tk-green); text-underline-offset: 3px; }
"""

ORDERS = r"""
  /* Tokens, buttons, cards, headings and the status chip live in
     assets/cl-track.css. Only order-list rules belong here. */
  .cl-tk-orders { background: var(--tk-paper); }

  .cl-tk-orderlist { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 14px; }

  .cl-tk-order {
    background: var(--tk-paper);
    border: 1px solid var(--tk-line);
    border-radius: var(--tk-r-lg);
    padding: 20px;
    transition: border-color 200ms var(--tk-ease);
  }
  @media (min-width: 640px) { .cl-tk-order { padding: 22px; } }
  .cl-tk-order--feature { border-color: var(--tk-line-strong); }
  @media (hover: hover) { .cl-tk-order:hover { border-color: var(--tk-line-2); } }

  .cl-tk-order__top {
    display: flex; align-items: flex-start; justify-content: space-between;
    gap: 12px; flex-wrap: wrap;
  }
  .cl-tk-order__ident { display: flex; flex-direction: column; gap: 3px; }
  .cl-tk-order__name {
    font-family: var(--tk-font-head);
    font-size: 18px; font-weight: 600; color: var(--tk-ink);
  }
  .cl-tk-order__date { font-family: var(--tk-font-body); font-size: 14px; color: var(--tk-muted); }

  .cl-tk-order__items { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-top: 16px; }
  .cl-tk-thumbs { display: flex; }
  .cl-tk-thumb {
    width: 44px; height: 44px; flex: none;
    border-radius: var(--tk-r-sm);
    overflow: hidden;
    background: var(--tk-canvas-2);
    border: 1px solid var(--tk-paper);
    box-shadow: 0 0 0 1px var(--tk-line);
    margin-inline-start: -8px;
    display: inline-flex; align-items: center; justify-content: center;
  }
  .cl-tk-thumb:first-child { margin-inline-start: 0; }
  .cl-tk-thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .cl-tk-thumb__ph { color: var(--tk-muted); display: inline-flex; }
  .cl-tk-thumb--more {
    font-family: var(--tk-font-ui);
    font-size: 13px; font-weight: 500; color: var(--tk-muted);
    background: var(--tk-canvas);
  }
  .cl-tk-order__count { font-family: var(--tk-font-body); font-size: 14px; color: var(--tk-muted); }
  .cl-tk-order__dot { margin-inline: 6px; opacity: 0.6; }

  /* ---- shipments ----------------------------------------------------------- */
  .cl-tk-ships { display: flex; flex-direction: column; gap: 10px; margin-top: 16px; }
  .cl-tk-ship {
    display: flex; gap: 12px;
    padding: 14px 16px;
    background: var(--tk-canvas);
    border: 1px solid var(--tk-line);
    border-radius: var(--tk-r-md);
  }
  .cl-tk-ship__icon { flex: none; color: var(--tk-green); display: inline-flex; padding-top: 1px; }
  .cl-tk-ship__body { min-width: 0; flex: 1; }
  .cl-tk-ship__head {
    margin: 0;
    font-family: var(--tk-font-ui);
    font-size: 11px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase;
    color: var(--tk-muted);
  }
  .cl-tk-ship__num { margin: 6px 0 0; display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px; }
  .cl-tk-ship__num--pending {
    display: block;
    font-family: var(--tk-font-body);
    font-size: 14px; line-height: 1.6; color: var(--tk-muted);
  }
  .cl-tk-ship__carrier { font-family: var(--tk-font-ui); font-size: 14px; font-weight: 700; color: var(--tk-ink); }
  .cl-tk-ship__code {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 13px; letter-spacing: 0.03em; color: var(--tk-ink-strong);
    overflow-wrap: anywhere;
  }
  .cl-tk-ship__extra { margin: 6px 0 0; font-family: var(--tk-font-body); font-size: 13px; color: var(--tk-muted); }
  .cl-tk-ship__actions { margin-top: 12px; }

  /* Not-shipped-yet is neutral, not warned. The live theme's only warm colour
     is #B40A0A, which means sale or error, so a normal waiting order must not
     borrow it. */
  .cl-tk-ship--none { background: var(--tk-canvas-2); border-color: var(--tk-line-2); }
  .cl-tk-ship--none .cl-tk-ship__icon { color: var(--tk-ink); }

  .cl-tk-order__foot { margin-top: 16px; padding-top: 14px; border-top: 1px solid var(--tk-line); }

  /* ---- pager --------------------------------------------------------------- */
  .cl-tk-pager {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    margin-top: 20px; padding-top: 18px; border-top: 1px solid var(--tk-line);
  }
  .cl-tk-pager__step {
    font-family: var(--tk-font-ui);
    font-size: 14px; font-weight: 500; color: var(--tk-ink-strong); text-decoration: none;
    padding: 10px 18px; border: 0.8px solid var(--tk-line-strong); border-radius: 24px;
  }
  .cl-tk-pager__step.is-off { opacity: 0.35; border-style: dashed; }
  .cl-tk-pager__count { font-family: var(--tk-font-body); font-size: 14px; color: var(--tk-muted); }

  /* ---- empty + signed out -------------------------------------------------- */
  .cl-tk-empty { text-align: left; }
  .cl-tk-empty .cl-tk-card__badge { margin-bottom: 14px; }
  .cl-tk-empty .cl-tk-card__title { margin-top: 0; }

  .cl-tk-signin {
    text-align: center;
    max-width: 600px; margin-inline: auto;
    background: var(--tk-canvas);
    border: 1px solid var(--tk-line);
    border-radius: var(--tk-r-lg);
    padding: 30px 22px;
  }
  @media (min-width: 640px) { .cl-tk-signin { padding: 38px 34px; } }
  .cl-tk-signin__badge {
    display: inline-flex; align-items: center; justify-content: center;
    width: 52px; height: 52px; margin-bottom: 16px;
    border-radius: 50%;
    background: var(--tk-paper);
    border: 1px solid var(--tk-line);
    color: var(--tk-green);
  }
  .cl-tk-signin__title {
    margin: 0;
    font-family: var(--tk-font-head);
    font-size: clamp(22px, 3.2vw, 28px); font-weight: 600; line-height: 1.25;
    color: var(--tk-ink);
    text-wrap: balance;
  }
  .cl-tk-signin__sub {
    margin: 12px auto 0; max-width: 46ch;
    font-family: var(--tk-font-body);
    font-size: 16px; line-height: 1.6; color: var(--tk-muted);
  }
  .cl-tk-signin__cta { margin-top: 20px; }
  .cl-tk-signin__cta .cl-tk-btn { width: 100%; }
  @media (min-width: 480px) { .cl-tk-signin__cta .cl-tk-btn { width: auto; min-width: 280px; } }

  .cl-tk-signin__points {
    list-style: none; margin: 22px 0 0; padding: 0;
    display: flex; flex-direction: column; gap: 10px;
    text-align: left; max-width: 430px; margin-inline: auto;
  }
  .cl-tk-signin__points li {
    display: flex; align-items: flex-start; gap: 10px;
    font-family: var(--tk-font-body);
    font-size: 15px; line-height: 1.55; color: var(--tk-ink);
  }
  .cl-tk-signin__points svg { flex: none; margin-top: 3px; color: var(--tk-green); }

  .cl-tk-editor-note {
    max-width: 600px; margin: 16px auto 0;
    padding: 12px 16px;
    font-family: var(--tk-font-body);
    font-size: 14px; line-height: 1.6; color: var(--tk-ink);
    background: var(--tk-canvas-2);
    border: 1px dashed var(--tk-line-2);
    border-radius: var(--tk-r-sm);
  }
"""

JOURNEY = r"""
  .cl-tk-journey { background: var(--tk-canvas); }

  .cl-tk-steps { list-style: none; margin: 0; padding: 0; }
  .cl-tk-step { display: grid; grid-template-columns: 36px 1fr; gap: 16px; }

  .cl-tk-step__rail { display: flex; flex-direction: column; align-items: center; }
  .cl-tk-step__dot {
    flex: none;
    display: inline-flex; align-items: center; justify-content: center;
    width: 36px; height: 36px;
    border-radius: 50%;
    background: var(--tk-paper);
    border: 1px solid var(--tk-line-2);
    color: var(--tk-green);
  }
  .cl-tk-step__line {
    flex: 1; width: 1px; min-height: 22px;
    background: var(--tk-line-2);
    margin-block: 6px;
  }

  .cl-tk-step__body { padding-bottom: 26px; }
  .cl-tk-step:last-child .cl-tk-step__body { padding-bottom: 0; }
  .cl-tk-step__head {
    display: flex; align-items: baseline; justify-content: space-between;
    gap: 10px; flex-wrap: wrap;
    padding-top: 7px;
  }
  .cl-tk-step__title {
    margin: 0;
    font-family: var(--tk-font-head);
    font-size: 17px; font-weight: 600; color: var(--tk-ink);
  }
  .cl-tk-step__timing {
    font-family: var(--tk-font-ui);
    font-size: 12px; font-weight: 500; letter-spacing: 0.06em; text-transform: uppercase;
    color: var(--tk-muted);
    background: var(--tk-paper);
    border: 1px solid var(--tk-line);
    border-radius: var(--tk-r-pill);
    padding: 4px 12px;
    white-space: nowrap;
  }
  .cl-tk-step__text {
    margin-top: 7px;
    font-family: var(--tk-font-body);
    font-size: 15px; line-height: 1.7; color: var(--tk-muted);
  }
  .cl-tk-step__text :where(p):first-child { margin-top: 0; }
  .cl-tk-step__text :where(p):last-child { margin-bottom: 0; }
  .cl-tk-step__text :where(strong) { color: var(--tk-ink); font-weight: 700; }
  .cl-tk-step__text :where(a) { color: var(--tk-green); text-underline-offset: 3px; }

  /* ---- callout ------------------------------------------------------------- */
  .cl-tk-callout {
    display: flex; gap: 14px;
    margin-top: 30px;
    padding: 20px;
    background: var(--tk-green-soft);
    border: 1px solid rgb(36 67 23 / 0.25);
    border-radius: var(--tk-r-lg);
  }
  @media (min-width: 640px) { .cl-tk-callout { padding: 24px; } }
  .cl-tk-callout__icon { flex: none; color: var(--tk-green); display: inline-flex; padding-top: 2px; }
  .cl-tk-callout__title {
    margin: 0;
    font-family: var(--tk-font-head);
    font-size: 17px; font-weight: 600; color: var(--tk-ink);
  }
  .cl-tk-callout__text {
    margin-top: 8px;
    font-family: var(--tk-font-body);
    font-size: 15px; line-height: 1.7; color: var(--tk-ink);
  }
  .cl-tk-callout__text :where(p):first-child { margin-top: 0; }
  .cl-tk-callout__text :where(p):last-child { margin-bottom: 0; }
  .cl-tk-callout__text :where(strong) { color: var(--tk-ink); font-weight: 700; }
  .cl-tk-callout__cta { margin-top: 14px; }
"""

WINDOWS = r"""
  .cl-tk-windows { background: var(--tk-paper); }

  .cl-tk-rates {
    border: 1px solid var(--tk-line);
    border-radius: var(--tk-r-lg);
    overflow: hidden;
  }
  .cl-tk-rates__head {
    display: none;
    padding: 13px 20px;
    background: var(--tk-canvas);
    border-bottom: 1px solid var(--tk-line);
    font-family: var(--tk-font-ui);
    font-size: 12px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase;
    color: var(--tk-muted);
  }
  .cl-tk-rates__list { list-style: none; margin: 0; padding: 0; }

  .cl-tk-rate { padding: 18px 20px; border-bottom: 1px solid var(--tk-line); }
  .cl-tk-rate:last-child { border-bottom: 0; }
  .cl-tk-rate--hi { background: var(--tk-green-soft); }

  .cl-tk-rate__title {
    display: block;
    font-family: var(--tk-font-head);
    font-size: 16px; font-weight: 600; color: var(--tk-ink);
  }
  .cl-tk-rate__note {
    display: block; margin-top: 3px;
    font-family: var(--tk-font-body);
    font-size: 14px; line-height: 1.5; color: var(--tk-muted);
  }

  .cl-tk-rate__cell { display: flex; align-items: baseline; gap: 8px; margin-top: 8px; }
  .cl-tk-rate__k {
    font-family: var(--tk-font-ui);
    font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
    color: var(--tk-muted); min-width: 62px;
  }
  .cl-tk-rate__v { font-family: var(--tk-font-body); font-size: 15px; color: var(--tk-ink); }
  .cl-tk-rate__v--price { font-family: var(--tk-font-ui); font-weight: 700; color: var(--tk-ink-strong); }
  .cl-tk-rate--hi .cl-tk-rate__v--price { color: var(--tk-green); }

  /* Three-column table from tablet up. Below that each row stacks with its
     own labels, which is why the labels exist in the markup at all. */
  @media (min-width: 700px) {
    .cl-tk-rates__head,
    .cl-tk-rate {
      display: grid;
      grid-template-columns: minmax(0, 2.2fr) minmax(0, 1.3fr) minmax(0, 0.9fr);
      gap: 16px;
      align-items: center;
    }
    .cl-tk-rate__cell { margin-top: 0; }
    .cl-tk-rate__k { display: none; }
    .cl-tk-rates__head { display: grid; }
    .cl-tk-rates__head span:last-child { text-align: right; }
    .cl-tk-rate__cell:last-child { justify-content: flex-end; }
  }

  .cl-tk-windows__note {
    margin-top: 18px;
    font-family: var(--tk-font-body);
    font-size: 14px; line-height: 1.7; color: var(--tk-muted);
  }
  .cl-tk-windows__note :where(p):first-child { margin-top: 0; }
  .cl-tk-windows__note :where(p):last-child { margin-bottom: 0; }
  .cl-tk-windows__note :where(strong) { color: var(--tk-ink); font-weight: 700; }
  .cl-tk-windows__note :where(a) { color: var(--tk-green); text-underline-offset: 3px; }
"""

FAQ = r"""
  .cl-tk-faq { background: var(--tk-canvas); }

  .cl-tk-qs { border-top: 1px solid var(--tk-line); }
  .cl-tk-q { border-bottom: 1px solid var(--tk-line); }
  .cl-tk-q__h { margin: 0; }

  .cl-tk-q__btn {
    display: flex; align-items: flex-start; justify-content: space-between; gap: 16px;
    width: 100%;
    padding: 18px 2px;
    background: none; border: 0;
    text-align: left;
    cursor: pointer;
    font-family: var(--tk-font-ui);
    font-size: 16px; font-weight: 500; line-height: 1.5;
    color: var(--tk-ink);
    transition: color 180ms var(--tk-ease);
  }
  @media (hover: hover) { .cl-tk-q__btn:hover { color: var(--tk-green); } }

  /* Plus/minus drawn in CSS so the control has no icon dependency and the
     state change is visible without colour. */
  .cl-tk-q__sign { position: relative; flex: none; width: 14px; height: 14px; margin-top: 5px; }
  .cl-tk-q__sign::before,
  .cl-tk-q__sign::after {
    content: '';
    position: absolute;
    inset: 50% 0 auto 0;
    height: 1.6px;
    background: currentColor;
    border-radius: 2px;
    transform: translateY(-50%);
    transition: transform 260ms var(--tk-ease), opacity 200ms var(--tk-ease);
  }
  .cl-tk-q__sign::after { transform: translateY(-50%) rotate(90deg); }
  .cl-tk-q.is-open .cl-tk-q__sign::after { transform: translateY(-50%) rotate(0deg); opacity: 0; }

  .cl-tk-q__panel { padding: 0 2px 20px; }
  .cl-tk-q__panel[hidden] { display: none; }
  .cl-tk-q__body {
    max-width: 68ch;
    font-family: var(--tk-font-body);
    font-size: 15px; line-height: 1.75; color: var(--tk-muted);
  }
  .cl-tk-q__body :where(p):first-child { margin-top: 0; }
  .cl-tk-q__body :where(p):last-child { margin-bottom: 0; }
  .cl-tk-q__body :where(strong) { color: var(--tk-ink); font-weight: 700; }
  .cl-tk-q__body :where(a) { color: var(--tk-green); text-underline-offset: 3px; }
  .cl-tk-q__body :where(ul) { margin: 8px 0; padding-inline-start: 20px; }
  .cl-tk-q__body :where(li) { margin-block: 5px; }

  /* ---- still need help ----------------------------------------------------- */
  .cl-tk-help {
    text-align: center;
    margin-top: 38px;
    padding: 30px 22px;
    background: var(--tk-paper);
    border: 1px solid var(--tk-line);
    border-radius: var(--tk-r-lg);
  }
  @media (min-width: 640px) { .cl-tk-help { padding: 38px 34px; } }
  .cl-tk-help__badge {
    display: inline-flex; align-items: center; justify-content: center;
    width: 48px; height: 48px; margin-bottom: 16px;
    border-radius: 50%;
    background: var(--tk-green-soft);
    color: var(--tk-green);
  }
  .cl-tk-help__title {
    margin: 0;
    font-family: var(--tk-font-head);
    font-size: clamp(21px, 3vw, 26px); font-weight: 600; line-height: 1.25;
    color: var(--tk-ink);
    text-wrap: balance;
  }
  .cl-tk-help__sub {
    margin: 10px auto 0; max-width: 48ch;
    font-family: var(--tk-font-body);
    font-size: 16px; line-height: 1.6; color: var(--tk-muted);
  }
  .cl-tk-help .cl-tk-actions { justify-content: center; margin-top: 20px; }
  @media (min-width: 560px) { .cl-tk-help .cl-tk-actions .cl-tk-btn { flex: 0 1 auto; } }
  .cl-tk-help__foot { margin: 16px 0 0; font-family: var(--tk-font-body); font-size: 14px; color: var(--tk-muted); }
"""

BODIES = {
    "cl-track-hero.liquid": HERO,
    "cl-track-orders.liquid": ORDERS,
    "cl-track-journey.liquid": JOURNEY,
    "cl-track-windows.liquid": WINDOWS,
    "cl-track-faq.liquid": FAQ,
}

PAT = re.compile(r"(\{%\s*stylesheet\s*%\})(.*?)(\{%\s*endstylesheet\s*%\})", re.S)

for fn, body in BODIES.items():
    p = os.path.join(ROOT, fn)
    src = open(p, encoding="utf-8").read()
    m = PAT.search(src)
    if not m:
        sys.exit("no stylesheet block in " + fn)
    new = src[:m.start()] + m.group(1) + body + m.group(3) + src[m.end():]
    open(p, "w", encoding="utf-8").write(new)
    print("restyled %-26s  %5d -> %5d bytes of CSS" % (fn, len(m.group(2)), len(body)))

print("\ndone")
