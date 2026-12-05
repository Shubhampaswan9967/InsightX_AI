
import re
import pandas as pd


def _normalise_name(name):
    """Normalise a column name for matching."""
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def _normalise_values(series):
    """Convert values to comparable strings without changing source data."""
    values = series.dropna().astype("string").str.strip()
    values = values[values.ne("")]
    return values


def _name_similarity(left, right):
    a = _normalise_name(left)
    b = _normalise_name(right)

    if not a or not b:
        return False

    if a == b:
        return True

    # e.g. customer_id and customerid
    return a.rstrip("s") == b.rstrip("s")


def profile_keys(tables):
    """
    Profile each table's columns for potential keys.
    Uniqueness is calculated on non-null, non-blank values.
    """
    profiles = []

    for table_name, df in tables.items():
        for column in df.columns:
            values = _normalise_values(df[column])
            non_null_count = len(values)
            unique_count = int(values.nunique())
            duplicate_count = max(non_null_count - unique_count, 0)

            profiles.append({
                "table": table_name,
                "column": str(column),
                "dtype": str(df[column].dtype),
                "rows": len(df),
                "non_null_values": non_null_count,
                "unique_values": unique_count,
                "null_or_blank_values": int(len(df) - non_null_count),
                "duplicate_values": duplicate_count,
                "is_unique": bool(
                    non_null_count > 0 and values.is_unique
                ),
                "unique_percentage": round(
                    unique_count / non_null_count * 100, 2
                ) if non_null_count else 0.0
            })

    return pd.DataFrame(profiles)


def detect_relationship_candidates(
    tables,
    minimum_match_percentage=50.0,
    minimum_overlap_values=2
):
    """
    Suggest possible child -> parent relationships.

    A candidate is suggested when:
    - Column names are similar.
    - The potential parent column is unique.
    - There is sufficient value overlap.

    This is a suggestion engine, not proof of a business relationship.
    """
    candidates = []

    table_names = list(tables.keys())

    for child_table in table_names:
        child_df = tables[child_table]

        for parent_table in table_names:
            if child_table == parent_table:
                continue

            parent_df = tables[parent_table]

            for child_column in child_df.columns:
                child_values = _normalise_values(
                    child_df[child_column]
                )

                if child_values.empty:
                    continue

                for parent_column in parent_df.columns:
                    if not _name_similarity(
                        child_column, parent_column
                    ):
                        continue

                    parent_values = _normalise_values(
                        parent_df[parent_column]
                    )

                    if parent_values.empty:
                        continue

                    # Parent must be unique to serve as a candidate key.
                    if not parent_values.is_unique:
                        continue

                    child_set = set(child_values.tolist())
                    parent_set = set(parent_values.tolist())

                    overlap = child_set.intersection(parent_set)

                    if len(overlap) < minimum_overlap_values:
                        continue

                    matched_rows = int(
                        child_values.isin(parent_set).sum()
                    )

                    match_percentage = (
                        matched_rows / len(child_values) * 100
                    )

                    if match_percentage < minimum_match_percentage:
                        continue

                    child_unique = child_values.is_unique

                    if child_unique:
                        cardinality = "One-to-One"
                    else:
                        cardinality = "Many-to-One"

                    unmatched_rows = int(
                        (~child_values.isin(parent_set)).sum()
                    )

                    candidates.append({
                        "source_table": child_table,
                        "source_column": str(child_column),
                        "target_table": parent_table,
                        "target_column": str(parent_column),
                        "match_percentage": round(
                            match_percentage, 2
                        ),
                        "overlap_distinct_values": len(overlap),
                        "unmatched_source_rows": unmatched_rows,
                        "source_null_or_blank": int(
                            len(child_df) - len(child_values)
                        ),
                        "target_null_or_blank": int(
                            len(parent_df) - len(parent_values)
                        ),
                        "source_key_unique": bool(child_unique),
                        "target_key_unique": True,
                        "relationship_type": cardinality
                    })

    # Remove duplicate suggestions caused by repeated scans.
    unique_candidates = []
    seen = set()

    for item in candidates:
        key = (
            item["source_table"],
            item["source_column"],
            item["target_table"],
            item["target_column"]
        )

        if key not in seen:
            seen.add(key)
            unique_candidates.append(item)

    return unique_candidates


