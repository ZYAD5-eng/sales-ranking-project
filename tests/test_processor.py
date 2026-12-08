"""Unit tests - run from the project root with:  python -m unittest discover tests"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.loader import DataLoadError, EmptyFileError, load_prices, load_products, load_sales
from src.processor import add_ranks, compute_summary, merge_datasets, sort_records


def make_file(folder, name, text):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


class TestProcessing(unittest.TestCase):
    def setUp(self):
        self.products = {"A": "Alpha", "B": "Beta", "C": "Gamma"}
        self.prices = {"A": 10.0, "B": 2.5, "C": 100.0}
        self.sales = {"A": 5, "B": 100, "C": 1}

    def test_revenue_and_merge(self):
        recs, warns = merge_datasets(self.products, self.prices, self.sales)
        self.assertEqual(warns, [])
        self.assertEqual({r["ProductID"]: r["Revenue"] for r in recs},
                         {"A": 50.0, "B": 250.0, "C": 100.0})

    def test_sort_by_quantity_and_revenue(self):
        recs, _ = merge_datasets(self.products, self.prices, self.sales)
        self.assertEqual([r["ProductID"] for r in sort_records(recs, "quantity")], ["B", "A", "C"])
        self.assertEqual([r["ProductID"] for r in sort_records(recs, "revenue")], ["B", "C", "A"])

    def test_missing_price_and_sales(self):
        del self.prices["A"]
        del self.sales["B"]
        recs, warns = merge_datasets(self.products, self.prices, self.sales)
        self.assertEqual({r["ProductID"] for r in recs}, {"B", "C"})
        self.assertEqual([r for r in recs if r["ProductID"] == "B"][0]["QuantitySold"], 0)
        self.assertEqual(len(warns), 2)

    def test_orphan_ids_reported(self):
        self.sales["Z"] = 9
        _, warns = merge_datasets(self.products, self.prices, self.sales)
        self.assertTrue(any("Z" in w for w in warns))

    def test_summary_and_ranks(self):
        recs, _ = merge_datasets(self.products, self.prices, self.sales)
        s = compute_summary(recs)
        self.assertEqual(s["num_products"], 3)
        self.assertEqual(s["total_units"], 106)
        self.assertEqual(s["total_revenue"], 400.0)
        self.assertEqual(s["best_selling"]["ProductID"], "B")
        self.assertEqual(add_ranks(sort_records(recs))[0]["Rank"], 1)

    def test_empty_summary_raises(self):
        with self.assertRaises(ValueError):
            compute_summary([])


class TestLoading(unittest.TestCase):
    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            load_products("does_not_exist.csv")

    def test_empty_and_header_only_file(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(EmptyFileError):
                load_prices(make_file(d, "e.csv", ""))
            with self.assertRaises(EmptyFileError):
                load_prices(make_file(d, "h.csv", "ProductID,Price\n"))

    def test_missing_column(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(DataLoadError):
                load_sales(make_file(d, "s.csv", "ProductID,Qty\nA,1\n"))

    def test_invalid_records_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            path = make_file(d, "s.csv", "ProductID,QuantitySold\nA,5\n,3\nB,x\nC,-1\nA,2\n")
            sales, warns = load_sales(path)
            self.assertEqual(sales, {"A": 7})      # duplicates are summed
            self.assertEqual(len(warns), 3)


if __name__ == "__main__":
    unittest.main()