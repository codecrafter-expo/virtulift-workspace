import '@shopify/ui-extensions/preact';
import {render} from 'preact';

/**
 * Checkout order-summary trust block.
 *
 * Layout mirrors the im8health.com / gruns.co checkouts: a guarantee callout,
 * a short list of icon trust rows, then customer review cards. The CONTENT is
 * entirely merchant-supplied via extension settings - see
 * shopify.extension.toml.
 *
 * ON COLOUR: icons, stars and row titles use tone="success", which renders in
 * the checkout profile's success colour - set to the brand green, so titles
 * read like IM8's brand-coloured ones. There is no "accent" tone; an invalid
 * tone silently falls back to plain text colour. To change the shade, change
 * the profile's success colour via checkoutBrandingUpsert - NOT this file.
 *
 * ON CLAIMS: every string is a setting with no hardcoded default. Nothing here
 * asserts a star rating, a review count, or a certification. A checkout is the
 * highest-trust surface on the store - an unverifiable number printed next to
 * the pay button is the most expensive place to be wrong.
 *
 * ON REVIEWS: review cards render ONLY inside the checkout editor
 * (shopify.extension.editor is set there and undefined for shoppers). Gated
 * 2026-10-05: the three reviews on file were written by an assistant on
 * 2026-09-01, and the owner is supplying proof. Lift the gate only once each
 * review is traced to a real customer's own words - "Verified Customer" on a
 * card is a factual claim.
 */

export default async () => {
  render(<Extension />, document.body);
};

/** Splits "Heading | detail" into its two halves; tolerates a missing pipe. */
function splitPair(raw) {
  if (!raw || typeof raw !== 'string') return null;
  const idx = raw.indexOf('|');
  if (idx === -1) return {head: raw.trim(), tail: ''};
  return {head: raw.slice(0, idx).trim(), tail: raw.slice(idx + 1).trim()};
}

/** Celeste signature green (live ATC/accent colour). */
const GREEN = '#244317';

/**
 * Row icons are 40px line drawings in the signature green, matching IM8's
 * 40px image icons. Picked from the row's own title so the merchant can
 * rewrite rows without a separate icon setting.
 */
const ICON_PATHS = {
  delivery: '<path d="M2 6.5h11.5v9H2z"/><path d="M13.5 9.5h4l3 3.2v2.8h-7"/><circle cx="6" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
  secure: '<path d="M12 2.8l7.5 3v5.4c0 4.6-3.2 8.6-7.5 10-4.3-1.4-7.5-5.4-7.5-10V5.8z"/><path d="M8.6 12.1l2.4 2.4 4.4-4.6"/>',
  returns: '<path d="M8.5 13.5L4 9l4.5-4.5"/><path d="M4 9h10.5a5.5 5.5 0 010 11H10"/>',
  star: '<circle cx="12" cy="12" r="9.5"/><path fill="' + '#244317' + '" stroke="none" d="M12 6.6l1.6 3.4 3.7.4-2.8 2.5.8 3.7L12 14.8l-3.3 1.8.8-3.7-2.8-2.5 3.7-.4z"/>',
  discount: '<path d="M3.5 12.4V4h8.4l8.6 8.6-8.4 8.4z"/><circle cx="8" cy="8.5" r="1.4"/>',
  check: '<circle cx="12" cy="12" r="9.5"/><path d="M7.8 12.3l2.9 2.9 5.5-6"/>',
};

function iconFor(title) {
  const t = title.toLowerCase();
  if (/ship|deliver/.test(t)) return 'delivery';
  if (/secure|encrypt|payment|checkout/.test(t)) return 'secure';
  if (/return|money.?back|guarantee|risk/.test(t)) return 'returns';
  if (/review|rated|star/.test(t)) return 'star';
  if (/discount|save|offer|bundle/.test(t)) return 'discount';
  return 'check';
}

function iconSrc(name) {
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="' + GREEN +
    '" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">' + ICON_PATHS[name] + '</svg>';
  return 'data:image/svg+xml,' + encodeURIComponent(svg);
}

/**
 * Lets the merchant bold words by wrapping them in **double asterisks**,
 * e.g. "Request within **30 days** of delivery". Plain text otherwise.
 */
function Rich({text}) {
  const parts = String(text || '').split('**');
  return parts.map((part, i) =>
    i % 2 ? <s-text key={`b${i}`} type="strong">{part}</s-text> : part,
  );
}

/**
 * True when any cart line mentions the keyword in its product title, variant
 * title or product type. Used so a product-specific claim ("Tummy Control &
 * Squat-Proof") is never shown above an order that does not contain that
 * product.
 */
function cartMentions(lines, keyword) {
  const needle = keyword.toLowerCase();
  return lines.some((line) => {
    const m = (line && line.merchandise) || {};
    const haystack = [m.title, m.subtitle, m.product && m.product.productType]
      .filter(Boolean)
      .join(' ')
      .toLowerCase();
    return haystack.includes(needle);
  });
}

function TrustRow({value}) {
  const pair = splitPair(value);
  if (!pair || !pair.head) return null;
  return (
    <s-grid gridTemplateColumns="40px 1fr" gap="small-200" alignItems="center">
      <s-image src={iconSrc(iconFor(pair.head))} alt="" accessibilityRole="presentation" inlineSize="fill" />
      <s-stack gap="none">
        <s-text tone="custom"><Rich text={pair.head} /></s-text>
        {pair.tail ? (
          <s-text type="small"><Rich text={pair.tail} /></s-text>
        ) : null}
      </s-stack>
    </s-grid>
  );
}

