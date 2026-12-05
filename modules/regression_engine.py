
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LinearRegression, Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from modules.ml_preprocessing import (
    prepare_feature_frame,
    build_preprocessor
)


def train_regression_models(
    df,
    target_column,
    feature_columns=None,
    test_size=0.20,
    random_state=42
):
    """
    Train and compare multiple regression models.

    Returns:
        model results
        comparison dataframe
        best model
        holdout predictions
        feature information
    """

    # --------------------------------
    # 1. INPUT VALIDATION
    # --------------------------------

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Dataset is empty.")

    if target_column not in df.columns:
        raise ValueError("Target column does not exist.")

    if not 0.10 <= test_size <= 0.40:
        raise ValueError(
            "Test size must be between 0.10 and 0.40."
        )

    # --------------------------------
    # 2. SELECT FEATURES
    # --------------------------------

    if feature_columns is None:
        feature_columns = [
            col for col in df.columns
            if col != target_column
        ]

    feature_columns = list(dict.fromkeys(feature_columns))

    if target_column in feature_columns:
        raise ValueError(
            "Target column cannot be used as a feature."
        )

    missing_columns = [
        col for col in feature_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Unknown feature columns: {missing_columns}"
        )

    if not feature_columns:
        raise ValueError("Select at least one feature column.")

    # --------------------------------
    # 3. PREPARE TARGET
    # --------------------------------

    working_df = df[
        feature_columns + [target_column]
    ].copy(deep=True)

    y = pd.to_numeric(
        working_df[target_column],
        errors="coerce"
    )

    y = y.replace(
        [np.inf, -np.inf],
        np.nan
    )

    valid_target = y.notna()

    X = working_df.loc[
        valid_target,
        feature_columns
    ].copy()

    y = y.loc[valid_target].astype(float)

    if len(X) < 10:
        raise ValueError(
            "At least 10 valid target rows are required "
            "for regression training."
        )

    if y.nunique() < 2:
        raise ValueError(
            "Target column must contain at least "
            "two different numerical values."
        )

    # --------------------------------
    # 4. PREPROCESS FEATURES
    # --------------------------------

    X = prepare_feature_frame(X)

    if len(X) < 10:
        raise ValueError(
            "Not enough usable rows after preprocessing."
        )

    # --------------------------------
    # 5. TRAIN TEST SPLIT
    # --------------------------------

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state
    )

    if len(X_train) < 2 or len(X_test) < 2:
        raise ValueError(
            "Not enough training or testing rows."
        )

    # --------------------------------
    # 6. PREPROCESSOR
    # --------------------------------

    preprocessor, feature_info = build_preprocessor(
        X_train
    )

    # --------------------------------
    # 7. MODELS
    # --------------------------------

    models = {
        "Linear Regression": LinearRegression(),

        "Ridge Regression": Ridge(
            alpha=1.0
        ),

        "Decision Tree": DecisionTreeRegressor(
            max_depth=10,
            min_samples_leaf=2,
            random_state=random_state
        ),

        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            max_depth=12,
            min_samples_leaf=2,
            random_state=random_state,
            n_jobs=-1
        )
    }

    model_results = {}
    comparison_rows = []

    # --------------------------------
    # 8. TRAIN AND EVALUATE
    # --------------------------------

    for model_name, estimator in models.items():

        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("model", estimator)
            ]
        )

        pipeline.fit(
            X_train,
            y_train
        )

        predictions = pipeline.predict(X_test)

        predictions = np.asarray(
            predictions,
            dtype=float
        )

        mae = mean_absolute_error(
            y_test,
            predictions
        )

        rmse = float(
            np.sqrt(
                mean_squared_error(
                    y_test,
                    predictions
                )
            )
        )

        r2 = (
            float(r2_score(y_test, predictions))
            if len(y_test) >= 2
            else None
        )

        result = {
            "model": pipeline,
            "mae": float(mae),
            "rmse": rmse,
            "r2": r2,
            "predictions": predictions
        }

        model_results[model_name] = result

        comparison_rows.append({
            "Model": model_name,
            "MAE": round(float(mae), 4),
            "RMSE": round(rmse, 4),
            "R2 Score": (
                round(r2, 4)
                if r2 is not None
                else None
            )
        })

    # --------------------------------
    # 9. MODEL COMPARISON
    # --------------------------------

    comparison_df = pd.DataFrame(
        comparison_rows
    )

    comparison_df = comparison_df.sort_values(
        by="RMSE",
        ascending=True
    ).reset_index(drop=True)

    best_model_name = comparison_df.iloc[0]["Model"]

    best_model = model_results[
        best_model_name
    ]["model"]

    best_predictions = model_results[
        best_model_name
    ]["predictions"]

    # --------------------------------
    # 10. ACTUAL VS PREDICTED
    # --------------------------------

    prediction_df = pd.DataFrame({
        "Actual": y_test.to_numpy(),
        "Predicted": best_predictions
    }, index=y_test.index)

    prediction_df["Residual"] = (
        prediction_df["Actual"]
        - prediction_df["Predicted"]
    )

    prediction_df = prediction_df.sort_index()

    # --------------------------------
    # 11. RETURN RESULTS
    # --------------------------------

    return {
        "model_results": model_results,
        "comparison": comparison_df,
        "best_model_name": best_model_name,
        "best_model": best_model,
        "best_metrics": model_results[best_model_name],
        "predictions": prediction_df,
        "feature_info": feature_info,
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "valid_rows": len(X),
        "dropped_target_rows": int((~valid_target).sum()),
        "target_column": target_column,
        "feature_columns": feature_columns
    }
