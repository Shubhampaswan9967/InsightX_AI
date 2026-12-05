
import pandas as pd

import numpy as np

from pandas.api.types import (
    is_numeric_dtype,
    is_bool_dtype,
    is_datetime64_any_dtype
)

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def prepare_feature_frame(X):
    """
    Prepare feature columns:
    - Copy input data
    - Extract useful parts from datetime columns
    - Remove completely empty columns
    - Keep source dataframe unchanged
    """

    if not isinstance(X, pd.DataFrame):
        raise TypeError("X must be a pandas DataFrame.")

    if X.empty:
        raise ValueError("Feature dataset is empty.")

    X = X.copy(deep=True)

    # Replace infinite numeric values with missing values.
    X = X.replace([float("inf"), float("-inf")], pd.NA)

    # Convert native datetime columns into numeric features.
    datetime_columns = [
        col for col in X.columns
        if is_datetime64_any_dtype(X[col])
    ]

    for col in datetime_columns:
        X[f"{col}_year"] = X[col].dt.year
        X[f"{col}_month"] = X[col].dt.month
        X[f"{col}_day"] = X[col].dt.day
        X[f"{col}_dayofweek"] = X[col].dt.dayofweek

        X.drop(columns=[col], inplace=True)

    # Completely empty columns cannot help the model.
    empty_columns = [
        col for col in X.columns
        if X[col].isna().all()
    ]

    if empty_columns:
        X.drop(columns=empty_columns, inplace=True)
        
        
    for col in X.columns:
        if not is_numeric_dtype(X[col]):
            X[col] = X[col].map(
                lambda value: (
                    str(value) if pd.notna(value) else np.nan
                )
            )    

    if X.shape[1] == 0:
        raise ValueError(
            "No usable feature columns found."
        )

    return X


def get_feature_groups(X):
    """
    Identify numerical and categorical feature columns.
    """

    numeric_columns = [
        col for col in X.columns
        if is_numeric_dtype(X[col])
        and not is_bool_dtype(X[col])
    ]

    categorical_columns = [
        col for col in X.columns
        if col not in numeric_columns
    ]

    return numeric_columns, categorical_columns


def build_preprocessor(X):
    """
    Build preprocessing pipeline without fitting on test data.
    """

    X = prepare_feature_frame(X)

    numeric_columns, categorical_columns = (
        get_feature_groups(X)
    )

    transformers = []

    if numeric_columns:
        numeric_pipeline = Pipeline(
            steps=[
                (
                    "imputer",
                    SimpleImputer(strategy="median")
                ),
                (
                    "scaler",
                    StandardScaler()
                )
            ]
        )

        transformers.append(
            (
                "numeric",
                numeric_pipeline,
                numeric_columns
            )
        )

    if categorical_columns:
        categorical_pipeline = Pipeline(
            steps=[
                (
                    "imputer",
                    SimpleImputer(strategy="most_frequent")
                ),
                (
                    "encoder",
                    OneHotEncoder(
                        handle_unknown="ignore",
                        min_frequency=2
                    )
                )
            ]
        )

        transformers.append(
            (
                "categorical",
                categorical_pipeline,
                categorical_columns
            )
        )

    if not transformers:
        raise ValueError(
            "No numerical or categorical features available."
        )

    preprocessor = ColumnTransformer(
        transformers=transformers,
        remainder="drop"
    )

    feature_info = {
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "datetime_features_created": True
    }

    return preprocessor, feature_info
