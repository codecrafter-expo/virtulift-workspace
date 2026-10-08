// @ts-check

/**
 * Celeste payment customization
 * -----------------------------------------------------------------------------
 * Since 2026-10-06 the payment list follows True Classic's order (owner rule:
 * "if True Classic doesn't have it, don't do it"):
 *
 *   1. Credit card first. Everything else keeps Shopify's own order - the
 *      wallets already sit in the Express checkout row above, so the list
 *      below no longer promotes Shop Pay.
 *   2. Hides manual / cash-on-delivery style methods above a cart threshold,
 *      where non-payment rates are highest (invisible unless the shop ever
 *      enables such a method).
 *
 * This is presentation only - it cannot create or authorise a payment method,
 * only reorder and hide what the shop already offers.
 */

/**
 * @typedef {import("../generated/api").CartPaymentMethodsTransformRunInput} CartPaymentMethodsTransformRunInput
 * @typedef {import("../generated/api").CartPaymentMethodsTransformRunResult} CartPaymentMethodsTransformRunResult
 */

/** @type {CartPaymentMethodsTransformRunResult} */
const NO_CHANGES = { operations: [] };

const CREDIT_CARD = /credit\s*card/i;
const ANY_CARD = /\bcard\b/i;
const GIFT_CARD = /gift/i;

/**
 * Cash on delivery and manual/offline methods carry high non-payment rates.
 * Above this cart value they are hidden. Set to null to disable the rule.
 */
const HIDE_MANUAL_ABOVE = 100.0;
const MANUAL_METHODS = /cash on delivery|\bcod\b|bank deposit|money order|manual/i;

/**
 * @param {CartPaymentMethodsTransformRunInput} input
 * @returns {CartPaymentMethodsTransformRunResult}
 */
export function cartPaymentMethodsTransformRun(input) {
  const methods = input?.paymentMethods ?? [];
  if (methods.length <= 1) return NO_CHANGES;

  const cartTotal = Number(input?.cart?.cost?.totalAmount?.amount ?? 0);

  /** @type {Array<any>} */
  const operations = [];

  // ---- hide manual methods on higher-value carts --------------------------
  /** @type {Array<{id: string, name: string}>} */
  const visible = [];
  for (const method of methods) {
    const name = method?.name ?? "";
    const shouldHide =
      HIDE_MANUAL_ABOVE !== null &&
      MANUAL_METHODS.test(name) &&
      cartTotal > HIDE_MANUAL_ABOVE;

    if (shouldHide) {
      operations.push({ paymentMethodHide: { paymentMethodId: method.id } });
    } else {
      visible.push({ id: method.id, name });
    }
  }

  // ---- credit card first (True Classic's order) ---------------------------
  const card =
    visible.find((m) => CREDIT_CARD.test(m.name)) ??
    visible.find((m) => ANY_CARD.test(m.name) && !GIFT_CARD.test(m.name));
  if (card && visible[0]?.id !== card.id) {
    operations.push({ paymentMethodMove: { paymentMethodId: card.id, index: 0 } });
  }

  return operations.length > 0 ? { operations } : NO_CHANGES;
}
