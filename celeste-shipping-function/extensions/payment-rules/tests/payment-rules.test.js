import { describe, it, expect } from "vitest";
import {
  cartPaymentMethodsTransformRun,
  buildOperations,
} from "../src/cart_payment_methods_transform_run.js";

const METHODS = [
  { id: "gid://m/1", name: "Shop Pay" },
  { id: "gid://m/2", name: "Credit card" },
  { id: "gid://m/3", name: "Cash on Delivery (COD)" },
];

describe("payment rules", () => {
  it("is a no-op with the shipped default (empty) rules", () => {
    const result = cartPaymentMethodsTransformRun({
      paymentMethods: METHODS,
      cart: { cost: { totalAmount: { amount: "500.00" } } },
    });
    expect(result.operations).toEqual([]);
  });

  it("hides a method above an 'over' threshold", () => {
    const r = buildOperations(METHODS, 250, [{ match: "cash on delivery", over: 200 }], []);
    expect(r.operations).toEqual([
      { paymentMethodHide: { paymentMethodId: "gid://m/3" } },
    ]);
  });

  it("does not hide below the 'over' threshold", () => {
    const r = buildOperations(METHODS, 150, [{ match: "cash on delivery", over: 200 }], []);
    expect(r.operations).toEqual([]);
  });

  it("hides below an 'under' threshold", () => {
    const r = buildOperations(METHODS, 20, [{ match: "bank", under: 50 }], []);
    expect(r.operations).toEqual([]); // no bank method present
    const r2 = buildOperations(
      [...METHODS, { id: "gid://m/4", name: "Bank Transfer" }], 20,
      [{ match: "bank", under: 50 }], []
    );
    expect(r2.operations).toEqual([
      { paymentMethodHide: { paymentMethodId: "gid://m/4" } },
    ]);
  });

  it("renames a non-wallet method", () => {
    const r = buildOperations(METHODS, 100, [], [{ match: "credit card", name: "Card" }]);
    expect(r.operations).toEqual([
      { paymentMethodRename: { paymentMethodId: "gid://m/2", name: "Card" } },
    ]);
  });

  it("refuses to hide every method", () => {
    const r = buildOperations(METHODS, 999, [{ match: "" , over: 0 }], []);
    expect(r.operations).toEqual([]);
  });
});
