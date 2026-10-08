// @ts-check
/**
 * Celeste checkout validation
 * -----------------------------------------------------------------------------
 * Blocks checkout on conditions that otherwise turn into a failed delivery, a
 * support ticket, or a chargeback. Each rule returns a message the shopper can
 * actually act on - a validation error with no remedy just kills the order.
 *
 * Rules:
 *   1. PO box / APO / FPO addresses - the carriers on the Domestic profile
 *      cannot deliver to them, so the order would fail after payment.
 *   2. Unserviceable regions - US territories not covered by the current
 *      delivery profile.
 *   3. Implausible line quantities - OFF by default (see BLOCK_LARGE_ORDERS).
 *      The merchant is fine with bulk buyers/resellers reordering stock, so
 *      this store does not treat a large quantity as suspicious on its own.
 *      Card-testing fraud shows up as a pattern across MANY DIFFERENT orders,
 *      not as one big line item - a stolen card is tested with small charges,
 *      not by buying 500 leggings. Chargeback protection lives with your
 *      payment provider/Shopify Protect, not with a quantity cap.
 *
 * Every rule is deliberately conservative. A false block costs a real sale,
 * which is worse than the problem it prevents.
 */

/**
 * @typedef {import("../generated/api").RunInput} RunInput
 * @typedef {import("../generated/api").FunctionRunResult} FunctionRunResult
 */

const NO_ERRORS = /** @type {FunctionRunResult} */ ({ errors: [] });

/** Matches "PO Box 12", "P.O.B. 4", "Post Office Box 9" but not "Post Road". */
const PO_BOX = /\b(p\.?\s*o\.?\s*box|post\s+office\s+box|p\.?\s*o\.?\s*b\b)/i;
const MILITARY = /\b(apo|fpo|dpo)\b/i;

/** Province codes the current Domestic delivery profile does not cover. */
const UNSERVICEABLE_US = new Set(["AA", "AE", "AP"]);

/**
 * Set true to re-enable the quantity cap below. OFF by default per the
 * merchant's call: resellers/bulk buyers reordering stock are welcome here.
 */
const BLOCK_LARGE_ORDERS = false;

/** Above this on a single line, treat as abuse rather than demand (only checked if BLOCK_LARGE_ORDERS is true). */
const MAX_LINE_QUANTITY = 25;

/**
 * @param {RunInput} input
 * @returns {FunctionRunResult}
 */
export function run(input) {
  /** @type {Array<{localizedMessage: string, target: string}>} */
  const errors = [];

  // ---- 1 + 2. address rules ----------------------------------------------
  const groups = input?.cart?.deliveryGroups ?? [];

  for (const group of groups) {
    const address = group?.deliveryAddress;
    if (!address) continue;

    const line1 = address.address1 ?? "";
    const line2 = address.address2 ?? "";
    const combined = `${line1} ${line2}`;

    if (PO_BOX.test(combined)) {
      errors.push({
        localizedMessage:
          "We cannot deliver to a PO box. Please enter a street address so your order can be handed to a carrier.",
        target: "$.cart.deliveryGroups[0].deliveryAddress.address1",
      });
    } else if (MILITARY.test(combined) || MILITARY.test(address.city ?? "")) {
      errors.push({
        localizedMessage:
          "We are not able to ship to APO, FPO or DPO addresses yet. Please use a residential or business address.",
        target: "$.cart.deliveryGroups[0].deliveryAddress.address1",
      });
    }

    const province = address.provinceCode ?? "";
    if ((address.countryCode ?? "") === "US" && UNSERVICEABLE_US.has(province)) {
      errors.push({
        localizedMessage:
          "We do not currently ship to this region. Contact us and we will let you know when we do.",
        target: "$.cart.deliveryGroups[0].deliveryAddress.provinceCode",
      });
    }
  }

  // ---- 3. quantity sanity (disabled) --------------------------------------
  const lines = BLOCK_LARGE_ORDERS ? (input?.cart?.lines ?? []) : [];

  lines.forEach((line, index) => {
    const quantity = Number(line?.quantity ?? 0);
    if (quantity <= MAX_LINE_QUANTITY) return;

    const merchandise = /** @type {any} */ (line?.merchandise);
    const name = merchandise?.product?.title ?? "this item";

    errors.push({
      localizedMessage:
        `You can order up to ${MAX_LINE_QUANTITY} of ${name} in one go. ` +
        "For a larger order, get in touch and we will arrange it for you.",
      target: `$.cart.lines[${index}].quantity`,
    });
  });

  return errors.length > 0 ? { errors } : NO_ERRORS;
}
