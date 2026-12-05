import unittest
import pandas as pd

from modules.dashboard_engine import (
    get_numeric_columns,
    get_date_columns,
    get_categorical_columns,
    apply_dashboard_filters,
    calculate_dashboard_kpis,
    build_trend_data,
    build_category_data
)


class TestDashboardEngine(unittest.TestCase):

    def setUp(self):

        self.df = pd.DataFrame({
            "OrderDate": [
                "2026-01-01",
                "2026-01-02",
                "2026-02-01",
                "2026-02-02"
            ],
            "Category": [
                "Electronics",
                "Furniture",
                "Electronics",
                "Furniture"
            ],
            "Revenue": [1000, 2000, 3000, 4000],
            "Quantity": [2, 3, 4, 5]
        })

    def test_numeric_columns(self):

        result = get_numeric_columns(self.df)

        self.assertIn("Revenue", result)
        self.assertIn("Quantity", result)

    def test_date_columns(self):

        result = get_date_columns(self.df)

        self.assertIn("OrderDate", result)

    def test_categorical_columns(self):

        result = get_categorical_columns(self.df)

        self.assertIn("Category", result)

    def test_dashboard_kpis(self):

        result = calculate_dashboard_kpis(
            self.df,
            "Revenue"
        )

        self.assertEqual(result["total_rows"], 4)
        self.assertEqual(result["metric_sum"], 10000)
        self.assertEqual(result["metric_average"], 2500)

    def test_date_filter(self):

        result = apply_dashboard_filters(
            self.df,
            date_column="OrderDate",
            start_date=pd.Timestamp("2026-01-01").date(),
            end_date=pd.Timestamp("2026-01-31").date()
        )

        self.assertEqual(len(result), 2)

    def test_category_filter(self):

        result = apply_dashboard_filters(
            self.df,
            category_filters={
                "Category": ["Electronics"]
            }
        )

        self.assertEqual(len(result), 2)

    def test_trend_data(self):

        result = build_trend_data(
            self.df,
            "OrderDate",
            "Revenue",
            "sum",
            "Month"
        )

        self.assertEqual(len(result), 2)
        self.assertEqual(result["value"].sum(), 10000)

    def test_category_data(self):

        result = build_category_data(
            self.df,
            "Category",
            "Revenue",
            "sum"
        )

        self.assertEqual(len(result), 2)
        self.assertEqual(result["value"].sum(), 10000)

    def test_source_dataframe_not_modified(self):

        original = self.df.copy(deep=True)

        apply_dashboard_filters(
            self.df,
            category_filters={
                "Category": ["Electronics"]
            }
        )

        pd.testing.assert_frame_equal(
            self.df,
            original
        )


if __name__ == "__main__":
    unittest.main()