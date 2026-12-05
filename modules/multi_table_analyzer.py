
import pandas as pd


def analyze_tables(tables):

    overview = []
    details = {}

    for table_name, df in tables.items():

        # Basic table information
        total_rows = len(df)
        total_columns = len(df.columns)

        missing_values = int(df.isnull().sum().sum())
        duplicate_rows = int(df.duplicated().sum())

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        categorical_columns = df.select_dtypes(
            include=["object", "string", "category"]
        ).columns.tolist()

        overview.append({
            "Table Name": table_name,
            "Total Rows": total_rows,
            "Total Columns": total_columns,
            "Missing Values": missing_values,
            "Duplicate Rows": duplicate_rows,
            "Numeric Columns": len(numeric_columns),
            "Categorical Columns": len(categorical_columns)
        })

        # Column-level information
        column_profile = pd.DataFrame({
            "Column Name": df.columns,
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isnull().sum().values,
            "Unique Values": df.nunique().values
        })

        # Numeric statistical summary
        if numeric_columns:

            numeric_summary = (
                df[numeric_columns]
                .describe()
                .T
                .reset_index()
                .rename(columns={"index": "Column Name"})
            )

        else:
            numeric_summary = pd.DataFrame()

        details[table_name] = {
            "column_profile": column_profile,
            "numeric_summary": numeric_summary
        }

    overview_df = pd.DataFrame(overview)

    return overview_df, details
