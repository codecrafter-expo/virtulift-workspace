import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useEffect, useState} from 'preact/hooks';

/**
 * Thank-you page "Get it in another color" upsell. See shopify.extension.toml
 * for why it lives here and not in checkout.
 */

export default async () => {
  render(<AnotherColor />, document.body);
};

const SIZE_OPTION = /size/i;
const COLOR_OPTION = /colou?r/i;
const MAX_OFFERS = 3;

const PRODUCT_QUERY = `query CelesteThankYouUpsell($id: ID!) {
  product(id: $id) {
    title
    variants(first: 100) {
      nodes {
        id
        availableForSale
        price { amount currencyCode }
        image { url altText }
        selectedOptions { name value }
      }
    }
  }
}`;

function optionValue(options, pattern) {
  const hit = (options || []).find((o) => pattern.test(o.name));
  return hit ? hit.value : '';
}

/** The most expensive bought line whose variant has a colour option. */
function anchorLine(lines) {
  return lines
    .filter((line) => optionValue(line.merchandise && line.merchandise.selectedOptions, COLOR_OPTION))
    .sort((a, b) => Number(b.cost.totalAmount.amount) / b.quantity - Number(a.cost.totalAmount.amount) / a.quantity)[0];
}

function AnotherColor() {
  const settings = shopify.settings.value || {};
  const lines = shopify.lines.value || [];
  const anchor = anchorLine(lines);
  const productId = anchor && anchor.merchandise.product && anchor.merchandise.product.id;

  const [product, setProduct] = useState(null);

  useEffect(() => {
    let cancelled = false;
    if (!productId) return undefined;
    shopify
      .query(PRODUCT_QUERY, {variables: {id: productId}})
      .then((result) => {
        const data = /** @type {{product?: any} | undefined} */ (result && result.data);
        if (!cancelled) setProduct((data && data.product) || null);
      })
      .catch(() => {
        if (!cancelled) setProduct(null);
      });
    return () => {
      cancelled = true;
    };
  }, [productId]);

  if (!anchor || !product) return null;

  const boughtOptions = anchor.merchandise.selectedOptions || [];
  const size = optionValue(boughtOptions, SIZE_OPTION);
  const boughtColor = optionValue(boughtOptions, COLOR_OPTION);
  const otherOptions = boughtOptions.filter((o) => !SIZE_OPTION.test(o.name) && !COLOR_OPTION.test(o.name));

  // Same size and same non-colour options (e.g. length), different colour,
  // in stock; one offer per colour.
  const seen = new Set([boughtColor]);
  const offers = product.variants.nodes.filter((v) => {
    if (!v.availableForSale || !v.price) return false;
    const color = optionValue(v.selectedOptions, COLOR_OPTION);
    if (!color || seen.has(color)) return false;
    if (size && optionValue(v.selectedOptions, SIZE_OPTION) !== size) return false;
    const sameRest = otherOptions.every((o) =>
      (v.selectedOptions || []).some((s) => s.name === o.name && s.value === o.value),
    );
    if (!sameRest) return false;
    seen.add(color);
    return true;
  }).slice(0, MAX_OFFERS);
  if (!offers.length) return null;

  const storefront = String(shopify.shop.storefrontUrl || '').replace(/\/$/, '');
  if (!storefront) return null;
  const code = String(settings.discount_code || '').trim();
  const heading = String(settings.heading || '').trim() || 'Get it in another color';

  const linkFor = (variant) => {
    const numericId = String(variant.id).split('/').pop();
    return `${storefront}/cart/${numericId}:1${code ? `?discount=${encodeURIComponent(code)}` : ''}`;
  };
  const money = (price) =>
    shopify.i18n.formatCurrency(Number(price.amount), {currency: price.currencyCode});

  return (
    <s-box border="base" borderRadius="large" padding="base">
      <s-stack gap="base">
        <s-stack gap="none">
          <s-heading>{heading}</s-heading>
          <s-text color="subdued">
            {size ? `${product.title}, in your size (${size}).` : product.title}
          </s-text>
        </s-stack>
        {offers.map((variant) => {
          const color = optionValue(variant.selectedOptions, COLOR_OPTION);
          return (
            <s-grid key={variant.id} gridTemplateColumns="auto 1fr auto" gap="small-300" alignItems="center">
              {variant.image ? (
                <s-product-thumbnail src={variant.image.url} alt={variant.image.altText || color} size="small" />
              ) : (
                <s-box />
              )}
              <s-stack gap="none">
                <s-text type="strong">{color}</s-text>
                <s-text color="subdued">{money(variant.price)}</s-text>
              </s-stack>
              <s-button
                variant="secondary"
                href={linkFor(variant)}
                target="_blank"
                accessibilityLabel={`Buy ${product.title} in ${color}`}
              >
                Add
              </s-button>
            </s-grid>
          );
        })}
      </s-stack>
    </s-box>
  );
}
