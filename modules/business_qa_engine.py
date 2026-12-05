
import re
import pandas as pd


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()


def find_column(question, tables, numeric_only=False):
    """
    Match a question to a column using its actual name.
    Return a result only when the best match is unambiguous.
    """
    q = normalize(question)
    candidates = []

    for table_name, df in tables.items():
        for column in df.columns:

            if numeric_only and not pd.api.types.is_numeric_dtype(
                df[column]
            ):
                continue

            name = normalize(column)

            if not name:
                continue

            if name in q:
                # Prefer the longest matching column name.
                candidates.append(
                    (len(name), table_name, column)
                )

    if not candidates:
        return None

    candidates.sort(reverse=True, key=lambda item: item[0])

    if (
        len(candidates) > 1
        and candidates[0][0] == candidates[1][0]
    ):
        return None

    return candidates[0][1], candidates[0][2]


def find_table(question, tables):
    q = normalize(question)
    matches = []

    for table_name in tables:
        name = normalize(table_name)

        if name and name in q:
            matches.append(table_name)

    if len(matches) == 1:
        return matches[0]

    if len(matches) > 1:
        return None

    if len(tables) == 1:
        return next(iter(tables))

    return None


def get_operation(question):
    q = normalize(question)

    if any(x in q.split() for x in ["average", "avg", "mean"]):
        return "mean"

    if any(x in q.split() for x in ["maximum", "max", "highest", "largest"]):
        return "max"

    if any(x in q.split() for x in ["minimum", "min", "lowest", "smallest"]):
        return "min"

    if any(x in q.split() for x in ["count", "number", "how many"]):
        return "count"

    return "sum"


def find_group_column(question, tables, metric_match=None):
    q = normalize(question)

    # Prefer a column explicitly mentioned in the question.
    candidates = []

    for table_name, df in tables.items():
        for column in df.columns:

            if metric_match == (table_name, column):
                continue

            name = normalize(column)

            if name and name in q:
                candidates.append(
                    (len(name), table_name, column)
                )

    if not candidates:
        return None

    candidates.sort(reverse=True, key=lambda item: item[0])

    if (
        len(candidates) > 1
        and candidates[0][0] == candidates[1][0]
    ):
        return None

    return candidates[0][1], candidates[0][2]


def find_confirmed_relationship(
    table_a,
    table_b,
    relationships
):
    matches = []

    for rel in relationships or []:
        if {
            rel.get("source_table"),
            rel.get("target_table")
        } == {table_a, table_b}:
            matches.append(rel)

    if len(matches) == 1:
        return matches[0]

    return None


def prepare_safe_analysis_data(
    tables,
    metric_match,
    group_match,
    relationships
):
    metric_table, metric_column = metric_match
    group_table, group_column = group_match

    if metric_table == group_table:
        return tables[metric_table].copy(), metric_column, group_column

    rel = find_confirmed_relationship(
        metric_table,
        group_table,
        relationships
    )

    if rel is None:
        raise ValueError(
            "Dono tables ke beech ek unique confirmed relationship "
            "nahi mila. Pehle Relationships section mein connection "
            "confirm karo."
        )

    source = rel["source_table"]
    target = rel["target_table"]
    source_key = rel["source_column"]
    target_key = rel["target_column"]

    if source == metric_table and target == group_table:
        fact_key = source_key
        dimension_key = target_key

    elif target == metric_table and source == group_table:
        fact_key = target_key
        dimension_key = source_key

    else:
        raise ValueError("Relationship mapping invalid hai.")

    fact_df = tables[metric_table]
    dimension_df = tables[group_table]

    if dimension_df[dimension_key].dropna().duplicated().any():
        raise ValueError(
            "Dimension table ka join key unique nahi hai. "
            "Double-counting ka risk hai; analysis rok diya gaya."
        )

    # Only the necessary columns are joined.
    left = fact_df[[fact_key, metric_column]].copy()
    right = dimension_df[[dimension_key, group_column]].copy()

    merged = left.merge(
        right,
        left_on=fact_key,
        right_on=dimension_key,
        how="left",
        validate="many_to_one"
    )

    if len(merged) != len(left):
        raise ValueError(
            "Join ke baad row count badal gaya. Analysis blocked."
        )

    return merged, metric_column, group_column