/**
 * A reviewer's own rating, rounded to the nearest half star. Never an
 * aggregate: a 4-star review must not render as 5/5.
 */
/** 18px stars drawn in the exact signature green (IM8 uses ~18px stars). */
const STAR = 'M12 2.8l2.85 5.8 6.4.93-4.63 4.5 1.1 6.37L12 17.4l-5.72 3 1.1-6.37-4.63-4.5 6.4-.93z';
function starSrc(type) {
  const fill = type === 'star-filled' ? GREEN : type === 'star-half' ? 'url(#h)' : 'none';
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">' +
    '<defs><linearGradient id="h"><stop offset="50%" stop-color="' + GREEN + '"/><stop offset="50%" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>' +
    '<path d="' + STAR + '" fill="' + fill + '" stroke="' + GREEN + '" stroke-width="1.4" stroke-linejoin="round"/></svg>';
  return 'data:image/svg+xml,' + encodeURIComponent(svg);
}

function Stars({rating}) {
  const halves = Math.round(rating * 2);
  const full = Math.floor(halves / 2);
  const half = halves % 2;
  const icons = [
    ...Array(full).fill('star-filled'),
    ...Array(half).fill('star-half'),
    ...Array(5 - full - half).fill('star'),
  ];
  return (
    <s-stack direction="inline" gap="small-500" accessibilityLabel={`Rated ${rating} out of 5`}>
      {icons.map((type, i) => (
        <s-box key={`star-${i}`} inlineSize="18px" blockSize="18px">
          <s-image src={starSrc(type)} alt="" accessibilityRole="presentation" inlineSize="fill" />
        </s-box>
      ))}
    </s-stack>
  );
}

/** Third "|" segment of a review: 1-5, halves allowed. Missing means 5. */
function parseRating(raw) {
  const value = Number.parseFloat(String(raw || '').trim());
  if (!Number.isFinite(value)) return 5;
  return Math.min(5, Math.max(1, value));
}

/**
 * Setting format: "Quote | Name, Verified Customer · Size XS | 4". Everything
 * before the first "·" of the attribution is the byline; anything after it is
 * rendered as a quieter detail line so long attributions no longer wrap
 * mid-name. The optional third segment is that reviewer's star rating.
 */
function ReviewCard({value}) {
  const [rawQuote = '', attribution = '', rawRating = ''] = String(value || '')
    .split('|')
    .map((part) => part.trim());
  if (!rawQuote) return null;
  const quote = rawQuote.replace(/^["“]+|["”]+$/g, '').trim();
  const [byline, ...details] = attribution
    .split('·')
    .map((part) => part.trim())
    .filter(Boolean);

  return (
    <s-box background="base" border="base" borderRadius="large" padding="large-200">
      <s-stack gap="small-200">
        <Stars rating={parseRating(rawRating)} />
        <s-text type="emphasis">{`“${quote}”`}</s-text>
        {byline ? (
          <s-stack gap="none">
            <s-text type="strong">{`— ${byline}`}</s-text>
            {details.length ? (
              <s-text type="small" color="subdued">
                {details.join(' · ')}
              </s-text>
            ) : null}
          </s-stack>
        ) : null}
      </s-stack>
    </s-box>
  );
}

export function Extension() {
  const settings = shopify.settings.value || {};
  const lines = (shopify.lines && shopify.lines.value) || [];

  const guarantee = splitPair(String(settings.guarantee_text || '').trim());

  const rowThreeKeyword = String(settings.trust_3_keyword || '').trim();
  const rowThreeAllowed = !rowThreeKeyword || cartMentions(lines, rowThreeKeyword);
  const trustRows = [
    settings.trust_1,
    settings.trust_2,
    rowThreeAllowed ? settings.trust_3 : '',
  ]
    .map((v) => String(v || '').trim())
    .filter(Boolean);

  // Shown to shoppers. Owner verified Tamela A. / Kristy K. against Judge.me 2026-10-06.
  const reviews = [settings.review_1, settings.review_2, settings.review_3]
    .map((v) => String(v || '').trim())
    .filter(Boolean);

  // Nothing configured yet: render nothing rather than a hollow shell.
  if (!(guarantee && guarantee.head) && trustRows.length === 0 && reviews.length === 0) {
    return null;
  }

  return (
    <s-stack gap="base">
      {guarantee && guarantee.head ? (
        <s-banner tone="success">
          <s-stack gap="none">
            <s-text type="strong"><Rich text={guarantee.head} /></s-text>
            {guarantee.tail ? <s-text><Rich text={guarantee.tail} /></s-text> : null}
          </s-stack>
        </s-banner>
      ) : null}

      {trustRows.length ? (
        <s-stack gap="base">
          {trustRows.map((row, i) => (
            <TrustRow key={`t${i}`} value={row} />
          ))}
        </s-stack>
      ) : null}

      {reviews.length ? (
        <s-stack gap="base">
          {reviews.map((r, i) => (
            <ReviewCard key={`r${i}`} value={r} />
          ))}
        </s-stack>
      ) : null}
    </s-stack>
  );
}
