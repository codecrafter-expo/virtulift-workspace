// @ts-check
import { datedRateTitle } from './delivery-date.js';

/**
 * Celeste delivery customization
 * -----------------------------------------------------------------------------
 * Since 2026-10-06 the shipping rates themselves carry the True Classic names
 * (Settings > Shipping and delivery):
 *
 *   Standard (3-5 Business Days)      $4.99, or FREE at $75+
 *   Expedited (2 Business Days)       $25.00
 *   Priority (1 Business Day)         $35.00
 *
 * From 2026-10-24 the three exact domestic names above receive rolling arrival
 * labels using the V3 product page's 4/2/1 business-day timing and 14:00 cutoff.
 * The clock comes from Shopify's store timezone. Other rates are not renamed.
 * Activation requires disabling Shopify's separate automated date display;
 * otherwise Shopify can show a second, conflicting prediction below the title.
 * The function also tidies the list:
 *
 *   1. Hides exact duplicate titles, keeping the cheaper one - two identical
 *      names at different prices reads as a bug and stalls the decision.
 *   2. Floats free options to the top of their group.
 *
 * COMPLIANCE NOTE: Shopify prohibits reordering that defaults a customer to a
 * pricier option. This only ever promotes ZERO-cost options, so the cheapest
 * option remains first. Do not extend the move logic to paid rates.
 */

/**
 * @typedef {import("../generated/api").CartDeliveryOptionsTransformRunInput} CartDeliveryOptionsTransformRunInput
 * @typedef {import("../generated/api").CartDeliveryOptionsTransformRunResult} CartDeliveryOptionsTransformRunResult
 */

/** @type {CartDeliveryOptionsTransformRunResult} */
const NO_CHANGES = { operations: [] };

/**
 * @param {CartDeliveryOptionsTransformRunInput} input
 * @returns {CartDeliveryOptionsTransformRunResult}
 */
export function cartDeliveryOptionsTransformRun(input) {
  const groups = input?.cart?.deliveryGroups ?? [];
  if (groups.length === 0) return NO_CHANGES;

  /** @type {Array<any>} */
  const operations = [];

  for (const group of groups) {
    const options = group?.deliveryOptions ?? [];
    if (options.length === 0) continue;

    // ---- 1. one option per title, keeping the cheapest -------------------
    /** @type {Map<string, {handle: string, title: string, amount: number}>} */
    const cheapestByTitle = new Map();
    for (const option of options) {
      const title = option?.title ?? "";
      const amount = Number(option?.cost?.amount ?? 0);
      const existing = cheapestByTitle.get(title);
      if (!existing || amount < existing.amount) {
        cheapestByTitle.set(title, { handle: option.handle, title, amount });
      }
    }
    const survivors = new Set([...cheapestByTitle.values()].map((o) => o.handle));
    // Only these exact domestic rate names use the product-page delivery rule.
    // Other services retain their original names and delivery terms.
    for (const option of cheapestByTitle.values()) {
      const title = datedRateTitle(option.title, option.amount, input?.shop?.localTime);
      if (title) operations.push({ deliveryOptionRename: {
        deliveryOptionHandle: option.handle, title,
      } });
    }
    for (const option of options) {
      if (!survivors.has(option.handle)) {
        operations.push({
          deliveryOptionHide: { deliveryOptionHandle: option.handle },
        });
      }
    }

    // ---- 2. free shipping first (never paid - see compliance note) -------
    [...cheapestByTitle.values()]
      .filter((o) => o.amount === 0)
      .sort((a, b) => a.title.localeCompare(b.title))
      .forEach((option, index) => {
        operations.push({
          deliveryOptionMove: {
            deliveryOptionHandle: option.handle,
            index,
          },
        });
      });
  }

  return operations.length > 0 ? { operations } : NO_CHANGES;
}
