import '@shopify/ui-extensions/preact';
import {render} from 'preact';

/**
 * One-line reassurance strip under the checkout header (see
 * shopify.extension.toml for the rule that every point must be true for
 * every cart).
 */

export default async () => {
  render(<ReassuranceBar />, document.body);
};

// Defaults are deliberately conservative: both are true for every order.
// The free tier exists only in the US shipping zone (UK and International
// pay for shipping), so the point says "US". It must match the $75 rate in
// Settings > Shipping and delivery and FREE_SHIPPING_THRESHOLD in
// celeste-checkout-banner. Kept short so two points fit on one line at
// 375px; longer custom points wrap rather than overflow.
const DEFAULT_POINTS = ['Free US shipping $75+', 'Secure checkout'];

function ReassuranceBar() {
  const settings = shopify.settings.value || {};
  const configured = [settings.usp_1, settings.usp_2, settings.usp_3]
    .map((value) => String(value || '').trim())
    .filter(Boolean);
  const points = configured.length ? configured : DEFAULT_POINTS;

  // Icons use tone="auto" so they inherit the header's text colour: white on
  // the green header scheme (Gruns treatment), dark if the header goes back to
  // white. tone="success" would be brand green - invisible on a green header.
  return (
    <s-stack
      direction="inline"
      gap="base"
      justifyContent="center"
      alignItems="center"
      paddingBlock="small-200"
    >
      {points.map((point, index) => (
        <s-stack key={`usp-${index}`} direction="inline" gap="small-400" alignItems="center">
          <s-icon type="check" tone="auto" size="small" />
          <s-text type="strong">{point}</s-text>
        </s-stack>
      ))}
    </s-stack>
  );
}
