
"""Deterministic, non-destructive data-quality audit utilities."""

import pandas as pd


def audit_table(df: pd.DataFrame) -> dict:
    """
    Analyze data quality without modifying the original DataFrame.
    Returns dataset-level and column-level quality metrics.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("audit_table expects a pandas DataFrame")

    rows, cols = df.shape

    missing = df.isna().sum()
    non_null = df.notna().sum()
    unique = df.nunique(dropna=True)

    duplicate_rows = int(df.duplicated().sum())

    # --------------------------------
    # Column-level quality report
    # --------------------------------

    column_rows = []

    for col in df.columns:

        series = df[col]

        missing_count = int(missing[col])
        non_null_count = int(non_null[col])
        unique_count = int(unique[col])

        repeated_values = max(
            non_null_count - unique_count, 0
        )

        sample_values = [
            str(value)[:80]
            for value in series.dropna().head(3).tolist()
        ]

        column_rows.append({

            "Column": str(col),

            "Data Type": str(series.dtype),

            "Rows": int(rows),

            "Non-null": non_null_count,

            "Missing": missing_count,

            "Missing %": round(
                missing_count / rows * 100 if rows else 0,
                2
            ),

            "Unique": unique_count,

            "Unique %": round(
                unique_count / non_null_count * 100
                if non_null_count else 0,
                2
            ),

            "Repeated Values": int(repeated_values),

            "Constant Column": bool(
                unique_count <= 1 and non_null_count > 0
            ),

            "Sample Values": " | ".join(sample_values)

        })

    column_report = pd.DataFrame(column_rows)

    # --------------------------------
    # Numeric statistical summary
    # --------------------------------

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if numeric_columns:

        numeric_summary = (
            df[numeric_columns]
            .describe()
            .T
            .reset_index()
            .rename(columns={"index": "Column"})
        )

    else:

        numeric_summary = pd.DataFrame()

    # --------------------------------
    # Quality warning lists
    # --------------------------------

    constant_columns = [

        str(col)
        for col in df.columns
        if df[col].nunique(dropna=True) <= 1

    ]

    all_missing_columns = [

        str(col)
        for col in df.columns
        if df[col].isna().all()

    ]

    high_missing_columns = [

        str(col)
        for col in df.columns
        if rows > 0
        and (df[col].isna().mean() * 100) >= 50

    ]

    possible_id_columns = [

        str(col)
        for col in df.columns
        if (
            rows > 0
            and df[col].notna().sum() > 0
            and (
                df[col].nunique(dropna=True)
                / max(df[col].notna().sum(), 1)
            ) >= 0.95
        )

    ]

    # --------------------------------
    # Final report
    # --------------------------------

    total_cells = rows * cols
    missing_cells = int(missing.sum())

    return {

        "rows": int(rows),

        "columns": int(cols),

        "total_cells": int(total_cells),

        "missing_cells": missing_cells,

        "missing_percent": round(
            missing_cells / total_cells * 100
            if total_cells else 0,
            2
        ),

        "duplicate_rows": duplicate_rows,

        "duplicate_percent": round(
            duplicate_rows / rows * 100
            if rows else 0,
            2
        ),

        "column_report": column_report,

        "numeric_summary": numeric_summary,

        "constant_columns": constant_columns,

        "all_missing_columns": all_missing_columns,

        "high_missing_columns": high_missing_columns,

        "possible_id_columns": possible_id_columns

    }
