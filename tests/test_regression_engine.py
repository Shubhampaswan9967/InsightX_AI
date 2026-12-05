
import unittest
import pandas as pd
import numpy as np

from modules.regression_engine import train_regression_models


class TestRegressionEngine(unittest.TestCase):

    def setUp(self):

        np.random.seed(42)

        rows = 100

        self.df = pd.DataFrame({
            "ad_spend": np.random.randint(100, 1000, rows),
            "website_visits": np.random.randint(100, 5000, rows),
            "region": np.random.choice(
                ["North", "South", "East", "West"],
                rows
            )
        })

        self.df["revenue"] = (
            self.df["ad_spend"] * 5
            + self.df["website_visits"] * 2
            + np.random.normal(0, 100, rows)
        )

        # Add missing feature values.
        self.df.loc[5:10, "ad_spend"] = np.nan
        self.df.loc[15:18, "region"] = None

        # Add one invalid target value.
        self.df.loc[20, "revenue"] = np.nan

    def test_models_train_successfully(self):

        result = train_regression_models(
            self.df,
            target_column="revenue"
        )

        self.assertEqual(
            len(result["model_results"]),
            4
        )

        self.assertIsNotNone(
            result["best_model"]
        )

        self.assertGreater(
            result["train_rows"],
            0
        )

        self.assertGreater(
            result["test_rows"],
            0
        )

    def test_model_comparison_columns(self):

        result = train_regression_models(
            self.df,
            target_column="revenue"
        )

        expected_columns = [
            "Model",
            "MAE",
            "RMSE",
            "R2 Score"
        ]

        self.assertEqual(
            list(result["comparison"].columns),
            expected_columns
        )

    def test_prediction_output(self):

        result = train_regression_models(
            self.df,
            target_column="revenue"
        )

        prediction_df = result["predictions"]

        self.assertIn("Actual", prediction_df.columns)
        self.assertIn("Predicted", prediction_df.columns)
        self.assertIn("Residual", prediction_df.columns)

        self.assertGreater(
            len(prediction_df),
            0
        )

    def test_missing_values_are_handled(self):

        result = train_regression_models(
            self.df,
            target_column="revenue"
        )

        self.assertIsNotNone(
            result["best_model"]
        )

    def test_source_dataframe_is_not_modified(self):

        original_df = self.df.copy(deep=True)

        train_regression_models(
            self.df,
            target_column="revenue"
        )

        pd.testing.assert_frame_equal(
            self.df,
            original_df
        )

    def test_custom_feature_selection(self):

        result = train_regression_models(
            self.df,
            target_column="revenue",
            feature_columns=[
                "ad_spend",
                "website_visits"
            ]
        )

        self.assertEqual(
            result["feature_columns"],
            ["ad_spend", "website_visits"]
        )

    def test_invalid_target_column(self):

        with self.assertRaises(ValueError):

            train_regression_models(
                self.df,
                target_column="wrong_column"
            )

    def test_target_cannot_be_feature(self):

        with self.assertRaises(ValueError):

            train_regression_models(
                self.df,
                target_column="revenue",
                feature_columns=[
                    "ad_spend",
                    "revenue"
                ]
            )

    def test_too_few_rows(self):

        small_df = self.df.head(5)

        with self.assertRaises(ValueError):

            train_regression_models(
                small_df,
                target_column="revenue"
            )

    def test_constant_target(self):

        constant_df = self.df.copy()

        constant_df["revenue"] = 100

        with self.assertRaises(ValueError):

            train_regression_models(
                constant_df,
                target_column="revenue"
            )


if __name__ == "__main__":
    unittest.main()