def validate_join(
    left_df,
    right_df,
    left_key,
    right_key,
    join_type="left",
    max_output_rows=None
):
    """
    Validate a proposed merge and estimate possible row expansion.
    Does not modify either input DataFrame.
    """
    allowed_joins = {"inner", "left", "right", "outer"}

    if join_type not in allowed_joins:
        raise ValueError(
            f"Unsupported join type: {join_type}"
        )

    if left_key not in left_df.columns:
        raise ValueError(f"Left key '{left_key}' not found.")

    if right_key not in right_df.columns:
        raise ValueError(f"Right key '{right_key}' not found.")

    left_values = _normalise_values(left_df[left_key])
    right_values = _normalise_values(right_df[right_key])

    if left_values.empty or right_values.empty:
        raise ValueError(
            "Join key has no usable non-null values."
        )

    left_set = set(left_values.tolist())
    right_set = set(right_values.tolist())

    overlapping_values = left_set.intersection(right_set)

    left_unmatched = int(
        (~left_values.isin(right_set)).sum()
    )
    right_unmatched = int(
        (~right_values.isin(left_set)).sum()
    )

    left_duplicate_rows = int(
        left_values.duplicated(keep=False).sum()
    )
    right_duplicate_rows = int(
        right_values.duplicated(keep=False).sum()
    )

    left_unique = left_values.is_unique
    right_unique = right_values.is_unique

    if left_unique and right_unique:
        cardinality = "One-to-One"
    elif left_unique and not right_unique:
        cardinality = "One-to-many"
    elif not left_unique and right_unique:
        cardinality = "Many-to-One"
    else:
        cardinality = "Many-to-Many"

    # Estimate merge rows from key frequencies.
    left_counts = left_values.value_counts()
    right_counts = right_values.value_counts()

    common_keys = set(left_counts.index).intersection(
        set(right_counts.index)
    )

    matched_rows_estimate = sum(
        int(left_counts[key]) * int(right_counts[key])
        for key in common_keys
    )

    if join_type == "inner":
        estimated_rows = matched_rows_estimate
    elif join_type == "left":
        estimated_rows = (
            matched_rows_estimate + left_unmatched
        )
    elif join_type == "right":
        estimated_rows = (
            matched_rows_estimate + right_unmatched
        )
    else:
        estimated_rows = (
            matched_rows_estimate
            + left_unmatched
            + right_unmatched
        )

    if max_output_rows is None:
        max_output_rows = max(
            1_000_000,
            max(len(left_df), len(right_df)) * 5
        )

    return {
        "join_type": join_type,
        "cardinality": cardinality,
        "left_rows": len(left_df),
        "right_rows": len(right_df),
        "overlapping_distinct_keys": len(overlapping_values),
        "left_unmatched_rows": left_unmatched,
        "right_unmatched_rows": right_unmatched,
        "left_duplicate_key_rows": left_duplicate_rows,
        "right_duplicate_key_rows": right_duplicate_rows,
        "estimated_output_rows": int(estimated_rows),
        "max_output_rows": int(max_output_rows),
        "safe_to_proceed": bool(
            estimated_rows <= max_output_rows
        )
    }


def perform_safe_join(
    left_df,
    right_df,
    left_key,
    right_key,
    join_type="left",
    suffixes=("_left", "_right"),
    max_output_rows=None
):
    """
    Perform a validated pandas merge.
    Original DataFrames are not modified.
    """
    report = validate_join(
        left_df=left_df,
        right_df=right_df,
        left_key=left_key,
        right_key=right_key,
        join_type=join_type,
        max_output_rows=max_output_rows
    )

    if not report["safe_to_proceed"]:
        raise ValueError(
            "Join blocked: estimated output "
            f"{report['estimated_output_rows']:,} rows exceeds "
            f"the configured limit of "
            f"{report['max_output_rows']:,} rows. "
            "Review duplicate keys before proceeding."
        )

    result = left_df.merge(
        right_df,
        how=join_type,
        left_on=left_key,
        right_on=right_key,
        suffixes=suffixes,
        indicator=True,
        sort=False
    )

    # Add an audit column showing how each row matched.
    result["_join_status"] = result["_merge"].map({
        "both": "Matched",
        "left_only": "Left Only",
        "right_only": "Right Only"
    })

    result = result.drop(columns=["_merge"])

    return result, report
