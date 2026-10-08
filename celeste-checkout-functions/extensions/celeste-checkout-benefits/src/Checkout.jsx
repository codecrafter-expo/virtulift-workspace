import '@shopify/ui-extensions/preact';
import {render} from 'preact';

/**
 * Order-summary benefits strip (gruns.co pattern). Content comes entirely from
 * settings; see shopify.extension.toml for the claims rule.
 */

export default async () => {
  render(<Benefits />, document.body);
};

/** Splits "Title | detail" into its two halves; tolerates a missing pipe. */
function splitPair(raw) {
  const value = String(raw || '').trim();
  if (!value) return null;
  const idx = value.indexOf('|');
  if (idx === -1) return {head: value, tail: ''};
  return {head: value.slice(0, idx).trim(), tail: value.slice(idx + 1).trim()};
}

/** True when any cart line's title, variant title or product type has the keyword. */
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

function Benefits() {
  const settings = shopify.settings.value || {};
  const lines = (shopify.lines && shopify.lines.value) || [];

  const keyword = String(settings.keyword || '').trim();
  if (keyword && !cartMentions(lines, keyword)) return null;

  const items = [settings.item_1, settings.item_2, settings.item_3, settings.item_4]
    .map(splitPair)
    .filter((pair) => pair && pair.head);
  const imageUrl = String(settings.image_url || '').trim();
  if (!items.length && !imageUrl) return null;

  const heading = String(settings.heading || '').trim() || "Why you'll love it";

  return (
    <s-stack gap="small-300">
      <s-text type="strong">{heading}</s-text>
      {imageUrl ? (
        <s-image src={imageUrl} alt={heading} borderRadius="base" inlineSize="fill" loading="lazy" />
      ) : null}
      {items.length ? (
        <s-grid gridTemplateColumns="1fr 1fr" gap="small-300">
          {items.map((item, i) => (
            <s-grid key={`b${i}`} gridTemplateColumns="auto 1fr" gap="small-200" alignItems="start">
              <s-icon type="check-circle-filled" tone="success" size="small" />
              <s-stack gap="none">
                <s-text type="strong">{item.head}</s-text>
                {item.tail ? (
                  <s-text type="small" color="subdued">
                    {item.tail}
                  </s-text>
                ) : null}
              </s-stack>
            </s-grid>
          ))}
        </s-grid>
      ) : null}
    </s-stack>
  );
}
