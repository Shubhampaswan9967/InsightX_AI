
import pandas as pd
import numpy as np


def validate_table(df):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame")

    issues = []

    rows, cols = df.shape

    # Empty dataset
    if rows == 0:
        issues.append({
            "Severity": "Critical",
            "Issue": "Dataset has no rows",
            "Column": "All",
            "Recommendation": "Upload a dataset containing records"
        })

    if cols == 0:
        issues.append({
            "Severity": "Critical",
            "Issue": "Dataset has no columns",
            "Column": "All",
            "Recommendation": "Check the file header"
        })

        return pd.DataFrame(issues)

    # Duplicate column names
    duplicate_columns = df.columns[
        df.columns.duplicated()
    ].tolist()

    for col in duplicate_columns:

        issues.append({
            "Severity": "Critical",
            "Issue": "Duplicate column name",
            "Column": str(col),
            "Recommendation": "Rename duplicate columns"
        })

    # Blank column names
    for col in df.columns:

        if str(col).strip() == "":

            issues.append({
                "Severity": "High",
                "Issue": "Blank column name",
                "Column": str(col),
                "Recommendation": "Give the column a meaningful name"
            })

    # Column-level checks
    for col in df.columns:

        series = df[col]

        missing_count = int(series.isna().sum())

        missing_pct = (
            missing_count / rows * 100
            if rows else 0
        )

        if missing_pct >= 50:

            issues.append({
                "Severity": "High",
                "Issue": f"{missing_pct:.2f}% missing values",
                "Column": str(col),
                "Recommendation": "Review missing-value handling"
            })

        elif missing_count > 0:

            issues.append({
                "Severity": "Medium",
                "Issue": f"{missing_count} missing values",
                "Column": str(col),
                "Recommendation": "Investigate missing records"
            })

        if series.isna().all() and rows > 0:

            issues.append({
                "Severity": "High",
                "Issue": "Column contains only missing values",
                "Column": str(col),
                "Recommendation": "Check whether this column is useful"
            })

        if series.nunique(dropna=True) <= 1 and missing_count < rows:

            issues.append({
                "Severity": "Low",
                "Issue": "Constant column",
                "Column": str(col),
                "Recommendation": "Review whether this column is necessary"
            })

        # Infinite numeric values
        if pd.api.types.is_numeric_dtype(series):

            infinite_count = int(
                np.isinf(series.dropna()).sum()
            )

            if infinite_count:

                issues.append({
                    "Severity": "High",
                    "Issue": f"{infinite_count} infinite values",
                    "Column": str(col),
                    "Recommendation": "Investigate and correct infinite values"
                })

    # Duplicate rows
    duplicate_count = int(df.duplicated().sum())

    if duplicate_count:

        issues.append({
            "Severity": "Medium",
            "Issue": f"{duplicate_count} duplicate rows",
            "Column": "All",
            "Recommendation": "Review duplicate records"
        })

    return pd.DataFrame(
        issues,
        columns=[
            "Severity",
            "Issue",
            "Column",
            "Recommendation"
        ]
    )
