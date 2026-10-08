import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useEffect, useState} from 'preact/hooks';

/**
 * One-tap free-shipping upsell. See shopify.extension.toml for the honesty
 * rules; the render guards below enforce them.
 */

export default async () => {
  render(<Upsell />, document.body);
};

// Must match celeste-checkout-banner and the $75 US rate condition.
const THRESHOLD = 75;
const CURRENCY = 'USD';
const COUNTRY = 'US';
const SIZE_OPTION = /size/i;

// The picked variant plus its siblings, so the offer can follow the size of
// what's already in the cart (a fixed size fits ~1 buyer in 3).
const VARIANT_QUERY = `query CelesteUpsellVariant($id: ID!) {
  node(id: $id) {
    ... on ProductVariant {
      id
      selectedOptions { name value }
      product {
        title
        variants(first: 100) {
          nodes {
            id
            title
            availableForSale
            price { amount currencyCode }
            image { url altText }
            selectedOptions { name value }
          }
        }
      }
    }
  }
}`;

function sumAmounts(items, pick) {
  return (items || []).reduce((total, item) => {
    const amount = Number(pick(item));
    return Number.isFinite(amount) ? total + amount : total;
  }, 0);
}

function optionValue(options, pattern) {
  const hit = (options || []).find((o) => pattern.test(o.name));
  return hit ? hit.value : '';
}

function optionNamed(options, name) {
  const wanted = String(name).toLowerCase();
  const hit = (options || []).find((o) => String(o.name).toLowerCase() === wanted);
  return hit ? hit.value : '';
}

/** Most common size among cart lines that have a size option. */
function cartSize(lines) {
  const counts = {};
  lines.forEach((line) => {
    const size = optionValue(line.merchandise && line.merchandise.selectedOptions, SIZE_OPTION);
    if (size) counts[size] = (counts[size] || 0) + line.quantity;
  });
  return Object.keys(counts).sort((a, b) => counts[b] - counts[a])[0] || '';
}

