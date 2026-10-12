"""Pipeline tests: response decoding, selection building, CSV output.

Product objects here are hand-built in Keepa's documented shape (csv index 1 is
NEW, pairs of [keepaTime, cents], -1 meaning no offer). No network, no key.
"""
import csv
import os
import tempfile
import unittest

from durability import MINUTES_PER_DAY, write_rows
import sourcing

NOW = 8_000_000


def pairs(*points):
    """(days_ago, dollars_or_None) -> flat Keepa pair array."""
    flat = []
    for days_ago, dollars in sorted(points, key=lambda p: -p[0]):
        flat.append(NOW - int(days_ago * MINUTES_PER_DAY))
        flat.append(-1 if dollars is None else int(round(dollars * 100)))
    return flat


def product(asin, new=None, amazon=None, **fields):
    """A product object with csv index 1 = NEW and index 0 = AMAZON."""
    arrays = [amazon, new] if (new is not None or amazon is not None) else []
    item = {"asin": asin, "csv": arrays}
    item.update(fields)
    return item


class Args:
    """Stand-in for the argparse namespace build_selection consumes."""
    keywords = "leggings women high waisted"
    exclude = None
    category = sourcing.ROOT_CATEGORY_CLOTHING
    cap = 12.0
    oos_max = 20.0
    max_discount = 35.0
    min_reviews = 0


class SelectionTests(unittest.TestCase):
    def test_durability_test_is_pushed_into_the_query(self):
        selection = sourcing.build_selection(Args())
        # The 90-day average must be affordable: this is what rejects clearance.
        self.assertEqual(selection["avg90_NEW_lte"], 1200)
        self.assertEqual(selection["current_NEW_lte"], 1200)
        # Must be the per-type NEW field: the plain outOfStockPercentage90_lte
        # applies to the AMAZON offer, which is 100% out of stock on nearly
        # every third-party legging, and silently empties the result set
        # (16,300 matches -> 1).
        self.assertEqual(selection["outOfStockPercentage90_NEW_lte"], 20)
        self.assertEqual(selection["deltaPercent90_NEW_lte"], 35)

    def test_cap_converts_dollars_to_cents(self):
        args = Args()
        args.cap = 9.5
        self.assertEqual(sourcing.build_selection(args)["avg90_NEW_lte"], 950)

    def test_discount_filter_can_be_disabled(self):
        args = Args()
        args.max_discount = None
        self.assertNotIn("deltaPercent90_NEW_lte", sourcing.build_selection(args))

    def test_excluded_words_are_marked(self):
        args = Args()
        args.exclude = "capri,maternity"
        title = sourcing.build_selection(args)["title"]
        self.assertIn("✜capri", title)
        self.assertIn("✜maternity", title)


class HistoryExtractionTests(unittest.TestCase):
    def test_prefers_new_over_amazon(self):
        item = product("A", new=pairs((30, 7.99)), amazon=pairs((30, 19.99)))
        points = sourcing.first_price_history(item)
        self.assertEqual(points[-1][1], 799)

    def test_falls_back_to_amazon_when_new_is_empty(self):
        item = product("A", new=[], amazon=pairs((30, 19.99)))
        self.assertEqual(sourcing.first_price_history(item)[-1][1], 1999)

    def test_missing_csv_is_not_a_crash(self):
        self.assertEqual(sourcing.first_price_history({"asin": "A"}), [])
        self.assertEqual(sourcing.first_price_history({"asin": "A", "csv": None}), [])

    def test_short_csv_array_is_not_an_index_error(self):
        self.assertEqual(sourcing.first_price_history({"asin": "A", "csv": [None]}), [])


class VariationAttributeTests(unittest.TestCase):
    def test_reads_size_and_colour(self):
        item = product("A", attributes=[{"dimension": "Size", "value": "XS"},
                                        {"dimension": "Colour", "value": "Black"}])
        found = sourcing.variation_attributes(item)
        self.assertEqual(found["size"], "XS")
        self.assertEqual(found["color"], "Black")

    def test_ignores_unrelated_dimensions(self):
        item = product("A", attributes=[{"dimension": "Style", "value": "Capri"}])
        self.assertEqual(sourcing.variation_attributes(item), {})

    def test_no_attributes_is_empty(self):
        self.assertEqual(sourcing.variation_attributes(product("A")), {})


class OutputTests(unittest.TestCase):
    def test_csv_round_trip_ranks_and_drops_unknown_keys(self):
        rows = [
            {"asin": "SPIKE", "verdict": "CLEARANCE_SPIKE", "avg90_usd": 18.90,
             "current_usd": 3.99, "unexpected_key": "must not crash"},
            {"asin": "GOOD", "verdict": "DURABLE", "avg90_usd": 7.99,
             "current_usd": 7.99},
        ]
        handle, path = tempfile.mkstemp(suffix=".csv")
        os.close(handle)
        try:
            write_rows(rows, path)
            with open(path, newline="", encoding="utf-8") as fh:
                out = list(csv.DictReader(fh))
            self.assertEqual([r["asin"] for r in out], ["GOOD", "SPIKE"])
            self.assertNotIn("unexpected_key", out[0])
        finally:
            os.unlink(path)


class SeedReadingTests(unittest.TestCase):
    def test_reads_asin_column_and_keeps_extra_fields(self):
        handle, path = tempfile.mkstemp(suffix=".csv")
        os.close(handle)
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("asin,source,category\nB0F79VMRCJ,research,Sports bra\n")
            asins, extra = sourcing.read_asins(path)
            self.assertEqual(asins, ["B0F79VMRCJ"])
            self.assertEqual(extra["B0F79VMRCJ"]["category"], "Sports bra")
        finally:
            os.unlink(path)

    def test_reads_a_flat_list(self):
        handle, path = tempfile.mkstemp(suffix=".txt")
        os.close(handle)
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("# comment\nB0F79VMRCJ\nb0cbs1rsbd\n")
            asins, _ = sourcing.read_asins(path)
            self.assertEqual(asins, ["B0F79VMRCJ", "B0CBS1RSBD"])
        finally:
            os.unlink(path)

    def test_real_seeds_file_parses(self):
        here = os.path.dirname(os.path.abspath(__file__))
        asins, extra = sourcing.read_asins(os.path.join(here, "seeds.csv"))
        self.assertEqual(len(asins), 45)
        self.assertEqual(len(set(asins)), 45, "seeds.csv must not repeat an ASIN")
        # The B3 sports bra from RESEARCH.md must be in the qualification set.
        self.assertIn("B0F79VMRCJ", asins)
        self.assertEqual(extra["B0F79VMRCJ"]["source"], "research_candidates")


if __name__ == "__main__":
    unittest.main(verbosity=2)
