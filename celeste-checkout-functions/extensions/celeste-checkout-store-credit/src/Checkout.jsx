import '@shopify/ui-extensions/preact';
import {render} from 'preact';

/**
 * True Classic's store-credit callout. See shopify.extension.toml: the rate
 * here must match the Flow workflow that actually issues the credit.
 */

export default async () => {
  render(<StoreCredit />, document.body);
};

const CURRENCY = 'USD';

function sumAmounts(items, pick) {
  return (items || []).reduce((total, item) => {
    const amount = Number(pick(item));
    return Number.isFinite(amount) ? total + amount : total;
  }, 0);
}

function StoreCredit() {
  const settings = shopify.settings.value || {};
  const percent = Number(settings.credit_percent);
  if (!Number.isFinite(percent) || percent <= 0) return null;

  const currency = shopify.localization.currency.value;
  if (!currency || currency.isoCode !== CURRENCY) return null;

  // Same base the workflow pays on: the order subtotal after discounts
  // (line totals net of line discounts, minus order-level discounts).
  const subtotal =
    sumAmounts(shopify.lines.value, (line) => line.cost && line.cost.totalAmount && line.cost.totalAmount.amount) -
    sumAmounts(shopify.discountAllocations.value, (a) => a.discountedAmount && a.discountedAmount.amount);
  const credit = Math.floor(subtotal * percent) / 100;
  if (!(credit > 0)) return null;

  const amount = shopify.i18n.formatCurrency(credit, {currency: CURRENCY});

  return (
    <s-banner tone="success" collapsible heading={`Complete this purchase to earn up to ${amount} in store credit`}>
      <s-text>
        Store credit can be redeemed on future purchases. Actual store credit awarded may differ if other discounts are
        applied.
      </s-text>
    </s-banner>
  );
}
