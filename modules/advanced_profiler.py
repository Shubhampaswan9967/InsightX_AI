
import pandas as pd
import numpy as np


def _safe_value(value):
    """Convert pandas/numpy values into display-safe values."""

    if pd.isna(value):
        return None

    if isinstance(value, (np.integer,)):
        return int(value)

    if isinstance(value, (np.floating,)):
        return float(value)

    return str(value)[:100]


def _detect_date_columns(df):
    """Identify likely date columns without modifying source data."""

    detected = []

    for col in df.columns:

        series = df[col]

        if pd.api.types.is_datetime64_any_dtype(series):
            detected.append(col)
            continue

        if not (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        ):
            continue

        name = str(col).lower()

        date_name_hint = any(
            word in name
            for word in [
                "date", "time", "timestamp",
                "created_at", "updated_at"
            ]
        )

        non_null = series.dropna()

        if non_null.empty:
            continue

        # Avoid interpreting purely numeric identifiers as dates.
        if pd.api.types.is_numeric_dtype(non_null):
            continue

        if not date_name_hint:

            numeric_like = non_null.astype(str).str.fullmatch(
                r"\d+(\.\d+)?"
            ).mean()

            if numeric_like >= 0.90:
                continue

        parsed = pd.to_datetime(
            non_null,
            errors="coerce"
        )

        parse_ratio = parsed.notna().mean()

        if parse_ratio >= 0.80:
            detected.append(col)

    return detected


def _count_iqr_outliers(series):

    values = pd.to_numeric(
        series,
        errors="coerce"
    ).dropna()

    if len(values) < 4:
        return 0

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)

    iqr = q3 - q1

    if iqr == 0:
        return 0

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    return int(
        ((values < lower) | (values > upper)).sum()
    )


def _calculate_quality_score(
    missing_pct,
    duplicate_pct,
    all_missing_pct,
    constant_pct,
    infinite_pct
):
    """
    Deterministic quality score from 0 to 100.

    Missing values: 35% weight
    Duplicate rows: 25% weight
    Empty columns: 15% weight
    Constant columns: 10% weight
    Infinite values: 15% weight
    """

    penalties = {

        "missing": min(missing_pct, 100) * 0.35,

        "duplicates": min(duplicate_pct, 100) * 0.25,

        "empty_columns": min(all_missing_pct, 100) * 0.15,

        "constant_columns": min(constant_pct, 100) * 0.10,

        "infinite_values": min(infinite_pct, 100) * 0.15

    }

    score = max(
        0,
        min(100, 100 - sum(penalties.values()))
    )

    if score >= 90:
        grade = "Excellent"
    elif score >= 75:
        grade = "Good"
    elif score >= 60:
        grade = "Fair"
    else:
        grade = "Poor"

    return {
        "score": round(score, 2),
        "grade": grade,
        "penalties": {
            key: round(value, 2)
            for key, value in penalties.items()
        }
    }


