
import pandas as pd
import numpy as np


def clean_table(
    df,
    remove_duplicates=True,
    trim_whitespace=True,
    blank_to_na=True,
    missing_strategy="keep"
):
    """
    Safe multi-table cleaning engine.

    Supported missing strategies:
    keep
    median_mode
    mean_mode
    zero_unknown
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    original = df.copy(deep=True)
    cleaned = df.copy(deep=True)

    rows_before = len(cleaned)
    missing_before = int(cleaned.isna().sum().sum())

    whitespace_changes = 0

    # 1. Trim whitespace
    if trim_whitespace:

        for col in cleaned.select_dtypes(
            include=["object", "string"]
        ).columns:

            before = cleaned[col].copy()

            cleaned[col] = cleaned[col].map(
                lambda value: value.strip()
                if isinstance(value, str)
                else value
            )

            whitespace_changes += int(
                (before != cleaned[col]).sum()
            )

    # 2. Convert blank strings to NaN
    if blank_to_na:

        text_columns = cleaned.select_dtypes(
            include=["object", "string"]
        ).columns

        for col in text_columns:

            cleaned[col] = cleaned[col].replace(
                r"^\s*$",
                np.nan,
                regex=True
            )

    # 3. Remove duplicate rows
    duplicates_removed = 0

    if remove_duplicates:

        duplicates_removed = int(
            cleaned.duplicated().sum()
        )

        cleaned = cleaned.drop_duplicates()

    # 4. Missing value handling
    missing_filled = 0
    missing_changes = {}

    if missing_strategy != "keep":

        for col in cleaned.columns:

            missing_count = int(
                cleaned[col].isna().sum()
            )

            if missing_count == 0:
                continue

            fill_value = None

            if pd.api.types.is_numeric_dtype(cleaned[col]):

                if missing_strategy == "median_mode":

                    fill_value = cleaned[col].median()

                elif missing_strategy == "mean_mode":

                    fill_value = cleaned[col].mean()

                elif missing_strategy == "zero_unknown":

                    fill_value = 0

            else:

                if missing_strategy in (
                    "median_mode",
                    "mean_mode"
                ):

                    modes = cleaned[col].mode(
                        dropna=True
                    )

                    if not modes.empty:
                        fill_value = modes.iloc[0]

                elif missing_strategy == "zero_unknown":

                    fill_value = "Unknown"

            if pd.notna(fill_value):

                cleaned[col] = cleaned[col].fillna(
                    fill_value
                )

                missing_changes[str(col)] = missing_count

                missing_filled += missing_count

    # 5. Final summary
    missing_after = int(
        cleaned.isna().sum().sum()
    )

    summary = {

        "Rows Before": int(rows_before),

        "Rows After": int(len(cleaned)),

        "Duplicates Removed": int(duplicates_removed),

        "Missing Values": int(missing_filled),

        "Missing Before": int(missing_before),

        "Missing After": int(missing_after),

        "Whitespace Changes": int(whitespace_changes),

        "Missing Strategy": missing_strategy,

        "Missing Changes By Column": missing_changes

    }

    return cleaned, summary
