// @ts-check

/**
 * Celeste L'Amour - payment method rules at checkout.
 *
 * WHAT THIS CAN AND CANNOT DO
 * Your store's wallets are Shop Pay, Apple Pay and Google Pay. Per the Payment
 * Customization API reference, wallets CANNOT be reordered ("You can remove wallets
 * from the Express or payment method section of checkout, but you can't reorder
 * them") and CANNOT be renamed ("You can't rename payment methods that have logos
 * as a name, such as Shop Pay, Apple Pay and Google Pay"). Hiding is the only
 * operation that lands on a wallet.
 *
 * Non-wallet methods - credit card, and manual methods such as COD or bank transfer -
 * support hide, rename and move.
 *
 * NOTE ON PLACEMENTS: on a non-Plus plan, PaymentMethodHideOperation ignores the
 * `placements` field and hides the method from checkout entirely. The store is
 * currently on a Plus Trial, so this behaviour may change when the trial ends.
 *
 * @typedef {import("../generated/api").CartPaymentMethodsTransformRunInput} CartPaymentMethodsTransformRunInput
 * @typedef {import("../generated/api").CartPaymentMethodsTransformRunResult} CartPaymentMethodsTransformRunResult
 */

/** @type {CartPaymentMethodsTransformRunResult} */
const NO_CHANGES = { operations: [] };

/**
 * HIDE RULES - empty by default, so this function is a no-op until you add one.
 *
 * `match`  lowercase substring matched against the payment method name
 * `over`   hide when cart total is >= this amount (optional)
 * `under`  hide when cart total is <  this amount (optional)
 *
 * Example - hide Cash on Delivery on orders of $200 or more:
 *   { match: "cash on delivery", over: 200 }
 *
 * Example - hide a slow bank transfer on small orders:
 *   { match: "bank", under: 50 }
 *
 * @type {{match: string, over?: number, under?: number}[]}
 */
const HIDE_RULES = [];

/**
 * RENAME RULES - non-wallet methods only. Renaming a wallet is silently ignored
 * by the platform, so don't bother adding Shop Pay / Apple Pay / Google Pay here.
 * @type {{match: string, name: string}[]}
 */
const RENAME_RULES = [];

/** @param {string | null | undefined} name */
function lower(name) {
  return (name ?? "").toLowerCase();
}

/**
 * @param {{match: string, over?: number, under?: number}} rule
 * @param {number} total
 */
function thresholdMet(rule, total) {
  if (rule.over !== undefined && total < rule.over) return false;
  if (rule.under !== undefined && total >= rule.under) return false;
  return true;
}

/**
 * @param {CartPaymentMethodsTransformRunInput} input
 * @returns {CartPaymentMethodsTransformRunResult}
 */
export function cartPaymentMethodsTransformRun(input) {
  return buildOperations(
    input?.paymentMethods ?? [],
    Number(input?.cart?.cost?.totalAmount?.amount ?? 0),
    HIDE_RULES,
    RENAME_RULES
  );
}

/**
 * Pure rule engine, exported so the rules can be exercised in tests without
 * mutating the module-level constants.
 */
export function buildOperations(methods, total, hideRules, renameRules) {
  if (methods.length === 0) return NO_CHANGES;

  const operations = [];
  const hidden = new Set();

  for (const method of methods) {
    if (!method?.id) continue;
    const name = lower(method.name);

    const hideRule = hideRules.find(
      (rule) => name.includes(rule.match) && thresholdMet(rule, total)
    );
    if (hideRule) {
      hidden.add(method.id);
      operations.push({ paymentMethodHide: { paymentMethodId: method.id } });
      continue;
    }

    const renameRule = renameRules.find((rule) => name.includes(rule.match));
    if (renameRule && renameRule.name !== method.name) {
      operations.push({
        paymentMethodRename: { paymentMethodId: method.id, name: renameRule.name },
      });
    }
  }

  // Never hide every payment method - that leaves the buyer unable to pay.
  if (hidden.size >= methods.length) return NO_CHANGES;

  return operations.length ? { operations } : NO_CHANGES;
}
