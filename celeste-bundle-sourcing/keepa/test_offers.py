"""Offer margin and pack-parsing tests. The pack count drives per-unit price,
so a parsing error here silently accepts an unprofitable listing."""
import unittest

from offers import (CORE_SIZES, OFFERS, binding_budget, margin, max_unit_cost,
                    normalise_sizes, offer_budgets, pack_count,
                    pack_count_from_title, size_coverage, unit_price)


class OfferShapeTests(unittest.TestCase):
    def test_published_offer_prices(self):
        self.assertEqual(OFFERS["b2g1"], (99.90, 3))
        self.assertEqual(OFFERS["b3g2"], (149.85, 5))


class BudgetTests(unittest.TestCase):
    def test_85pct_budgets_match_hand_arithmetic(self):
        budgets = offer_budgets(0.85)
        # 99.90 * 0.15 / 3 and 149.85 * 0.15 / 5
        self.assertAlmostEqual(budgets["b2g1"], 4.995, places=3)
        self.assertAlmostEqual(budgets["b3g2"], 4.4955, places=4)

    def test_b3g2_is_always_the_binding_constraint(self):
        offer, ceiling = binding_budget(0.85)
        self.assertEqual(offer, "b3g2")
        self.assertAlmostEqual(ceiling, 4.4955, places=4)

    def test_fees_tighten_the_budget_materially(self):
        with_fees = offer_budgets(0.85, with_fees=True)
        self.assertLess(with_fees["b2g1"], 4.995)
        # (99.90*(1-.85-.029) - 0.30) / 3 = (12.0879 - 0.30) / 3 = 3.9293
        self.assertAlmostEqual(with_fees["b2g1"], 3.9293, places=4)

    def test_returns_reserve_tightens_further(self):
        base = offer_budgets(0.85)["b3g2"]
        with_returns = offer_budgets(0.85, returns_pct=0.05)["b3g2"]
        self.assertLess(with_returns, base)

    def test_margin_and_budget_are_inverses(self):
        revenue, units = OFFERS["b3g2"]
        ceiling = max_unit_cost(revenue, units, 0.85)
        self.assertAlmostEqual(margin(revenue, units, ceiling), 0.85, places=9)

    def test_realistic_cost_misses_the_target_badly(self):
        revenue, units = OFFERS["b3g2"]
        # The current Alibaba landed cost, for scale.
        self.assertLess(margin(revenue, units, 14.02), 0.55)

    def test_rejects_nonsense_inputs(self):
        with self.assertRaises(ValueError):
            max_unit_cost(99.90, 0, 0.85)
        with self.assertRaises(ValueError):
            margin(0, 3, 5.0)


class PackParsingTests(unittest.TestCase):
    def test_common_title_forms(self):
        cases = {
            "CAMPSNAIL 4 Pack Leggings for Women": 4,
            "Leggings for Women Pack of 3 High Waisted": 3,
            "Womens 5-Pack Yoga Pants": 5,
            "Buttery Soft Leggings 2 Pairs Black": 2,
            "Set of 6 Workout Leggings": 6,
            "Leggings 3 PCS Tummy Control": 3,
        }
        for title, expected in cases.items():
            self.assertEqual(pack_count_from_title(title), expected, title)

    def test_single_listing_has_no_pack_claim(self):
        self.assertIsNone(pack_count_from_title(
            "Walifrey Leggings with Pockets for Women, High Waisted"))

    def test_implausible_counts_ignored(self):
        self.assertIsNone(pack_count_from_title("Leggings 50 Pack Wholesale"))
        self.assertIsNone(pack_count_from_title(""))
        self.assertIsNone(pack_count_from_title(None))

    def test_largest_credible_signal_wins(self):
        # Amazon under-reports pack size far more often than it over-reports,
        # and under-reporting wrongly rejects a viable pack.
        product = {"title": "3 Pack Leggings", "numberOfItems": 1,
                   "packageQuantity": 1}
        self.assertEqual(pack_count(product), 3)

    def test_field_used_when_title_is_silent(self):
        product = {"title": "Leggings for Women", "numberOfItems": 4}
        self.assertEqual(pack_count(product), 4)

    def test_defaults_to_one(self):
        self.assertEqual(pack_count({"title": "Leggings"}), 1)
        self.assertEqual(pack_count({}), 1)

    def test_absurd_field_values_rejected(self):
        self.assertEqual(pack_count({"title": "Leggings",
                                     "numberOfItems": 500}), 1)


class UnitPriceTests(unittest.TestCase):
    def test_pack_divides_the_price(self):
        self.assertEqual(unit_price(19.99, 4), 4.9975)

    def test_a_four_pack_at_1999_clears_the_b3g2_ceiling(self):
        _, ceiling = binding_budget(0.85)
        self.assertLess(unit_price(17.98, 4), ceiling)

    def test_single_is_its_own_unit_price(self):
        self.assertEqual(unit_price(7.99, 1), 7.99)
        self.assertEqual(unit_price(7.99, None), 7.99)

    def test_missing_price_stays_missing(self):
        self.assertIsNone(unit_price(None, 3))


class SizeTests(unittest.TestCase):
    def test_plain_labels(self):
        self.assertEqual(normalise_sizes("Small"), {"S"})
        self.assertEqual(normalise_sizes("X-Large"), {"XL"})
        self.assertEqual(normalise_sizes("xs"), {"XS"})

    def test_grouped_label_covers_both_sizes(self):
        self.assertEqual(normalise_sizes("Small-Medium"), {"S", "M"})
        self.assertEqual(normalise_sizes("L/XL"), {"L", "XL"})

    def test_grouped_label_keeps_the_x_in_x_large(self):
        # Real FULLSOFT and BLUEENJOY labels. Splitting on hyphens yields
        # LARGE / X / LARGE and loses the XL entirely.
        self.assertEqual(normalise_sizes("Large-X-Large"), {"L", "XL"})
        self.assertEqual(normalise_sizes("Small-Medium"), {"S", "M"})

    def test_plus_sizes_are_out_of_scope(self):
        self.assertEqual(normalise_sizes("3X"), set())
        self.assertEqual(normalise_sizes("XXL"), set())
        self.assertEqual(normalise_sizes("1X"), set())
        self.assertEqual(normalise_sizes("4X-Large"), set())

    def test_plus_label_does_not_leak_an_xl(self):
        # "XX-Large" contains the substring "X-Large"; it must not count as XL.
        self.assertEqual(normalise_sizes("XX-Large"), set())
        self.assertEqual(normalise_sizes("XX-Large-3X-Large"), set())

    def test_unparseable_is_empty_not_an_error(self):
        self.assertEqual(normalise_sizes("One Size"), set())
        self.assertEqual(normalise_sizes(None), set())

    def test_full_coverage_detection(self):
        covered, full = size_coverage(set(CORE_SIZES))
        self.assertTrue(full)
        self.assertEqual(len(covered), 5)
        _, partial = size_coverage({"S", "M", "L"})
        self.assertFalse(partial)

    def test_grouped_labels_can_complete_the_ladder(self):
        sizes = set()
        for label in ("XS", "Small-Medium", "L/XL"):
            sizes |= normalise_sizes(label)
        self.assertTrue(size_coverage(sizes)[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
