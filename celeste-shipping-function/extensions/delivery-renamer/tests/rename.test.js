import { describe, it, expect } from "vitest";
import { cartDeliveryOptionsTransformRun } from "../src/cart_delivery_options_transform_run.js";

const group = (options) => ({ cart: { deliveryGroups: [{ deliveryOptions: options }] } });

// Real titles, verified via draftOrderCalculate to a GB address.
const INTL = [
  { handle: "h1", title: "First Class Package International" },
  { handle: "h2", title: "DHL Express Worldwide" },
  { handle: "h3", title: "Priority Mail International" },
  { handle: "h4", title: "Priority Mail Express International" },
];

describe("delivery options", () => {
  it("hides both Priority Mail options, keeps the two affordable ones", () => {
    const r = cartDeliveryOptionsTransformRun(group(INTL));
    expect(r.operations).toEqual([
      { deliveryOptionHide: { deliveryOptionHandle: "h3" } },
      { deliveryOptionHide: { deliveryOptionHandle: "h4" } },
    ]);
  });

  it("leaves domestic options untouched", () => {
    const r = cartDeliveryOptionsTransformRun(
      group([
        { handle: "d1", title: "Economy" },
        { handle: "d2", title: "Standard" },
        { handle: "d3", title: "Express" },
      ])
    );
    expect(r.operations).toEqual([]);
  });

  it("refuses to hide when every option would be hidden", () => {
    const r = cartDeliveryOptionsTransformRun(
      group([
        { handle: "h3", title: "Priority Mail International" },
        { handle: "h4", title: "Priority Mail Express International" },
      ])
    );
    expect(r.operations).toEqual([]);
  });

  it("no longer renames anything", () => {
    const r = cartDeliveryOptionsTransformRun(group([{ handle: "h2", title: "DHL Express Worldwide" }]));
    expect(r.operations).toEqual([]);
  });
});
