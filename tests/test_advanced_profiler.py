
import unittest
import pandas as pd

from modules.advanced_profiler import build_advanced_profile


class TestAdvancedProfiler(unittest.TestCase):

    def setUp(self):

        self.df = pd.DataFrame({

            "customer_id": [1, 2, 3, 3, 5],

            "customer_name": [
                "Rahul",
                "Priya",
                "Amit",
                "Amit",
                None
            ],

            "age": [25, 30, 35, 35, 40],

            "revenue": [5000, 7000, 3000, 3000, None],

            "order_date": [
                "2026-01-01",
                "2026-01-02",
                "2026-01-03",
                "2026-01-03",
                "2026-01-05"
            ]

        })

    def test_dataset_dimensions(self):

        profile = build_advanced_profile(self.df)

        self.assertEqual(profile["rows"], 5)

        self.assertEqual(profile["columns"], 5)

    def test_missing_values(self):

        profile = build_advanced_profile(self.df)

        self.assertEqual(profile["missing_count"], 2)

    def test_duplicate_rows(self):

        profile = build_advanced_profile(self.df)

        self.assertEqual(profile["duplicate_count"], 1)

    def test_numeric_columns(self):

        profile = build_advanced_profile(self.df)

        self.assertIn(
            "revenue",
            profile["numeric_columns"]
        )

    def test_quality_score_range(self):

        profile = build_advanced_profile(self.df)

        score = profile["quality_score"]["score"]

        self.assertGreaterEqual(score, 0)

        self.assertLessEqual(score, 100)

    def test_date_detection(self):

        profile = build_advanced_profile(self.df)

        self.assertIn(
            "order_date",
            profile["datetime_columns"]
        )

    def test_empty_dataset(self):

        empty_df = pd.DataFrame()

        profile = build_advanced_profile(empty_df)

        self.assertEqual(profile["rows"], 0)

        self.assertEqual(profile["columns"], 0)

        self.assertEqual(
            profile["quality_score"]["score"],
            100
        )


if __name__ == "__main__":

    unittest.main()