def build_advanced_profile(df, table_name="Dataset"):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame")

    rows, cols = df.shape

    total_cells = rows * cols

    missing_count = int(
        df.isna().sum().sum()
    )

    missing_pct = (
        missing_count / total_cells * 100
        if total_cells else 0
    )

    duplicate_count = int(
        df.duplicated().sum()
    )

    duplicate_pct = (
        duplicate_count / rows * 100
        if rows else 0
    )

    # -----------------------------------
    # COLUMN TYPES
    # -----------------------------------

    numeric_columns = df.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool", "string"]
    ).columns.tolist()

    datetime_columns = _detect_date_columns(df)

    # -----------------------------------
    # COLUMN PROFILING
    # -----------------------------------

    column_records = []

    constant_count = 0
    empty_column_count = 0

    for col in df.columns:

        series = df[col]

        non_null = int(series.notna().sum())
        missing = int(series.isna().sum())
        unique = int(series.nunique(dropna=True))

        unique_pct = (
            unique / non_null * 100
            if non_null else 0
        )

        missing_column_pct = (
            missing / rows * 100
            if rows else 0
        )

        is_constant = (
            unique <= 1 and non_null > 0
        )

        is_empty = (
            non_null == 0 and rows > 0
        )

        if is_constant:
            constant_count += 1

        if is_empty:
            empty_column_count += 1

        if unique_pct >= 95 and non_null >= 10:
            cardinality = "High"
        elif unique_pct >= 40:
            cardinality = "Medium"
        else:
            cardinality = "Low"

        samples = [
            _safe_value(value)
            for value in series.dropna().head(3).tolist()
        ]

        top_value = None
        top_frequency = 0

        modes = series.mode(dropna=True)

        if not modes.empty:

            top_value = _safe_value(modes.iloc[0])

            top_frequency = int(
                (series == modes.iloc[0]).sum()
            )

        min_value = None
        max_value = None
        mean_value = None
        median_value = None
        std_value = None
        outlier_count = 0

        if col in numeric_columns:

            numeric = pd.to_numeric(
                series,
                errors="coerce"
            )

            if numeric.notna().any():

                min_value = _safe_value(numeric.min())
                max_value = _safe_value(numeric.max())
                mean_value = _safe_value(numeric.mean())
                median_value = _safe_value(numeric.median())
                std_value = _safe_value(numeric.std())

                outlier_count = _count_iqr_outliers(
                    numeric
                )

        column_records.append({

            "Column": str(col),

            "Data Type": str(series.dtype),

            "Non-Null": non_null,

            "Missing": missing,

            "Missing %": round(missing_column_pct, 2),

            "Unique": unique,

            "Unique %": round(unique_pct, 2),

            "Cardinality": cardinality,

            "Constant": is_constant,

            "All Missing": is_empty,

            "Possible ID": bool(
                unique_pct >= 95 and non_null >= 10
            ),

            "Potential Date": col in datetime_columns,

            "Top Value": top_value,

            "Top Value Frequency": top_frequency,

            "Min": min_value,

            "Max": max_value,

            "Mean": mean_value,

            "Median": median_value,

            "Std": std_value,

            "IQR Outliers": outlier_count,

            "Sample Values": " | ".join(
                str(value) for value in samples
            )

        })

    column_profile = pd.DataFrame(column_records)

    # -----------------------------------
    # NUMERIC SUMMARY
    # -----------------------------------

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

    # -----------------------------------
    # CATEGORICAL SUMMARY
    # -----------------------------------

    categorical_records = []

    for col in categorical_columns:

        series = df[col].dropna()

        if series.empty:
            continue

        counts = series.astype(str).value_counts()

        for value, count in counts.head(10).items():

            categorical_records.append({

                "Column": str(col),

                "Value": str(value)[:100],

                "Count": int(count),

                "Percentage": round(
                    count / len(series) * 100,
                    2
                )

            })

    categorical_summary = pd.DataFrame(
        categorical_records,
        columns=[
            "Column",
            "Value",
            "Count",
            "Percentage"
        ]
    )

    # -----------------------------------
    # DATE SUMMARY
    # -----------------------------------

    date_records = []

    for col in datetime_columns:

        parsed = pd.to_datetime(
            df[col],
            errors="coerce"
        ).dropna()

        if parsed.empty:
            continue

        date_records.append({

            "Column": str(col),

            "Valid Dates": int(len(parsed)),

            "Invalid / Missing": int(rows - len(parsed)),

            "Earliest Date": str(parsed.min()),

            "Latest Date": str(parsed.max())

        })

    date_summary = pd.DataFrame(
        date_records,
        columns=[
            "Column",
            "Valid Dates",
            "Invalid / Missing",
            "Earliest Date",
            "Latest Date"
        ]
    )

    # -----------------------------------
    # INFINITE VALUES
    # -----------------------------------

    infinite_count = 0

    for col in numeric_columns:

        numeric = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        infinite_count += int(
            np.isinf(numeric.dropna()).sum()
        )

    infinite_pct = (
        infinite_count / total_cells * 100
        if total_cells else 0
    )

    all_missing_pct = (
        empty_column_count / cols * 100
        if cols else 0
    )

    constant_pct = (
        constant_count / cols * 100
        if cols else 0
    )

    # -----------------------------------
    # QUALITY SCORE
    # -----------------------------------

    quality = _calculate_quality_score(

        missing_pct=missing_pct,

        duplicate_pct=duplicate_pct,

        all_missing_pct=all_missing_pct,

        constant_pct=constant_pct,

        infinite_pct=infinite_pct

    )

    # -----------------------------------
    # RECOMMENDATIONS
    # -----------------------------------

    recommendations = []

    if missing_count:

        recommendations.append(
            f"Investigate {missing_count} missing cells."
        )

    if duplicate_count:

        recommendations.append(
            f"Review {duplicate_count} duplicate rows."
        )

    if empty_column_count:

        recommendations.append(
            f"Review {empty_column_count} completely empty columns."
        )

    if constant_count:

        recommendations.append(
            f"Review {constant_count} constant columns."
        )

    if infinite_count:

        recommendations.append(
            f"Investigate {infinite_count} infinite numeric values."
        )
        
        
    if (
        not column_profile.empty
        and "Missing %" in column_profile.columns
    ):

        high_missing = column_profile[
            column_profile["Missing %"] >= 50
        ]

        if not high_missing.empty:

            recommendations.append(
                "Some columns have 50% or more missing values."
            )
    # high_missing = column_profile[
    #     column_profile["Missing %"] >= 50
    # ]

    # if not high_missing.empty:

    #     recommendations.append(
    #         "Some columns have 50% or more missing values."
    #     )

    if not recommendations:

        recommendations.append(
            "No major issues detected by the current profiling rules."
        )

    # -----------------------------------
    # FINAL PROFILE
    # -----------------------------------

    return {

        "table_name": table_name,

        "rows": int(rows),

        "columns": int(cols),

        "total_cells": int(total_cells),

        "memory_mb": round(
            df.memory_usage(deep=True).sum() / (1024 ** 2),
            3
        ),

        "missing_count": missing_count,

        "missing_pct": round(missing_pct, 2),

        "duplicate_count": duplicate_count,

        "duplicate_pct": round(duplicate_pct, 2),

        "numeric_columns": numeric_columns,

        "categorical_columns": categorical_columns,

        "datetime_columns": datetime_columns,

        "column_profile": column_profile,

        "numeric_summary": numeric_summary,

        "categorical_summary": categorical_summary,

        "date_summary": date_summary,

        "quality_score": quality,

        "recommendations": recommendations

    }