function Upsell() {
  const settings = shopify.settings.value || {};
  const variantId = String(settings.upsell_variant || '').trim();

  const [picked, setPicked] = useState(null);
  const [chosenId, setChosenId] = useState('');
  const [adding, setAdding] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    setPicked(null);
    setChosenId('');
    if (!variantId) return undefined;
    shopify
      .query(VARIANT_QUERY, {variables: {id: variantId}})
      .then((result) => {
        const data = /** @type {{node?: any} | undefined} */ (result && result.data);
        if (!cancelled) setPicked((data && data.node) || null);
      })
      .catch(() => {
        if (!cancelled) setPicked(null);
      });
    return () => {
      cancelled = true;
    };
  }, [variantId]);

  // Signal reads below re-render the block as the cart changes.
  const currency = shopify.localization.currency.value;
  const country = shopify.localization.country.value;
  const instructions = shopify.instructions.value;
  const lines = shopify.lines.value || [];

  if (!picked || !picked.product) return null;
  if (!currency || currency.isoCode !== CURRENCY) return null;
  if (country && country.isoCode !== COUNTRY) return null;
  if (!instructions || !instructions.lines || !instructions.lines.canAddCartLine) return null;

  // Siblings that differ from the picked variant only by size (same colour,
  // same length), in stock and priced in USD.
  const pickedOptions = picked.selectedOptions || [];
  const siblings = picked.product.variants.nodes.filter(
    (v) =>
      v.availableForSale &&
      v.price &&
      v.price.currencyCode === CURRENCY &&
      pickedOptions.every((o) => SIZE_OPTION.test(o.name) || optionNamed(v.selectedOptions, o.name) === o.value),
  );
  if (!siblings.length) return null;

  // Don't offer anything from this product that's already in the cart.
  const siblingIds = new Set(siblings.map((v) => v.id));
  if (lines.some((line) => line.merchandise && siblingIds.has(line.merchandise.id))) return null;

  const preferredSize = cartSize(lines);
  const bySize = siblings.find((v) => optionValue(v.selectedOptions, SIZE_OPTION) === preferredSize);
  const variant =
    siblings.find((v) => v.id === chosenId) ||
    bySize ||
    siblings.find((v) => v.id === picked.id) ||
    siblings[0];

  const lineTotal = sumAmounts(lines, (line) => line.cost && line.cost.totalAmount && line.cost.totalAmount.amount);
  const orderDiscounts = sumAmounts(
    shopify.discountAllocations.value,
    (a) => a.discountedAmount && a.discountedAmount.amount,
  );
  const total = lineTotal - orderDiscounts;
  const gap = Math.round((THRESHOLD - total) * 100) / 100;
  const price = Number(variant.price.amount);
  // An order-level % code also discounts the added item. Treat any current
  // order discount as a rate: exact for % codes, conservative for $-off codes.
  const rate = lineTotal > 0 ? Math.min(1, Math.max(0, orderDiscounts / lineTotal)) : 0;
  const effectiveAdd = price * (1 - rate);

  // Only promise free shipping when this one item actually covers the gap.
  if (!(gap > 0) || !(effectiveAdd >= gap)) return null;

  const money = (value) => shopify.i18n.formatCurrency(value, {currency: CURRENCY});
  const heading = String(settings.heading || '').trim() || 'Unlock free US shipping';
  const otherOptions = (variant.selectedOptions || [])
    .filter((o) => !SIZE_OPTION.test(o.name))
    .map((o) => o.value)
    .join(' / ');
  const sizes = siblings
    .map((v) => ({id: v.id, size: optionValue(v.selectedOptions, SIZE_OPTION)}))
    .filter((s) => s.size);

  async function handleAdd() {
    setAdding(true);
    setError('');
    try {
      const result = await shopify.applyCartLinesChange({
        type: 'addCartLine',
        merchandiseId: variant.id,
        quantity: 1,
      });
      if (result.type === 'error') setError("We couldn't add it. Please try again.");
    } catch {
      setError("We couldn't add it. Please try again.");
    } finally {
      setAdding(false);
    }
  }

  return (
    <s-box border="base" borderRadius="large" padding="base">
      <s-stack gap="small-200">
        <s-text type="strong" tone="success">
          {heading}
        </s-text>
        <s-grid gridTemplateColumns="auto 1fr auto" gap="small-300" alignItems="center">
          {variant.image ? (
            <s-product-thumbnail
              src={variant.image.url}
              alt={variant.image.altText || picked.product.title}
              size="small"
            />
          ) : (
            <s-box />
          )}
          <s-stack gap="none">
            <s-text type="strong">{picked.product.title}</s-text>
            {otherOptions ? (
              <s-text type="small" color="subdued">
                {otherOptions}
              </s-text>
            ) : null}
            <s-text>{money(price)}</s-text>
          </s-stack>
          <s-button
            variant="secondary"
            loading={adding}
            accessibilityLabel={`Add ${picked.product.title} to your order`}
            onClick={handleAdd}
          >
            Add
          </s-button>
        </s-grid>
        {sizes.length > 1 ? (
          <s-select
            label="Size"
            value={variant.id}
            onChange={(event) => {
              const select = /** @type {{value?: string}} */ (/** @type {unknown} */ (event.currentTarget));
              setChosenId(String((select && select.value) || ''));
            }}
          >
            {sizes.map((s) => (
              <s-option key={s.id} value={s.id}>
                {s.size}
              </s-option>
            ))}
          </s-select>
        ) : null}
        <s-text type="small" color="subdued">
          {`You're ${money(gap)} away. Add it and your order qualifies for free US standard shipping.`}
        </s-text>
        {error ? <s-text tone="critical">{error}</s-text> : null}
      </s-stack>
    </s-box>
  );
}
