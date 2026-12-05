
import re
import pandas as pd


def normalize_text(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()


def tokens(value):
    return set(normalize_text(value).split())


def find_best_column(question, tables, numeric_only=False,
                     categorical_only=False, exclude=None):

    exclude = exclude or set()
    q_tokens = tokens(question)

    candidates = []

    for table_name, df in tables.items():

        for column in df.columns:

            if (table_name, column) in exclude:
                continue

            if numeric_only and not pd.api.types.is_numeric_dtype(df[column]):
                continue

            if categorical_only and (
                pd.api.types.is_numeric_dtype(df[column])
                or pd.api.types.is_datetime64_any_dtype(df[column])
            ):
                continue

            c_tokens = tokens(column)

            if not c_tokens:
                continue

            overlap = len(q_tokens & c_tokens)
            score = overlap / len(c_tokens)

            if c_tokens.issubset(q_tokens):
                score += 2

            if score > 0:
                candidates.append(
                    (score, table_name, column)
                )

    if not candidates:
        return None

    candidates.sort(reverse=True, key=lambda x: x[0])

    # Ambiguous matches ko guess nahi karenge.
    if len(candidates) > 1:
        if candidates[0][0] == candidates[1][0]:
            return None

    return candidates[0][1], candidates[0][2]


def select_table(question, tables, preferred_table=None):

    if preferred_table in tables:
        return preferred_table

    q = normalize_text(question)

    matches = []

    for table_name in tables:
        normalized_name = normalize_text(table_name)

        if normalized_name and normalized_name in q:
            matches.append(table_name)

    if len(matches) == 1:
        return matches[0]

    if len(matches) > 1:
        return None

    return None


def find_relationship(table_a, table_b, relationships):

    matches = []

    for rel in relationships or []:

        source = rel.get("source_table")
        target = rel.get("target_table")

        if {source, target} == {table_a, table_b}:
            matches.append(rel)

    if len(matches) == 1:
        return matches[0]

    return None


def prepare_analysis_data(
    tables,
    metric_table,
    metric_column,
    group_table,
    group_column,
    relationships
):

    metric_df = tables[metric_table].copy()

    if metric_table == group_table:
        return metric_df, metric_column, group_column

    relationship = find_relationship(
        metric_table,
        group_table,
        relationships
    )

    if relationship is None:
        raise ValueError(
            "In dono tables ke beech ek unique confirmed "
            "relationship available nahi hai."
        )

    source_table = relationship["source_table"]
    target_table = relationship["target_table"]
    source_column = relationship["source_column"]
    target_column = relationship["target_column"]

    source_df = tables[source_table]
    target_df = tables[target_table]

    # Fact-to-dimension many-to-one direction validate karo.
    if source_table == metric_table and target_table == group_table:

        fact_key = source_column
        dimension_key = target_column

    elif target_table == metric_table and source_table == group_table:

        fact_key = target_column
        dimension_key = source_column

    else:
        raise ValueError("Relationship mapping invalid hai.")

    dimension_df = tables[group_table]

    if not dimension_df[dimension_key].dropna().is_unique:
        raise ValueError(
            "Group-by table ka relationship key unique nahi hai. "
            "Safe join possible nahi hai."
        )

    # Sirf required columns join karo.
    left = metric_df[[fact_key, metric_column]].copy()

    right = dimension_df[[dimension_key, group_column]].copy()

    merged = left.merge(
        right,
        left_on=fact_key,
        right_on=dimension_key,
        how="left",
        validate="many_to_one"
    )

    return merged, metric_column, group_column


def analyze_business_question(
    tables,
    question,
    relationships=None
):

    if not tables:
        return {
            "supported": False,
            "answer": "Pehle data upload karo."
        }

    q = normalize_text(question)

    # Explicit table name detect karo.
    preferred_table = select_table(question, tables)

    # Missing values
    if any(word in q for word in ["missing", "null", "blank"]):

        table_name = preferred_table

        if table_name is None:
            if len(tables) == 1:
                table_name = list(tables.keys())[0]
            else:
                return {
                    "supported": False,
                    "answer": (
                        "Missing values check karne ke liye "
                        "table ka naam mention karo."
                    )
                }

        df = tables[table_name]

        report = df.isna().sum()
        report = report[report > 0].sort_values(ascending=False)

        if report.empty:
            answer = f"{table_name}: koi missing value nahi mili."
        else:
            answer = (
                f"Table: {table_name}\n\n"
                + report.to_string()
                + f"\n\nTotal missing cells: {int(report.sum())}"
            )

        return {"supported": True, "answer": answer}

    # Duplicate rows
    if "duplicate" in q:

        table_name = preferred_table

        if table_name is None and len(tables) == 1:
            table_name = list(tables.keys())[0]

        if table_name is None:
            return {
                "supported": False,
                "answer": "Duplicate check ke liye table ka naam batao."
            }

        count = int(tables[table_name].duplicated().sum())

        return {
            "supported": True,
            "answer": (
                f"Table: {table_name}\n"
                f"Duplicate rows: {count:,}"
            )
        }

    # Row count
    if any(word in q for word in ["row count", "total rows", "how many rows"]):

        if preferred_table is None:
            if len(tables) == 1:
                preferred_table = list(tables.keys())[0]
            else:
                return {
                    "supported": False,
                    "answer": "Rows count ke liye table ka naam mention karo."
                }

        return {
            "supported": True,
            "answer": (
                f"Table: {preferred_table}\n"
                f"Total rows: {len(tables[preferred_table]):,}"
            )
        }

    # Numeric metric column
    metric_match = find_best_column(
        question,
        tables,
        numeric_only=True
    )

    # Group column
    group_match = find_best_column(
        question,
        tables,
        categorical_only=True
    )

    # Metric aliases for common business questions
    aliases = {
        "revenue": ["revenue", "sales", "line revenue", "total amount"],
        "sales": ["sales", "revenue", "line revenue", "total amount"],
        "profit": ["profit", "net profit", "gross profit"],
        "quantity": ["quantity", "qty", "units"],
        "discount": ["discount", "discount amount"],
        "amount": ["amount", "price", "total amount"]
    }


    
    if metric_match is None:

        alias_candidates = []

        for keyword, possible_names in aliases.items():

            if keyword in q:

                for table_name, df in tables.items():

                    for column in df.select_dtypes(
                        include="number"
                    ).columns:

                        column_name = normalize_text(column)

                        if any(
                            normalize_text(name) in column_name
                            or column_name in normalize_text(name)
                            for name in possible_names
                        ):
                            alias_candidates.append(
                                (table_name, column)
                            )

        alias_candidates = list(set(alias_candidates))

        if len(alias_candidates) == 1:
            metric_match = alias_candidates[0]

    # if metric_match is None:

    #     for keyword, possible_names in aliases.items():

    #         if keyword in q:

    #             for table_name, df in tables.items():

    #                 for column in df.select_dtypes(include="number").columns:

    #                     column_name = normalize_text(column)

    #                     if any(
    #                         normalize_text(name) in column_name
    #                         or column_name in normalize_text(name)
    #                         for name in possible_names
    #                     ):
    #                         metric_match = (table_name, column)
    #                         break

    #                 if metric_match:
    #                     break

    #         if metric_match:
    #             break

    # Table selection from metric column
    if metric_match:
        metric_table, metric_column = metric_match
    else:
        metric_table = preferred_table
        metric_column = None

    # Identify requested operation
    if any(word in q for word in ["average", "avg", "mean"]):
        operation = "mean"
    elif any(word in q for word in ["highest", "maximum", "max"]):
        operation = "max"
    elif any(word in q for word in ["lowest", "minimum", "min"]):
        operation = "min"
    elif any(word in q for word in ["count", "how many"]):
        operation = "count"
    else:
        operation = "sum"

    # If question asks top/highest category, group by category.
    wants_grouping = any(
        word in q for word in [
            "by", "per", "each", "category",
            "location", "segment", "top", "highest",
            "which"
        ]
    )
    
    
    if wants_grouping and any(
        word in q for word in ["top", "highest", "which"]
    ):
        operation = "sum"

    if wants_grouping and group_match:

        group_table, group_column = group_match

        if metric_match is None:

            # Count rows by category.
            df = tables[group_table]

            result = (
                df[group_column]
                .value_counts(dropna=False)
                .head(10)
                .rename_axis(group_column)
                .reset_index(name="row_count")
            )

            return {
                "supported": True,
                "answer": (
                    f"Table: {group_table}\n"
                    f"Records grouped by {group_column}\n\n"
                    f"{result.to_string(index=False)}"
                )
            }

        try:

            df, metric_column, group_column = prepare_analysis_data(
                tables,
                metric_table,
                metric_column,
                group_table,
                group_column,
                relationships or []
            )

            grouped = (
                df.groupby(group_column, dropna=False)[metric_column]
                .agg(operation)
                .reset_index()
            )

            grouped = grouped.sort_values(
                metric_column,
                ascending=False
            ).head(10)

            return {
                "supported": True,
                "answer": (
                    f"Metric table: {metric_table}\n"
                    f"Group table: {group_table}\n"
                    f"Metric: {metric_column}\n"
                    f"Operation: {operation}\n\n"
                    f"{grouped.to_string(index=False)}"
                )
            }

        except Exception as e:

            return {
                "supported": False,
                "answer": f"Safe analysis nahi ho paya: {str(e)}"
            }

    # Single-table numeric aggregation
    if metric_match:

        table_name, column = metric_match
        series = pd.to_numeric(
            tables[table_name][column],
            errors="coerce"
        ).dropna()

        if series.empty:
            return {
                "supported": False,
                "answer": f"{column} mein valid numeric values nahi hain."
            }

        if operation == "mean":
            value = series.mean()
        elif operation == "max":
            value = series.max()
        elif operation == "min":
            value = series.min()
        elif operation == "count":
            value = series.count()
        else:
            value = series.sum()

        return {
            "supported": True,
            "answer": (
                f"Table: {table_name}\n"
                f"Column: {column}\n"
                f"Operation: {operation}\n"
                f"Result: {value:,.2f}\n"
                f"Valid numeric records: {len(series):,}"
            )
        }

    # Table structure fallback
    if any(word in q for word in ["table", "column", "schema", "structure"]):

        lines = []

        for table_name, df in tables.items():

            lines.append(
                f"{table_name}: {len(df):,} rows, "
                f"{len(df.columns)} columns"
            )

            lines.append(
                ", ".join(map(str, df.columns))
            )

        return {
            "supported": True,
            "answer": "\n\n".join(lines)
        }

    return {
        "supported": False,
        "answer": (
            "Is question ke liye supported calculation identify nahi hui.\n\n"
            "Try karo:\n"
            "- What is the total revenue?\n"
            "- What is the average purchase amount?\n"
            "- Which category has the highest sales?\n"
            "- Show top 5 locations.\n"
            "- How many missing values are present?\n"
            "- Which table has the most rows?\n\n"
            "Column aur table ka exact naam mention karna helpful rahega."
        )
    }
