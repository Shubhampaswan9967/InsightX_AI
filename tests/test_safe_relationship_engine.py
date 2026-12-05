
import unittest
import pandas as pd

from modules.safe_relationship_engine import (
    profile_keys,
    detect_relationship_candidates,
    validate_join,
    perform_safe_join
)


class TestSafeRelationshipEngine(unittest.TestCase):

    def setUp(self):
        self.customers = pd.DataFrame({
            "customer_id": [1, 2, 3, 4],
            "customer_name": ["A", "B", "C", "D"]
        })

        self.orders = pd.DataFrame({
            "order_id": [101, 102, 103, 104, 105],
            "customer_id": [1, 1, 2, 3, 99]
        })

    def test_profile_keys(self):
        result = profile_keys({
            "customers": self.customers
        })

        self.assertFalse(result.empty)

        customer_key = result[
            (result["table"] == "customers")
            & (result["column"] == "customer_id")
        ].iloc[0]

        self.assertTrue(customer_key["is_unique"])

    def test_relationship_detection(self):
        result = detect_relationship_candidates({
            "customers": self.customers,
            "orders": self.orders
        })

        self.assertTrue(len(result) > 0)

        matching = [
            item for item in result
            if item["source_table"] == "orders"
            and item["target_table"] == "customers"
        ]

        self.assertTrue(len(matching) > 0)

    def test_join_cardinality(self):
        report = validate_join(
            self.orders,
            self.customers,
            "customer_id",
            "customer_id",
            join_type="left"
        )

        self.assertEqual(
            report["cardinality"],
            "Many-to-One"
        )

    def test_unmatched_keys(self):
        report = validate_join(
            self.orders,
            self.customers,
            "customer_id",
            "customer_id",
            join_type="left"
        )

        self.assertEqual(
            report["left_unmatched_rows"],
            1
        )

    def test_safe_left_join(self):
        result, report = perform_safe_join(
            self.orders,
            self.customers,
            "customer_id",
            "customer_id",
            join_type="left"
        )

        self.assertEqual(len(result), len(self.orders))
        self.assertIn("_join_status", result.columns)
        self.assertTrue(report["safe_to_proceed"])

    def test_many_to_many_detection(self):
        left = pd.DataFrame({
            "id": [1, 1, 2]
        })

        right = pd.DataFrame({
            "id": [1, 1, 2]
        })

        report = validate_join(
            left,
            right,
            "id",
            "id",
            join_type="inner"
        )

        self.assertEqual(
            report["cardinality"],
            "Many-to-Many"
        )

    def test_join_expansion_protection(self):
        left = pd.DataFrame({
            "id": [1, 1, 1, 2]
        })

        right = pd.DataFrame({
            "id": [1, 1, 1, 2]
        })

        with self.assertRaises(ValueError):
            perform_safe_join(
                left,
                right,
                "id",
                "id",
                join_type="inner",
                max_output_rows=5
            )


if __name__ == "__main__":
    unittest.main()
