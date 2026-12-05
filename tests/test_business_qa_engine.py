
import unittest
import pandas as pd

from modules.business_qa_engine import calculate_business_answer


class TestBusinessQAEngine(unittest.TestCase):

    def setUp(self):

        self.orders = pd.DataFrame({
            "order_id": [101, 102, 103, 104],
            "customer_id": [1, 1, 2, 3],
            "revenue": [100, 200, 150, 300],
            "quantity": [1, 2, 1, 3],
            "category": ["A", "A", "B", "B"]
        })

        self.customers = pd.DataFrame({
            "customer_id": [1, 2, 3],
            "customer_segment": [
                "Regular",
                "Premium",
                "Regular"
            ]
        })

        self.relationships = [{
            "source_table": "Orders",
            "source_column": "customer_id",
            "target_table": "Customers",
            "target_column": "customer_id",
            "relationship_type": "Many-to-One"
        }]

        self.tables = {
            "Orders": self.orders,
            "Customers": self.customers
        }

    def test_total_revenue(self):

        result = calculate_business_answer(
            self.tables,
            "What is the total revenue?",
            self.relationships
        )

        self.assertTrue(result["supported"])
        self.assertIn("750.00", result["answer"])

    def test_average_quantity(self):

        result = calculate_business_answer(
            self.tables,
            "What is the average quantity?",
            self.relationships
        )

        self.assertTrue(result["supported"])
        self.assertIn("1.75", result["answer"])

    def test_revenue_by_category(self):

        result = calculate_business_answer(
            self.tables,
            "Show revenue by category",
            self.relationships
        )

        self.assertTrue(result["supported"])
        self.assertEqual(result["result_type"], "table")

        result_df = result["data"]

        self.assertEqual(len(result_df), 2)

    def test_missing_values(self):

        tables = {
            "Orders": pd.DataFrame({
                "order_id": [1, 2, 3],
                "revenue": [100, None, 200]
            })
        }

        result = calculate_business_answer(
            tables,
            "Show missing values in Orders"
        )

        self.assertTrue(result["supported"])
        self.assertIn("1", result["answer"])

    def test_duplicate_rows(self):

        tables = {
            "Orders": pd.DataFrame({
                "order_id": [1, 1, 2],
                "revenue": [100, 100, 200]
            })
        }

        result = calculate_business_answer(
            tables,
            "Show duplicate rows in Orders"
        )

        self.assertTrue(result["supported"])
        self.assertIn("1", result["answer"])

    def test_safe_relationship_analysis(self):

        result = calculate_business_answer(
            self.tables,
            "Show revenue by customer_segment",
            self.relationships
        )

        self.assertTrue(result["supported"])
        self.assertEqual(result["result_type"], "table")

    def test_unsupported_question(self):

        result = calculate_business_answer(
            self.tables,
            "Predict next year's exact revenue"
        )

        self.assertFalse(result["supported"])

    def test_no_tables(self):

        result = calculate_business_answer(
            {},
            "What is the total revenue?"
        )

        self.assertFalse(result["supported"])


if __name__ == "__main__":
    unittest.main()
