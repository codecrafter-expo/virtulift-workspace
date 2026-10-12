"""Offer accounting and worst-combination checks; test fees are synthetic."""
import itertools
import unittest

from bundle_margin import PRICES, calculate_bundle


class OfferTests(unittest.TestCase):
    def test_b2g1_pays_two_highest_but_costs_all_three(self):
        result = calculate_bundle((3, 0, 2), (70, 60, 50, 30, 20), (8, 9, 7, 6, 5), 2)
        self.assertEqual(result["revenue"], 120)
        self.assertEqual(result["cogs"], 21)

    def test_b2g1_unrestricted_worst(self):
        results = [calculate_bundle(c, PRICES["b2g1"]["unrestricted"], (10,) * 5, 2)
                   for c in itertools.combinations_with_replacement(range(5), 3)]
        self.assertEqual(len(results), 35)
        worst = min(results, key=lambda x: x["margin_before_payment_pct"])
        self.assertEqual(worst["items"], ["top"] * 3)
        self.assertEqual(worst["revenue"], 119.9)
        self.assertEqual(worst["max_total_payment_fee_for_65pct"], 5.97)

    def test_delivery_and_synthetic_payment_are_counted_once(self):
        result = calculate_bundle((4,) * 3, (60,) * 5, (10,) * 5, 2,
                                  extra_cost=4, payment_pct=2, fixed_fee=.4)
        self.assertEqual(result["payment_fee"], 2.8)
        self.assertAlmostEqual(result["margin_after_payment_pct"], 64.3333)

    def test_b3g2_original_result_preserved(self):
        result = calculate_bundle((4,) * 5, PRICES["b3g2"]["unrestricted"], (10,) * 5, 3)
        self.assertEqual(result["revenue"], 209.85)
        self.assertEqual(result["cogs"], 50)
        self.assertEqual(result["max_total_payment_fee_for_65pct"], 12.955)


if __name__ == "__main__":
    unittest.main()
