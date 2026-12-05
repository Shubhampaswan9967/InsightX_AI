
import pandas as pd
from io import BytesIO
from pathlib import Path


SUPPORTED_FORMATS = {".csv", ".xlsx", ".xlsm"}


def make_unique_table_name(name, existing_names):
    """
    Prevent table names from overwriting previously loaded tables.
    Example: Orders, Orders_2, Orders_3
    """
    base_name = str(name).strip() or "Unnamed_Table"

    if base_name not in existing_names:
        return base_name

    counter = 2

    while f"{base_name}_{counter}" in existing_names:
        counter += 1

    return f"{base_name}_{counter}"


def validate_dataframe(df, source_name):
    """Validate that a loaded table contains columns and data."""

    if df is None:
        raise ValueError(f"{source_name}: Could not load the data.")

    if len(df.columns) == 0:
        raise ValueError(f"{source_name}: No columns found.")

    if len(df) == 0:
        raise ValueError(f"{source_name}: No data rows found.")

    return df


def read_csv_file(file_bytes, file_name):
    """
    Try common CSV encodings.
    Only encoding errors trigger another attempt.
    CSV parsing errors are reported instead of being hidden.
    """

    encodings = ["utf-8-sig", "utf-8", "cp1252", "latin-1"]

    last_encoding_error = None

    for encoding in encodings:
        try:
            df = pd.read_csv(
                BytesIO(file_bytes),
                encoding=encoding
            )

            return validate_dataframe(df, file_name)

        except UnicodeDecodeError as error:
            last_encoding_error = error

        except pd.errors.EmptyDataError as error:
            raise ValueError(
                f"{file_name}: CSV file is empty or has no header."
            ) from error

        except pd.errors.ParserError as error:
            raise ValueError(
                f"{file_name}: CSV structure is invalid. "
                f"Please check delimiters and column formatting. "
                f"Details: {error}"
            ) from error

    raise ValueError(
        f"{file_name}: Could not decode CSV using supported encodings."
    ) from last_encoding_error


def load_multiple_files(uploaded_files):
    """
    Load multiple CSV and Excel files.

    - Each CSV becomes one table.
    - Each Excel sheet becomes a separate table.
    - Duplicate table names receive unique suffixes.
    - Invalid files produce clear errors.
    """

    if not uploaded_files:
        raise ValueError("Please upload at least one file.")

    tables = {}

    for file in uploaded_files:

        file_name = getattr(file, "name", "Unknown file")
        extension = Path(file_name).suffix.lower()
        base_name = Path(file_name).stem.strip()

        if extension not in SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported file format: {file_name}. "
                "Supported formats: CSV, XLSX and XLSM."
            )

        try:
            file_bytes = file.getvalue()

            if not file_bytes:
                raise ValueError("File is empty.")

            if extension == ".csv":

                df = read_csv_file(file_bytes, file_name)

                table_name = make_unique_table_name(
                    base_name,
                    tables
                )

                tables[table_name] = df

            elif extension in [".xlsx", ".xlsm"]:

                try:
                    excel_file = pd.ExcelFile(
                        BytesIO(file_bytes)
                    )

                except Exception as error:
                    raise ValueError(
                        f"{file_name}: Could not open Excel workbook. "
                        f"Details: {error}"
                    ) from error

                for sheet_name in excel_file.sheet_names:

                    try:
                        df = pd.read_excel(
                            excel_file,
                            sheet_name=sheet_name
                        )

                    except Exception as error:
                        raise ValueError(
                            f"{file_name}, sheet '{sheet_name}': "
                            f"Could not read sheet. Details: {error}"
                        ) from error

                    # Skip completely empty Excel sheets.
                    if df.empty or len(df.columns) == 0:
                        continue

                    source_name = f"{file_name} - {sheet_name}"
                    validate_dataframe(df, source_name)

                    requested_name = f"{base_name}_{sheet_name}"

                    table_name = make_unique_table_name(
                        requested_name,
                        tables
                    )

                    tables[table_name] = df

        except ValueError:
            raise

        except Exception as error:
            raise ValueError(
                f"Error loading {file_name}: {error}"
            ) from error

    if not tables:
        raise ValueError(
            "No usable tables found. "
            "Please check that your files contain data."
        )

    return tables
