
import math

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

from modules.ml_preprocessing import (
    prepare_feature_frame,
    build_preprocessor
)


def train_classification_models(
    df,
    target_column,
    feature_columns=None,
    test_size=0.20,
    random_state=42
):
    """
    Train and compare classification models.

    Supports binary and multiclass classification.

    Returns model comparison, predictions, confusion matrix,
    classification report and best trained model.
    """

    # --------------------------------
    # 1. INPUT VALIDATION
    # --------------------------------

    if not isinstance(df, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    if df.empty:
        raise ValueError("Dataset is empty.")

    if target_column not in df.columns:
        raise ValueError(
            "Target column does not exist."
        )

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

    feature_columns = list(
        dict.fromkeys(feature_columns)
    )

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
        raise ValueError(
            "Select at least one feature column."
        )

    # --------------------------------
    # 3. PREPARE TARGET
    # --------------------------------

    working_df = df[
        feature_columns + [target_column]
    ].copy(deep=True)

    y = working_df[target_column]

    valid_target = y.notna()

    X = working_df.loc[
        valid_target,
        feature_columns
    ].copy()

    y = y.loc[valid_target].astype(str)

    if len(X) < 10:
        raise ValueError(
            "At least 10 valid target rows are required."
        )

    class_counts = y.value_counts()

    number_of_classes = len(class_counts)

    if number_of_classes < 2:
        raise ValueError(
            "Classification requires at least 2 target classes."
        )

    if number_of_classes > 50:
        raise ValueError(
            "More than 50 target classes detected. "
            "This module is designed for classification, "
            "not high-cardinality identifier prediction."
        )

    if class_counts.min() < 2:
        raise ValueError(
            "Every target class must contain at least "
            "2 records for stratified train-test splitting."
        )

    # --------------------------------
    # 4. PREPARE FEATURES
    # --------------------------------

    X = prepare_feature_frame(X)

    if len(X) < 10:
        raise ValueError(
            "Not enough usable feature rows."
        )

    # --------------------------------
    # 5. VALIDATE STRATIFIED SPLIT
    # --------------------------------

    test_rows = math.ceil(
        len(X) * test_size
    )

    train_rows = len(X) - test_rows

    if test_rows < number_of_classes:
        raise ValueError(
            "Test data is too small to represent all classes. "
            "Increase the test percentage or provide more rows."
        )

    if train_rows < number_of_classes:
        raise ValueError(
            "Training data is too small to represent all classes."
        )

    # --------------------------------
    # 6. TRAIN TEST SPLIT
    # --------------------------------

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y
    )

    # --------------------------------
    # 7. PREPROCESSOR
    # --------------------------------

    preprocessor, feature_info = build_preprocessor(
        X_train
    )

    # --------------------------------
    # 8. CLASSIFICATION MODELS
    # --------------------------------

    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=random_state
        ),

        "Decision Tree": DecisionTreeClassifier(
            max_depth=10,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=random_state
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=12,
            min_samples_leaf=2,
            class_weight="balanced_subsample",
            random_state=random_state,
            n_jobs=-1
        )
    }

    model_results = {}
    comparison_rows = []

    # --------------------------------
    # 9. TRAIN AND EVALUATE
    # --------------------------------

    for model_name, estimator in models.items():

        pipeline = Pipeline(
            steps=[
                (
                    "preprocessor",
                    clone(preprocessor)
                ),
                (
                    "model",
                    estimator
                )
            ]
        )

        pipeline.fit(
            X_train,
            y_train
        )

        predictions = pipeline.predict(
            X_test
        )

        accuracy = accuracy_score(
            y_test,
            predictions
        )

        precision = precision_score(
            y_test,
            predictions,
            average="weighted",
            zero_division=0
        )

        recall = recall_score(
            y_test,
            predictions,
            average="weighted",
            zero_division=0
        )

        f1 = f1_score(
            y_test,
            predictions,
            average="weighted",
            zero_division=0
        )

        # Macro F1 gives equal importance to each class.
        macro_f1 = f1_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0
        )

        result = {
            "model": pipeline,
            "accuracy": float(accuracy),
            "precision": float(precision),
            "recall": float(recall),
            "f1_weighted": float(f1),
            "f1_macro": float(macro_f1),
            "predictions": predictions
        }

        model_results[model_name] = result

        comparison_rows.append({
            "Model": model_name,
            "Accuracy": round(float(accuracy), 4),
            "Precision (Weighted)": round(
                float(precision), 4
            ),
            "Recall (Weighted)": round(
                float(recall), 4
            ),
            "F1 (Weighted)": round(
                float(f1), 4
            ),
            "F1 (Macro)": round(
                float(macro_f1), 4
            )
        })

    # --------------------------------
    # 10. MODEL COMPARISON
    # --------------------------------

    comparison_df = pd.DataFrame(
        comparison_rows
    )

    comparison_df = comparison_df.sort_values(
        by=[
            "F1 (Weighted)",
            "Accuracy"
        ],
        ascending=False
    ).reset_index(drop=True)

    best_model_name = comparison_df.iloc[0]["Model"]

    best_result = model_results[best_model_name]

    best_model = best_result["model"]

    best_predictions = best_result["predictions"]

    # --------------------------------
    # 11. CLASS LABELS
    # --------------------------------

    class_labels = sorted(
        y.unique().tolist()
    )

    # --------------------------------
    # 12. CONFUSION MATRIX
    # --------------------------------

    cm = confusion_matrix(
        y_test,
        best_predictions,
        labels=class_labels
    )

    confusion_df = pd.DataFrame(
        cm,
        index=[
            f"Actual: {label}"
            for label in class_labels
        ],
        columns=[
            f"Predicted: {label}"
            for label in class_labels
        ]
    )

    # --------------------------------
    # 13. CLASSIFICATION REPORT
    # --------------------------------

    report = classification_report(
        y_test,
        best_predictions,
        labels=class_labels,
        output_dict=True,
        zero_division=0
    )

    report_df = pd.DataFrame(report).transpose()

    # --------------------------------
    # 14. ACTUAL VS PREDICTED
    # --------------------------------

    prediction_df = pd.DataFrame(
        {
            "Actual": y_test.to_numpy(),
            "Predicted": best_predictions
        },
        index=y_test.index
    )

    prediction_df["Correct"] = (
        prediction_df["Actual"]
        == prediction_df["Predicted"]
    )

    # --------------------------------
    # 15. PREDICTION CONFIDENCE
    # --------------------------------

    if hasattr(best_model, "predict_proba"):

        probabilities = best_model.predict_proba(
            X_test
        )

        prediction_df["Confidence"] = (
            probabilities.max(axis=1)
        )

    # --------------------------------
    # 16. RETURN RESULTS
    # --------------------------------

    return {
        "model_results": model_results,
        "comparison": comparison_df,
        "best_model_name": best_model_name,
        "best_model": best_model,
        "best_metrics": best_result,
        "predictions": prediction_df,
        "confusion_matrix": confusion_df,
        "classification_report": report_df,
        "feature_info": feature_info,
        "class_labels": class_labels,
        "number_of_classes": number_of_classes,
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "valid_rows": len(X),
        "dropped_target_rows": int((~valid_target).sum()),
        "target_column": target_column,
        "feature_columns": feature_columns
    }
