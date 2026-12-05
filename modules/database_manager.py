
import json
import math
import os

import mysql.connector
import numpy as np
import pandas as pd


INSERT_BATCH_SIZE = 500


class DatabaseManagerError(Exception):
    pass


def get_db_config():
    """Use the same DB_* settings as the existing database.py."""
    config = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", ""),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", ""),
        "connection_timeout": 10,
    }

    if not config["user"] or not config["database"]:
        raise ValueError(
            "Database settings missing. Check your .env file."
        )

    return config


def get_connection():
    try:
        return mysql.connector.connect(**get_db_config())
    except mysql.connector.Error as exc:
        raise DatabaseManagerError(
            f"MySQL connection failed: {exc}"
        ) from exc


def create_dataset_tables():
    """Create storage tables without changing existing auth tables."""
    connection = get_connection()
    cursor = connection.cursor()

    try:
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_dataset_rows (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                dataset_id BIGINT NOT NULL,
                row_index BIGINT NOT NULL,
                row_data JSON NOT NULL,
                UNIQUE KEY uq_dataset_row (dataset_id, row_index),
                FOREIGN KEY (dataset_id) REFERENCES user_datasets(id)
                    ON DELETE CASCADE
            ) ENGINE=InnoDB
        """)


        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_dataset_rows (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                dataset_id BIGINT NOT NULL,
                row_index BIGINT NOT NULL,
                row_data JSON NOT NULL,
                UNIQUE KEY uq_dataset_row (dataset_id, row_index),
                FOREIGN KEY (dataset_id) REFERENCES user_datasets(id)
                    ON DELETE CASCADE
            ) ENGINE=InnoDB
        """)

        connection.commit()

    except mysql.connector.Error as exc:
        connection.rollback()
        raise DatabaseManagerError(
            f"Could not create dataset tables: {exc}"
        ) from exc

    finally:
        cursor.close()
        connection.close()


def validate_dataset_name(name):
    name = str(name or "").strip()

    if not name or len(name) > 120:
        raise ValueError("Dataset name must contain 1-120 characters.")

    return name


def _safe_value(value):
    if value is None or value is pd.NA or value is pd.NaT:
        return None

    if isinstance(value, np.generic):
        value = value.item()

    if isinstance(value, float) and not math.isfinite(value):
        return None

    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()

    if isinstance(value, dict):
        return {
            str(k): _safe_value(v)
            for k, v in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [_safe_value(v) for v in value]

    if isinstance(value, (str, int, float, bool)):
        return value

    return str(value)


def _prepare_dataframe(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Cannot save an empty dataset.")

    columns = [str(col) for col in df.columns]

    if len(columns) != len(set(columns)):
        raise ValueError("Duplicate column names are not allowed.")

    if any(not col.strip() for col in columns):
        raise ValueError("Column names cannot be empty.")

    records = []

    for row in df.itertuples(index=False, name=None):
        record = {
            col: _safe_value(value)
            for col, value in zip(columns, row)
        }
        records.append(
            json.dumps(record, ensure_ascii=False, allow_nan=False)
        )

    return columns, records


def save_user_dataset(user_id, dataset_name, df, replace_existing=True):
    if user_id is None:
        raise PermissionError("Login required.")

    user_id = int(user_id)
    dataset_name = validate_dataset_name(dataset_name)
    columns, records = _prepare_dataframe(df)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT id FROM user_datasets
            WHERE user_id = %s AND dataset_name = %s
            FOR UPDATE
            """,
            (user_id, dataset_name),
        )

        existing = cursor.fetchone()

        if existing:
            if not replace_existing:
                raise ValueError("Dataset name already exists.")

            dataset_id = existing[0]

            cursor.execute(
                """
                UPDATE user_datasets
                SET columns_json = %s, row_count = %s
                WHERE id = %s AND user_id = %s
                """,
                (json.dumps(columns), len(df), dataset_id, user_id),
            )

            cursor.execute(
                "DELETE FROM user_dataset_rows WHERE dataset_id = %s",
                (dataset_id,),
            )

        else:
            cursor.execute(
                """
                INSERT INTO user_datasets
                    (user_id, dataset_name, columns_json, row_count)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, dataset_name, json.dumps(columns), len(df)),
            )
            dataset_id = cursor.lastrowid

        query = """
            INSERT INTO user_dataset_rows
                (dataset_id, row_index, row_data)
            VALUES (%s, %s, %s)
        """

        for start in range(0, len(records), INSERT_BATCH_SIZE):
            batch = records[start:start + INSERT_BATCH_SIZE]

            values = [
                (dataset_id, start + i, row)
                for i, row in enumerate(batch)
            ]

            cursor.executemany(query, values)

        connection.commit()

        return {
            "dataset_id": dataset_id,
            "dataset_name": dataset_name,
            "rows_saved": len(df),
            "columns_saved": len(columns),
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def list_user_datasets(user_id):
    if user_id is None:
        raise PermissionError("Login required.")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, dataset_name, row_count, created_at, updated_at
            FROM user_datasets
            WHERE user_id = %s
            ORDER BY updated_at DESC
            """,
            (int(user_id),),
        )
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def load_user_dataset(user_id, dataset_name):
    if user_id is None:
        raise PermissionError("Login required.")

    dataset_name = validate_dataset_name(dataset_name)

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, columns_json
            FROM user_datasets
            WHERE user_id = %s AND dataset_name = %s
            """,
            (int(user_id), dataset_name),
        )

        metadata = cursor.fetchone()

        if metadata is None:
            raise PermissionError(
                "Dataset not found or access denied."
            )

        columns = metadata["columns_json"]

        if isinstance(columns, str):
            columns = json.loads(columns)

        cursor.execute(
            """
            SELECT row_data FROM user_dataset_rows
            WHERE dataset_id = %s
            ORDER BY row_index
            """,
            (metadata["id"],),
        )

        records = []

        for item in cursor.fetchall():
            row = item["row_data"]
            records.append(json.loads(row) if isinstance(row, str) else row)

        return pd.DataFrame(records, columns=columns)

    finally:
        cursor.close()
        connection.close()


def delete_user_dataset(user_id, dataset_name):
    if user_id is None:
        raise PermissionError("Login required.")

    dataset_name = validate_dataset_name(dataset_name)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM user_datasets
            WHERE user_id = %s AND dataset_name = %s
            """,
            (int(user_id), dataset_name),
        )

        deleted = cursor.rowcount
        connection.commit()

        return deleted == 1

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
