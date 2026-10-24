import { describe, it, expect } from 'vitest';
import { arrivalDate, datedRateTitle } from '../src/delivery-date.js';
import { cartDeliveryOptionsTransformRun } from '../src/cart_delivery_options_transform_run.js';

describe('Product-page delivery dates', () => {
  it('matches the requested October dates', () => {
    expect(arrivalDate('2026-10-24', 4)).toBe('Thu, October 29');
    expect(arrivalDate('2026-10-24', 2)).toBe('Tue, October 27');
  });
  it('advances after the cutoff and skips weekends', () => {
    expect(arrivalDate('2026-10-24', 4, true)).toBe('Fri, October 30');
    expect(arrivalDate('2026-10-23', 2)).toBe('Tue, October 27');
    expect(arrivalDate('2026-12-31', 2)).toBe('Mon, January 4');
  });
  it('does not rewrite unrelated shipping services or invent dates without a clock', () => {
    expect(datedRateTitle('Economy', 0, {date:'2026-10-24'})).toBeNull();
    expect(datedRateTitle('Standard (3-5 Business Days)', 0, null)).toBeNull();
  });
  it('preserves deduplication and free-first behavior', () => {
    const result = cartDeliveryOptionsTransformRun({shop:{localTime:{date:'2026-10-24',afterCutoff:false}},cart:{deliveryGroups:[{deliveryOptions:[
      {handle:'paid',title:'Standard (3-5 Business Days)',cost:{amount:'4.99'}},
      {handle:'free',title:'Standard (3-5 Business Days)',cost:{amount:'0'}},
      {handle:'express',title:'Expedited (2 Business Days)',cost:{amount:'9.99'}}
    ]}]}});
    expect(result.operations).toContainEqual({deliveryOptionRename:{deliveryOptionHandle:'free',title:'Free shipping — Arrives Thu, October 29'}});
    expect(result.operations).toContainEqual({deliveryOptionRename:{deliveryOptionHandle:'express',title:'Express shipping — Arrives Tue, October 27'}});
    expect(result.operations).toContainEqual({deliveryOptionHide:{deliveryOptionHandle:'paid'}});
    expect(result.operations).toContainEqual({deliveryOptionMove:{deliveryOptionHandle:'free',index:0}});
    expect(result.operations).toHaveLength(4);
  });
});
