
import unittest
import numpy as np
import pandas as pd

from modules.forecasting_engine import (
    prepare_time_series,
    create_lag_features,
    calculate_metrics,
    run_forecasting
)


class TestForecastingEngine(unittest.TestCase):

    def setUp(self):
        dates = pd.date_range(
            start="2023-01-01",
            periods=36,
            freq="ME"
        )

        self.df = pd.DataFrame({
            "date": dates,
            "sales": [
                1000 + i * 50 + (i % 4) * 30
                for i in range(36)
            ],
            "orders": [
                100 + i * 5
                for i in range(36)
            ]
        })

    def test_prepare_time_series(self):
        series = prepare_time_series(
            self.df,
            "date",
            "sales"
        )

        self.assertEqual(len(series), 36)
        self.assertTrue(series.notna().all())

    def test_lag_features(self):
        values = np.array([10, 20, 30, 40, 50, 60])

        features = create_lag_features(values)

        self.assertEqual(len(features), 3)
        self.assertIn("lag_1", features.columns)
        self.assertIn("lag_2", features.columns)
        self.assertIn("lag_3", features.columns)

    def test_metrics(self):
        actual = [100, 200, 300]
        predicted = [110, 190, 310]

        metrics = calculate_metrics(actual, predicted)

        self.assertIn("MAE", metrics)
        self.assertIn("RMSE", metrics)
        self.assertIn("MAPE", metrics)
        self.assertGreater(metrics["MAE"], 0)

    def test_forecasting_runs(self):
        result = run_forecasting(
            self.df,
            date_column="date",
            target_column="sales",
            horizon=3
        )

        self.assertEqual(len(result["forecast"]), 3)
        self.assertEqual(
            len(result["historical"]),
            36
        )

    def test_model_comparison(self):
        result = run_forecasting(
            self.df,
            "date",
            "sales",
            horizon=3
        )

        self.assertEqual(
            len(result["model_comparison"]),
            3
        )

        self.assertIn(
            "Random Forest",
            result["model_comparison"]["Model"].values
        )

        self.assertIn(
            "Linear Regression",
            result["model_comparison"]["Model"].values
        )

        self.assertIn(
            "Naive Baseline",
            result["model_comparison"]["Model"].values
        )

    def test_forecast_values_are_numeric(self):
        result = run_forecasting(
            self.df,
            "date",
            "sales",
            horizon=3
        )

        self.assertTrue(
            np.isfinite(
                result["forecast"]["Forecast"].to_numpy()
            ).all()
        )

    def test_source_dataframe_unchanged(self):
        original = self.df.copy(deep=True)

        run_forecasting(
            self.df,
            "date",
            "sales",
            horizon=3
        )

        pd.testing.assert_frame_equal(
            self.df,
            original
        )

    def test_missing_target_values(self):
        df = self.df.copy()
        df.loc[5:7, "sales"] = np.nan

        result = run_forecasting(
            df,
            "date",
            "sales",
            horizon=3
        )

        self.assertEqual(len(result["forecast"]), 3)

    def test_invalid_date_column(self):
        with self.assertRaises(ValueError):
            run_forecasting(
                self.df,
                "wrong_date",
                "sales"
            )

    def test_invalid_target_column(self):
        with self.assertRaises(ValueError):
            run_forecasting(
                self.df,
                "date",
                "wrong_target"
            )

    def test_invalid_horizon(self):
        with self.assertRaises(ValueError):
            run_forecasting(
                self.df,
                "date",
                "sales",
                horizon=30
            )

    def test_invalid_frequency(self):
        with self.assertRaises(ValueError):
            prepare_time_series(
                self.df,
                "date",
                "sales",
                frequency="YEARLY"
            )

    def test_constant_target(self):
        df = self.df.copy()
        df["sales"] = 100

        with self.assertRaises(ValueError):
            run_forecasting(
                df,
                "date",
                "sales"
            )


if __name__ == "__main__":
    unittest.main()
