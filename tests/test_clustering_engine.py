
import unittest
import numpy as np
import pandas as pd

from modules.clustering_engine import (
    prepare_clustering_features,
    run_kmeans_clustering
)


class TestClusteringEngine(unittest.TestCase):

    def setUp(self):
        np.random.seed(42)

        self.df = pd.DataFrame({
            "age": np.random.randint(18, 60, 100),
            "income": np.random.randint(15000, 100000, 100),
            "spending": np.random.randint(1, 100, 100),
            "city": np.random.choice(
                ["Mumbai", "Delhi", "Pune"], 100
            )
        })

    def test_clustering_runs(self):
        result = run_kmeans_clustering(
            self.df,
            n_clusters=3
        )

        self.assertEqual(result["n_clusters"], 3)
        self.assertEqual(len(result["results"]), 100)

    def test_cluster_labels(self):
        result = run_kmeans_clustering(
            self.df,
            n_clusters=3
        )

        self.assertEqual(
            result["results"]["Cluster"].nunique(),
            3
        )

    def test_cluster_counts(self):
        result = run_kmeans_clustering(
            self.df,
            n_clusters=3
        )

        self.assertEqual(
            result["cluster_counts"]["Rows"].sum(),
            100
        )

    def test_cluster_profile(self):
        result = run_kmeans_clustering(
            self.df,
            n_clusters=3
        )

        self.assertEqual(
            len(result["cluster_profile"]),
            3
        )

    def test_source_dataframe_unchanged(self):
        original = self.df.copy(deep=True)

        run_kmeans_clustering(
            self.df,
            n_clusters=3
        )

        pd.testing.assert_frame_equal(
            self.df,
            original
        )

    def test_missing_values(self):
        df = self.df.copy()
        df.loc[0:10, "income"] = np.nan
        df.loc[15:20, "city"] = None

        result = run_kmeans_clustering(
            df,
            n_clusters=3
        )

        self.assertEqual(len(result["results"]), 100)

    def test_custom_features(self):
        result = run_kmeans_clustering(
            self.df,
            feature_columns=["age", "income"],
            n_clusters=2
        )

        self.assertEqual(result["n_clusters"], 2)
        self.assertEqual(
            result["feature_columns"],
            ["age", "income"]
        )

    def test_invalid_cluster_count(self):
        with self.assertRaises(ValueError):
            run_kmeans_clustering(
                self.df,
                n_clusters=1
            )

    def test_empty_dataset(self):
        with self.assertRaises(ValueError):
            run_kmeans_clustering(
                pd.DataFrame(),
                n_clusters=2
            )

    def test_too_few_rows(self):
        small_df = self.df.head(5)

        with self.assertRaises(ValueError):
            run_kmeans_clustering(
                small_df,
                n_clusters=2
            )

    def test_invalid_feature(self):
        with self.assertRaises(ValueError):
            run_kmeans_clustering(
                self.df,
                feature_columns=["wrong_column"],
                n_clusters=2
            )


if __name__ == "__main__":
    unittest.main()
