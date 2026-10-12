"""Durability scoring tests; all histories are synthetic, no Keepa key needed.

The anchor case is the B3 sports bra from RESEARCH.md: $3.99 in XS versus $18.90
in M. The scorer must call the first a clearance spike, not a sourcing cost.
"""
import unittest

from durability import (MINUTES_PER_DAY, classify, current_value, decode_price,
                        datetime_to_keepa_minutes, discount_vs_average,
                        keepa_minutes_to_datetime, parse_pair_history, rank_rows,
                        score_asin, time_weighted_average)

NOW = 8_000_000  # arbitrary Keepa minute used as "now" in these tests


def history(*pairs):
    """(days_ago, dollars_or_None) -> flat Keepa pair array in cents."""
    flat = []
    for days_ago, dollars in sorted(pairs, key=lambda p: -p[0]):
        flat.append(NOW - int(days_ago * MINUTES_PER_DAY))
        flat.append(-1 if dollars is None else int(round(dollars * 100)))
    return flat


class TimeConversionTests(unittest.TestCase):
    def test_keepa_epoch_is_2011_01_01(self):
        self.assertEqual(keepa_minutes_to_datetime(0).isoformat(),
                         "2011-01-01T00:00:00+00:00")

    def test_round_trip(self):
        moment = keepa_minutes_to_datetime(7_123_456)
        self.assertEqual(datetime_to_keepa_minutes(moment), 7_123_456)

    def test_minus_one_is_not_a_price(self):
        self.assertIsNone(decode_price(-1))
        self.assertIsNone(decode_price(None))
        self.assertEqual(decode_price(799), 7.99)


class HistoryParsingTests(unittest.TestCase):
    def test_pairs_split(self):
        self.assertEqual(parse_pair_history([10, 799, 20, 899]),
                         [(10, 799), (20, 899)])

    def test_null_history_is_empty(self):
        self.assertEqual(parse_pair_history(None), [])
        self.assertEqual(parse_pair_history([]), [])

    def test_odd_trailing_value_ignored(self):
        self.assertEqual(parse_pair_history([10, 799, 20]), [(10, 799)])

    def test_current_value_skips_unavailable(self):
        self.assertIsNone(current_value(parse_pair_history(history((1, None)))))


class TimeWeightedAverageTests(unittest.TestCase):
    def test_weights_by_duration_not_by_point_count(self):
        # $20 held 89 days, $2 held the final day. A naive mean of the two points
        # would say $11; the time-weighted answer must stay near $20.
        points = parse_pair_history(history((90, 20.00), (1, 2.00)))
        average, in_stock = time_weighted_average(
            points, NOW - 90 * MINUTES_PER_DAY, NOW)
        self.assertAlmostEqual(average / 100.0, 19.80, places=2)
        self.assertAlmostEqual(in_stock, 1.0, places=6)

    def test_out_of_stock_excluded_from_average_and_coverage(self):
        # $10 for 60 days, then unavailable for 30.
        points = parse_pair_history(history((90, 10.00), (30, None)))
        average, in_stock = time_weighted_average(
            points, NOW - 90 * MINUTES_PER_DAY, NOW)
        self.assertAlmostEqual(average / 100.0, 10.00, places=2)
        self.assertAlmostEqual(in_stock, 2 / 3, places=4)

    def test_points_before_window_still_cover_it(self):
        # A price set a year ago and never changed must still be the average.
        points = parse_pair_history(history((365, 8.50)))
        average, in_stock = time_weighted_average(
            points, NOW - 90 * MINUTES_PER_DAY, NOW)
        self.assertAlmostEqual(average / 100.0, 8.50, places=2)
        self.assertAlmostEqual(in_stock, 1.0, places=6)

    def test_empty_history_has_no_average(self):
        self.assertEqual(time_weighted_average([], NOW - 100, NOW), (None, 0.0))

    def test_invalid_window_rejected(self):
        with self.assertRaises(ValueError):
            time_weighted_average([(1, 2)], NOW, NOW)


