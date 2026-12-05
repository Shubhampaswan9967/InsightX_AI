
import unittest

import numpy as np
import pandas as pd

from modules.classification_engine import (
    train_classification_models
)


class TestClassificationEngine(unittest.TestCase):

    def setUp(self):

        np.random.seed(42)

        rows = 150

        self.df = pd.DataFrame({
            "age": np.random.randint(18, 65, rows),
            "income": np.random.randint(15000, 150000, rows),
            "credit_score": np.random.randint(300, 850, rows),
            "city": np.random.choice(
                ["Mumbai", "Delhi", "Pune", "Chennai"],
                rows
            )
        })

        self.df["loan_status"] = np.where(
            (
                (self.df["income"] > 65000)
                & (self.df["credit_score"] > 600)
            ),
            "Approved",
            "Rejected"
        )

        # Add some missing feature values.
        self.df.loc[5:12, "income"] = np.nan
        self.df.loc[15:20, "city"] = None

        # Add missing target values.
        self.df.loc[25:27, "loan_status"] = None

    def test_models_train_successfully(self):

        result = train_classification_models(
            self.df,
            target_column="loan_status"
        )

        self.assertEqual(
            len(result["model_results"]),
            3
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

        result = train_classification_models(
            self.df,
            target_column="loan_status"
        )

        expected = [
            "Model",
            "Accuracy",
            "Precision (Weighted)",
            "Recall (Weighted)",
            "F1 (Weighted)",
            "F1 (Macro)"
        ]

        self.assertEqual(
            list(result["comparison"].columns),
            expected
        )

    def test_prediction_output(self):

        result = train_classification_models(
            self.df,
            target_column="loan_status"
        )

        prediction_df = result["predictions"]

        self.assertIn("Actual", prediction_df.columns)
        self.assertIn("Predicted", prediction_df.columns)
        self.assertIn("Correct", prediction_df.columns)
        self.assertIn("Confidence", prediction_df.columns)

    def test_confusion_matrix(self):

        result = train_classification_models(
            self.df,
            target_column="loan_status"
        )

        cm = result["confusion_matrix"]

        self.assertEqual(
            cm.shape,
            (2, 2)
        )

        self.assertEqual(
            int(cm.to_numpy().sum()),
            result["test_rows"]
        )

    def test_classification_report(self):

        result = train_classification_models(
            self.df,
            target_column="loan_status"
        )

        report = result["classification_report"]

        self.assertIn(
            "accuracy",
            report.index
        )

        self.assertIn(
            "weighted avg",
            report.index
        )

    def test_source_dataframe_is_not_modified(self):

        original_df = self.df.copy(deep=True)

        train_classification_models(
            self.df,
            target_column="loan_status"
        )

        pd.testing.assert_frame_equal(
            self.df,
            original_df
        )

    def test_custom_feature_selection(self):

        result = train_classification_models(
            self.df,
            target_column="loan_status",
            feature_columns=[
                "age",
                "income",
                "credit_score"
            ]
        )

        self.assertEqual(
            result["feature_columns"],
            ["age", "income", "credit_score"]
        )

    def test_invalid_target_column(self):

        with self.assertRaises(ValueError):

            train_classification_models(
                self.df,
                target_column="wrong_column"
            )

    def test_target_cannot_be_feature(self):

        with self.assertRaises(ValueError):

            train_classification_models(
                self.df,
                target_column="loan_status",
                feature_columns=[
                    "age",
                    "loan_status"
                ]
            )

    def test_single_class_target(self):

        df = self.df.copy()

        df["loan_status"] = "Approved"

        with self.assertRaises(ValueError):

            train_classification_models(
                df,
                target_column="loan_status"
            )

    def test_rare_class_is_rejected(self):

        df = self.df.copy()

        df["loan_status"] = "Approved"

        df.loc[0, "loan_status"] = "Rare"

        with self.assertRaises(ValueError):

            train_classification_models(
                df,
                target_column="loan_status"
            )

    def test_multiclass_classification(self):

        df = self.df.copy()

        df["risk_level"] = np.where(
            df["credit_score"] >= 700,
            "Low",
            np.where(
                df["credit_score"] >= 550,
                "Medium",
                "High"
            )
        )

        result = train_classification_models(
            df,
            target_column="risk_level"
        )

        self.assertEqual(
            result["number_of_classes"],
            3
        )

        self.assertEqual(
            result["confusion_matrix"].shape,
            (3, 3)
        )


if __name__ == "__main__":
    unittest.main()