def calculate_business_answer(
    tables,
    question,
    relationships=None
):
    """
    Deterministic question answering.
    No LLM-generated code or arbitrary SQL is executed.
    """

    if not tables:
        return {
            "supported": False,
            "answer": "Pehle dataset upload karo."
        }

    q = normalize(question)
    relationships = relationships or []
    
    unsupported_intents = [
        "predict",
        "prediction",
        "forecast",
        "forecasting",
        "future",
        "next year",
        "next month",
        "next quarter",
        "tomorrow",
        "will happen",
        "expected revenue"
    ]

    if any(
        intent in q
        for intent in unsupported_intents
    ):
        return {
            "supported": False,
            "answer": (
                "Prediction and forecasting are not supported "
                "by the current Business QA engine. "
                "Use the Forecasting module for these questions."
            )
        }

    table_name = find_table(question, tables)

    # 1. Table structure
    if any(x in q.split() for x in ["structure", "schema", "columns"]):
        lines = []

        for name, df in tables.items():
            lines.append(
                f"{name}: {len(df):,} rows, {len(df.columns)} columns"
            )
            lines.append(
                "Columns: " + ", ".join(map(str, df.columns))
            )

        return {
            "supported": True,
            "answer": "\n".join(lines),
            "result_type": "text"
        }

    # 2. Missing values
    if any(x in q.split() for x in ["missing", "null", "blank"]):

        if table_name is None:
            return {
                "supported": False,
                "answer": "Missing values ke liye table ka naam mention karo."
            }

        df = tables[table_name]
        report = df.isna().sum()
        report = report[report > 0].sort_values(ascending=False)

        if report.empty:
            answer = f"{table_name}: koi missing values nahi mili."
        else:
            answer = (
                f"Table: {table_name}\n"
                f"Total missing cells: {int(report.sum()):,}\n\n"
                f"{report.to_string()}"
            )

        return {
            "supported": True,
            "answer": answer,
            "result_type": "text"
        }

    # 3. Duplicate rows
    if "duplicate" in q:

        if table_name is None:
            return {
                "supported": False,
                "answer": "Duplicate check ke liye table ka naam mention karo."
            }

        count = int(tables[table_name].duplicated().sum())

        return {
            "supported": True,
            "answer": (
                f"Table: {table_name}\n"
                f"Duplicate rows: {count:,}"
            ),
            "result_type": "text"
        }

    # 4. Total rows
    if any(x in q for x in [
        "total rows", "row count", "how many rows", "number of rows"
    ]):

        if table_name is None:
            return {
                "supported": False,
                "answer": "Rows count ke liye table ka naam mention karo."
            }

        return {
            "supported": True,
            "answer": (
                f"Table: {table_name}\n"
                f"Total rows: {len(tables[table_name]):,}"
            ),
            "result_type": "text"
        }

    # 5. Metric and group column detection
    metric_match = find_column(
        question,
        tables,
        numeric_only=True
    )

    group_match = find_group_column(
        question,
        tables,
        metric_match
    )

    operation = get_operation(question)

    # 6. Grouped aggregation
    if group_match:

        group_table, group_column = group_match

        if metric_match:
            try:
                df, metric_column, group_column = (
                    prepare_safe_analysis_data(
                        tables,
                        metric_match,
                        group_match,
                        relationships
                    )
                )

                numeric_values = pd.to_numeric(
                    df[metric_column],
                    errors="coerce"
                )

                working = df[[group_column]].copy()
                working["_metric"] = numeric_values

                if operation == "count":
                    result = (
                        working.groupby(
                            group_column,
                            dropna=False
                        )["_metric"]
                        .count()
                    )
                else:
                    result = (
                        working.groupby(
                            group_column,
                            dropna=False
                        )["_metric"]
                        .agg(operation)
                    )

                result = (
                    result.sort_values(ascending=False)
                    .head(10)
                    .reset_index()
                )

                result = result.rename(
                    columns={"_metric": f"{operation}_{metric_column}"}
                )

                return {
                    "supported": True,
                    "answer": (
                        f"Metric: {metric_column}\n"
                        f"Group: {group_column}\n"
                        f"Operation: {operation}\n"
                        f"Top results:\n\n"
                        f"{result.to_string(index=False)}"
                    ),
                    "result_type": "table",
                    "data": result
                }

            except Exception as exc:
                return {
                    "supported": False,
                    "answer": f"Safe analysis nahi ho paya: {exc}"
                }

        # No numeric metric: count records by category.
        df = tables[group_table]

        result = (
            df[group_column]
            .value_counts(dropna=False)
            .head(10)
            .rename_axis(group_column)
            .reset_index(name="record_count")
        )

        return {
            "supported": True,
            "answer": (
                f"Table: {group_table}\n"
                f"Record count by {group_column}:\n\n"
                f"{result.to_string(index=False)}"
            ),
            "result_type": "table",
            "data": result
        }

    # 7. Single numeric metric
    if metric_match:

        metric_table, metric_column = metric_match

        values = pd.to_numeric(
            tables[metric_table][metric_column],
            errors="coerce"
        ).dropna()

        if values.empty:
            return {
                "supported": False,
                "answer": f"{metric_column} mein valid numeric data nahi hai."
            }

        if operation == "mean":
            value = values.mean()
        elif operation == "max":
            value = values.max()
        elif operation == "min":
            value = values.min()
        elif operation == "count":
            value = values.count()
        else:
            value = values.sum()

        return {
            "supported": True,
            "answer": (
                f"Table: {metric_table}\n"
                f"Column: {metric_column}\n"
                f"Operation: {operation}\n"
                f"Result: {value:,.2f}\n"
                f"Valid numeric records: {len(values):,}"
            ),
            "result_type": "text"
        }

    return {
        "supported": False,
        "answer": (
            "Is question ke liye reliable calculation identify nahi hui.\n\n"
            "Try these examples:\n"
            "- What is the total revenue?\n"
            "- What is the average price?\n"
            "- Show sales by category.\n"
            "- Which category has the highest revenue?\n"
            "- How many rows are in Orders?\n"
            "- Show missing values in Customers."
        )
    }