class ClassifyTests(unittest.TestCase):
    def test_durable_cheap_price(self):
        self.assertEqual(classify(7.99, 8.10, 2.0), "DURABLE")

    def test_clearance_spike_is_the_b3_bra_case(self):
        # $3.99 today, $18.90 on average: cheap now, unsourceable normally.
        self.assertEqual(classify(3.99, 18.90, 5.0), "CLEARANCE_SPIKE")

    def test_genuinely_expensive_is_over_cap_not_a_spike(self):
        self.assertEqual(classify(18.90, 18.90, 5.0), "OVER_CAP")

    def test_priced_up_keeps_a_durable_average(self):
        self.assertEqual(classify(13.50, 9.00, 5.0), "PRICED_UP")

    def test_marginal_sits_between_target_and_cap(self):
        self.assertEqual(classify(11.00, 11.00, 5.0), "MARGINAL")

    def test_stock_is_checked_before_price(self):
        # A $5 average we can rarely buy is not a $5 sourcing cost.
        self.assertEqual(classify(5.00, 5.00, 45.0), "UNSTABLE_STOCK")

    def test_unknown_when_history_is_missing(self):
        self.assertEqual(classify(None, None, None), "UNKNOWN")
        self.assertEqual(classify(7.99, None, 1.0), "UNKNOWN")

    def test_cap_boundary_is_inclusive(self):
        self.assertEqual(classify(12.00, 12.00, 0.0), "MARGINAL")
        self.assertEqual(classify(12.01, 12.01, 0.0), "OVER_CAP")

    def test_target_boundary_is_inclusive(self):
        self.assertEqual(classify(10.00, 10.00, 0.0), "DURABLE")


class DiscountTests(unittest.TestCase):
    def test_discount_percentage(self):
        self.assertEqual(discount_vs_average(3.99, 18.90), 78.89)

    def test_no_discount_without_an_average(self):
        self.assertIsNone(discount_vs_average(3.99, None))
        self.assertIsNone(discount_vs_average(3.99, 0))


class ScoreAsinTests(unittest.TestCase):
    def test_scores_a_clearance_spike_end_to_end(self):
        points = parse_pair_history(history((90, 18.90), (2, 3.99)))
        row = score_asin("B0F79VMRCJ", points, now_minutes=NOW, size="XS")
        self.assertEqual(row["verdict"], "CLEARANCE_SPIKE")
        self.assertEqual(row["current_usd"], 3.99)
        self.assertGreater(row["avg90_usd"], 18.0)
        self.assertEqual(row["size"], "XS")

    def test_scores_a_durable_listing_end_to_end(self):
        points = parse_pair_history(history((120, 7.99)))
        row = score_asin("B0CBS1RSBD", points, now_minutes=NOW)
        self.assertEqual(row["verdict"], "DURABLE")
        self.assertEqual(row["avg90_usd"], 7.99)
        self.assertEqual(row["oos90_pct"], 0.0)

    def test_supplied_oos_overrides_observed_coverage(self):
        points = parse_pair_history(history((90, 7.99)))
        row = score_asin("B000000000", points, oos90_pct=60.0, now_minutes=NOW)
        self.assertEqual(row["verdict"], "UNSTABLE_STOCK")


class RankingTests(unittest.TestCase):
    def test_durable_outranks_spike_and_cheapest_wins_within_verdict(self):
        rows = [
            {"asin": "spike", "verdict": "CLEARANCE_SPIKE", "avg90_usd": 1.00},
            {"asin": "dear", "verdict": "DURABLE", "avg90_usd": 9.50},
            {"asin": "cheap", "verdict": "DURABLE", "avg90_usd": 6.25},
        ]
        self.assertEqual([r["asin"] for r in rank_rows(rows)],
                         ["cheap", "dear", "spike"])

    def test_missing_average_sorts_last_without_crashing(self):
        rows = [{"asin": "a", "verdict": "DURABLE", "avg90_usd": None},
                {"asin": "b", "verdict": "DURABLE", "avg90_usd": 5.0}]
        self.assertEqual([r["asin"] for r in rank_rows(rows)], ["b", "a"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
