import '@shopify/ui-extensions/preact';
import {render} from 'preact';

/**
 * Free-shipping progress banner.
 *
 * Mirrors the "Complimentary Standard Shipping" rate on the US zone
 * (Settings > Shipping and delivery, order total >= $75). Three rules keep the
 * banner from promising a rate that checkout then does not offer:
 *   1. Shopify tests the rate condition against the order total AFTER
 *      discounts, so order-level codes (WELCOME15, the 15% email codes) are
 *      subtracted here as well. Line totals are already net of line-level
 *      discounts.
 *   2. The free tier exists only in the US zone (UK and International have
 *      none), so the banner renders only while the country is US or not yet
 *      entered.
 *   3. The threshold is a USD amount; any other currency renders nothing.
 * If the $75 rate changes, update FREE_SHIPPING_THRESHOLD here and the
 * reassurance-bar point in celeste-checkout-usp.
 */
const FREE_SHIPPING_THRESHOLD = 75;
const CURRENCY = 'USD';
const COUNTRY = 'US';

export default async () => {
  render(<Extension />, document.body);
};

function sumAmounts(items, pick) {
  return (items || []).reduce((total, item) => {
    const amount = Number(pick(item));
    return Number.isFinite(amount) ? total + amount : total;
  }, 0);
}

function Extension() {
  // Signal reads: the banner re-renders when lines, discounts, currency or
  // the shipping country change.
  const currency = shopify.localization.currency.value;
  const country = shopify.localization.country.value;
  if (!currency || currency.isoCode !== CURRENCY) return null;
  if (country && country.isoCode !== COUNTRY) return null;

  const lineTotal = sumAmounts(
    shopify.lines.value,
    (line) => line.cost && line.cost.totalAmount && line.cost.totalAmount.amount,
  );
  const orderDiscounts = sumAmounts(
    shopify.discountAllocations.value,
    (allocation) => allocation.discountedAmount && allocation.discountedAmount.amount,
  );
  const total = lineTotal - orderDiscounts;
  // Rounded to cents so float noise never renders "$0.00 away".
  const away = Math.round((FREE_SHIPPING_THRESHOLD - total) * 100) / 100;

  if (away <= 0) {
    return (
      <s-banner tone="success" heading="You've unlocked free shipping">
        <s-text>Your order qualifies for free US standard shipping.</s-text>
      </s-banner>
    );
  }

  const money = (value, digits) =>
    shopify.i18n.formatCurrency(value, {
      currency: CURRENCY,
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
    });

  return (
    <s-banner tone="info" heading={`You're ${money(away, 2)} away from free shipping`}>
      <s-stack gap="small-200">
        <s-progress
          value={Math.max(0, total)}
          max={FREE_SHIPPING_THRESHOLD}
          accessibilityLabel={`${money(Math.max(0, total), 2)} of ${money(FREE_SHIPPING_THRESHOLD, 0)} toward free shipping`}
        />
        <s-text>
          {`Free US standard shipping applies to orders of ${money(FREE_SHIPPING_THRESHOLD, 0)}+ after discounts.`}
        </s-text>
      </s-stack>
    </s-banner>
  );
}
