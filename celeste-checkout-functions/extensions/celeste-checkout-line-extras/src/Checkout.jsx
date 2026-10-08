import '@shopify/ui-extensions/preact';
import {render} from 'preact';
import {useEffect, useState} from 'preact/hooks';

/**
 * Order-summary line extras (True Classic): MSRP strike-through and a Remove
 * link for package protection. See shopify.extension.toml.
 */

export default async () => {
  render(<LineExtras />, document.body);
};

const PROTECTION = /package protection/i;

const VARIANT_QUERY = `query CelesteLineMsrp($id: ID!) {
  node(id: $id) {
    ... on ProductVariant {
      price { amount currencyCode }
      compareAtPrice { amount currencyCode }
    }
  }
}`;

function LineExtras() {
  const line = shopify.target.value;
  const merchandise = line && line.merchandise;
  const variantId = merchandise ? merchandise.id : '';
  const isProtection = Boolean(merchandise && PROTECTION.test(merchandise.title || ''));

  const [prices, setPrices] = useState(null);
  const [removing, setRemoving] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setPrices(null);
    if (!variantId || isProtection) return undefined;
    shopify
      .query(VARIANT_QUERY, {variables: {id: variantId}})
      .then((result) => {
        const data = /** @type {{node?: any} | undefined} */ (result && result.data);
        if (!cancelled) setPrices((data && data.node) || null);
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, [variantId, isProtection]);

  if (!line) return null;

  if (isProtection) {
    const instructions = shopify.instructions.value;
    if (!instructions || !instructions.lines || !instructions.lines.canRemoveCartLine) return null;
    async function handleRemove() {
      if (removing) return;
      setRemoving(true);
      try {
        await shopify.applyCartLinesChange({type: 'removeCartLine', id: line.id, quantity: line.quantity});
      } finally {
        setRemoving(false);
      }
    }
    return (
      <s-link accessibilityLabel="Remove package protection" onClick={handleRemove}>
        Remove
      </s-link>
    );
  }

  if (!prices || !prices.compareAtPrice || !prices.price) return null;
  const compareAt = Number(prices.compareAtPrice.amount);
  // Only a real markdown: compare-at above the variant's own price.
  if (!(compareAt > Number(prices.price.amount))) return null;

  const msrp = shopify.i18n.formatCurrency(compareAt * line.quantity, {
    currency: prices.compareAtPrice.currencyCode,
  });

  return (
    <s-stack direction="inline" gap="small-400">
      <s-text color="subdued">MSRP:</s-text>
      <s-text type="redundant" color="subdued">
        {msrp}
      </s-text>
    </s-stack>
  );
}
