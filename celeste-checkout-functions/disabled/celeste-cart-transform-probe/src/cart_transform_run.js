// @ts-check

/**
 * Celeste cart transform PROBE
 * -----------------------------------------------------------------------------
 * WHY THIS EXISTS
 *
 * The V10 bundle PDP puts one cart line per pair into the order. AutoDS maps one
 * variant to one supplier item, so it buys singles and can never buy a pack.
 *
 * A Cart Transform `linesMerge` can turn the two Carbon lines into a single
 * 2-pack line, so the order itself holds the right thing and nothing ever has to
 * be edited afterwards. Whether that actually helps rests on ONE unknown that no
 * documentation answers:
 *
 *   After a merge, does AutoDS read the merged PARENT line, or the original
 *   COMPONENT lines underneath it?
 *
 *     parent     -> it buys the 2-pack. The design works.
 *     components -> it buys two singles and the merge achieves nothing.
 *
 * This function exists only to answer that. It is not the real implementation,
 * and it is deliberately incapable of becoming one.
 *
 * WHY IT IS SAFE TO SHIP
 *
 *   1. It no-ops unless the CART carries `_clx_ct_probe=1`. Only the QA script
 *      sets that, through /cart/update.js. A real shopper's cart never has it,
 *      so this cannot merge anything a customer bought - including a shopper who
 *      genuinely buys two Carbon 3XL.
 *   2. It sets NO price override, so the merged line keeps the combined price of
 *      its components. The probe cannot move an order total, create a balance,
 *      or trigger a refund.
 *   3. It only touches lines carrying `_clx_v10_bundle`, so a Carbon legging
 *      added outside the bundle flow is left alone.
 *
 * DELETE THIS once the question is answered. It is a probe, not a feature.
 */

/** The one case this probe handles: Carbon / 7/8 Length / 3XL, bought twice. */
const COMPONENT_VARIANT = "gid://shopify/ProductVariant/45292180865075";

/** CLX-V10-P2-TWO7-2XL - the Leafigure 2x Carbon pack, XX-Large. */
const PARENT_VARIANT = "gid://shopify/ProductVariant/45395150471219";

const NO_CHANGES = { operations: [] };

/**
 * @param {{cart?: {probe?: {value?: string}, lines?: Array<any>}}} input
 */
export function cartTransformRun(input) {
  const cart = input && input.cart;
  if (!cart || !Array.isArray(cart.lines)) return NO_CHANGES;

  // Safety gate. Without this attribute the function does nothing at all.
  const probe = cart.probe && cart.probe.value;
  if (probe !== "1") return NO_CHANGES;

  const targets = cart.lines.filter((line) => {
    if (!line || !line.v10Bundle || !line.v10Bundle.value) return false;
    const m = line.merchandise;
    return !!m && m.__typename === "ProductVariant" && m.id === COMPONENT_VARIANT;
  });

  // A merge needs at least two lines. One Carbon pair is a single, not a pack.
  const units = targets.reduce((n, l) => n + (l.quantity || 0), 0);
  if (targets.length < 2 || units < 2) return NO_CHANGES;

  return {
    operations: [
      {
        linesMerge: {
          cartLines: targets.map((l) => ({ cartLineId: l.id, quantity: l.quantity })),
          parentVariantId: PARENT_VARIANT,
          title: "UltraSculpt Leggings - 2 Pair",
        },
      },
    ],
  };
}

export default cartTransformRun;
