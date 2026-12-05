
import pandas as pd


def detect_relationships(tables):

    relationships = []

    for source_table, source_df in tables.items():

        for target_table, target_df in tables.items():

            if source_table == target_table:
                continue

            for source_col in source_df.columns:

                for target_col in target_df.columns:

                    # Column names should match
                    if source_col.lower() != target_col.lower():
                        continue

                    source_values = source_df[source_col].dropna()
                    target_values = target_df[target_col].dropna()

                    # Target column should be unique
                    if not target_values.is_unique:
                        continue

                    if len(target_values) == 0 or len(source_values) == 0:
                        continue

                    # Check how many source values exist in target
                    target_set = set(target_values)

                    matching_values = source_values.isin(
                        target_set
                    ).sum()

                    match_percentage = (
                        matching_values / len(source_values)
                    ) * 100

                    if match_percentage >= 80:

                        relationships.append({
                            "source_table": source_table,
                            "source_column": source_col,
                            "target_table": target_table,
                            "target_column": target_col,
                            "match_percentage": round(
                                match_percentage, 2
                            ),
                            "relationship_type": "Many-to-One"
                        })

    return relationships
