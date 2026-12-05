
import numpy as np
import pandas as pd

from pandas.api.types import is_numeric_dtype, is_bool_dtype

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.pipeline import Pipeline


def prepare_clustering_features(df, feature_columns=None):
    """
    Prepare selected columns for clustering.
    Original dataframe ko modify nahi karta.
    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Dataset is empty.")

    if feature_columns is None:
        feature_columns = df.columns.tolist()

    feature_columns = list(dict.fromkeys(feature_columns))

    if not feature_columns:
        raise ValueError("Select at least one feature column.")

    missing_columns = [
        col for col in feature_columns if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Columns not found: {missing_columns}"
        )

    if len(feature_columns) > 30:
        raise ValueError(
            "Select a maximum of 30 feature columns for this module."
        )

    X = df[feature_columns].copy()

    # Convert datetime columns into useful numeric parts.
    for col in X.columns:
        if pd.api.types.is_datetime64_any_dtype(X[col]):
            X[f"{col}_year"] = X[col].dt.year
            X[f"{col}_month"] = X[col].dt.month
            X[f"{col}_day"] = X[col].dt.day
            X[f"{col}_weekday"] = X[col].dt.dayofweek
            X.drop(columns=[col], inplace=True)

    # Replace infinite numeric values.
    for col in X.columns:
        if is_numeric_dtype(X[col]) and not is_bool_dtype(X[col]):
            X[col] = X[col].replace(
                [np.inf, -np.inf], np.nan
            )

    # Remove completely empty and constant columns.
    X = X.dropna(axis=1, how="all")

    constant_columns = [
        col for col in X.columns
        if X[col].nunique(dropna=True) <= 1
    ]

    if constant_columns:
        X = X.drop(columns=constant_columns)

    if X.empty:
        raise ValueError(
            "No useful feature columns remain after preprocessing."
        )

    # Normalize categorical values to strings.
    for col in X.columns:
        if not is_numeric_dtype(X[col]) or is_bool_dtype(X[col]):
            X[col] = X[col].map(
                lambda value: (
                    str(value) if pd.notna(value) else np.nan
                )
            )

    numeric_columns = [
        col for col in X.columns
        if is_numeric_dtype(X[col]) and not is_bool_dtype(X[col])
    ]

    categorical_columns = [
        col for col in X.columns
        if col not in numeric_columns
    ]

    transformers = []

    if numeric_columns:
        numeric_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler())
        ])

        transformers.append((
            "numeric",
            numeric_pipeline,
            numeric_columns
        ))

    if categorical_columns:
        categorical_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(
                handle_unknown="ignore",
                min_frequency=2,
                max_categories=30
            ))
        ])

        transformers.append((
            "categorical",
            categorical_pipeline,
            categorical_columns
        ))

    preprocessor = ColumnTransformer(
        transformers=transformers,
        remainder="drop"
    )

    return X, preprocessor, numeric_columns, categorical_columns


def build_cluster_profile(original_df, feature_columns, labels):
    """
    Creates a simple profile for each generated cluster.
    """

    profile_df = original_df[feature_columns].copy()
    profile_df["Cluster"] = labels

    results = []

    for cluster_id, group in profile_df.groupby("Cluster"):
        row = {
            "Cluster": int(cluster_id),
            "Rows": len(group)
        }

        for col in feature_columns:
            series = group[col]

            if (
                is_numeric_dtype(series)
                and not is_bool_dtype(series)
            ):
                row[f"{col} Mean"] = round(
                    series.mean(), 2
                ) if series.notna().any() else np.nan

            else:
                modes = series.mode(dropna=True)
                row[f"{col} Common Value"] = (
                    str(modes.iloc[0]) if not modes.empty else "Missing"
                )

        results.append(row)

    return pd.DataFrame(results)


def run_kmeans_clustering(
    df,
    feature_columns=None,
    n_clusters=3,
    random_state=42
):
    """
    Run K-Means clustering and return results.
    """

    if not isinstance(n_clusters, int) or n_clusters < 2:
        raise ValueError("Number of clusters must be at least 2.")

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame.")
    
    
    if feature_columns is None:
       feature_columns = df.columns.tolist()
    else:
       feature_columns = list(feature_columns)

    X, preprocessor, numeric_columns, categorical_columns = (
        prepare_clustering_features(df, feature_columns)
    )

    if len(X) < 10:
        raise ValueError(
            "At least 10 usable rows are required."
        )

    if n_clusters >= len(X):
        raise ValueError(
            "Number of clusters must be smaller than the row count."
        )

    # Transform selected features.
    transformed = preprocessor.fit_transform(X)

    if transformed.shape[1] == 0:
        raise ValueError("No usable features were generated.")

    # Train K-Means.
    model = KMeans(
        n_clusters=n_clusters,
        random_state=random_state,
        n_init=10
    )

    labels = model.fit_predict(transformed)

    # Attach cluster labels to original rows.
    result_df = df.loc[X.index, feature_columns].copy()
    result_df["Cluster"] = labels

    # Cluster size summary.
    cluster_counts = (
        pd.Series(labels, name="Cluster")
        .value_counts()
        .sort_index()
        .rename_axis("Cluster")
        .reset_index(name="Rows")
    )

    # Cluster profile.
    cluster_profile = build_cluster_profile(
        df.loc[X.index],
        feature_columns,
        labels
    )

    # Silhouette score can be expensive on large datasets.
    score = None
    unique_labels = np.unique(labels)

    if 2 <= len(unique_labels) < len(labels):
        try:
            score = silhouette_score(
                transformed,
                labels,
                sample_size=min(5000, len(labels)),
                random_state=random_state
            )
        except Exception:
            score = None

    return {
        "model": model,
        "results": result_df,
        "cluster_counts": cluster_counts,
        "cluster_profile": cluster_profile,
        "inertia": float(model.inertia_),
        "silhouette_score": (
            float(score) if score is not None else None
        ),
        "n_clusters": n_clusters,
        "total_rows": len(X),
        "feature_columns": feature_columns,
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "encoded_feature_count": transformed.shape[1]
    }
