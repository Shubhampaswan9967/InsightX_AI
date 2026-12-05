
import re
from pathlib import PurePosixPath


ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls",
    ".json",
    ".parquet",
}

DEFAULT_MAX_UPLOAD_MB = 50
MAX_FILENAME_LENGTH = 120


def require_user_id(user_id):
    """Validate that an authenticated user ID is present."""
    if user_id is None:
        raise PermissionError("Authentication required.")

    clean_id = str(user_id).strip()

    if not clean_id:
        raise PermissionError("Authentication required.")

    return clean_id


def require_authenticated_user(
    session_state,
    auth_flag="logged_in",
    user_id_key="user_id",
):
    """
    Return the current user ID only when the session is authenticated.

    Adapt auth_flag and user_id_key if your login system uses
    different session-state keys.
    """
    if not session_state.get(auth_flag, False):
        raise PermissionError("Please log in first.")

    return require_user_id(session_state.get(user_id_key))


def sanitize_filename(filename):
    """Remove path traversal and unsafe characters from a filename."""
    raw_name = str(filename or "").replace("\\", "/")
    base_name = PurePosixPath(raw_name).name

    # Remove control characters and replace unsafe characters.
    base_name = re.sub(r"[\x00-\x1f\x7f]", "", base_name)
    safe_name = re.sub(r"[^A-Za-z0-9._ -]", "_", base_name)
    safe_name = safe_name.strip(" .")

    if not safe_name:
        safe_name = "uploaded_file"

    # Keep the extension where possible.
    if len(safe_name) > MAX_FILENAME_LENGTH:
        suffix = PurePosixPath(safe_name).suffix[:12]
        stem = safe_name[:-len(suffix)] if suffix else safe_name
        safe_name = stem[:MAX_FILENAME_LENGTH - len(suffix)] + suffix

    return safe_name


def validate_file_extension(filename):
    """Allow only supported data-file extensions."""
    safe_name = sanitize_filename(filename)
    extension = PurePosixPath(safe_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: {extension or 'no extension'}. "
            f"Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    return safe_name


def validate_upload_size(uploaded_file, max_size_mb=DEFAULT_MAX_UPLOAD_MB):
    """Reject uploaded files larger than the configured limit."""
    if max_size_mb <= 0:
        raise ValueError("Maximum upload size must be greater than zero.")

    try:
        file_size = uploaded_file.getbuffer().nbytes
    except AttributeError:
        file_size = getattr(uploaded_file, "size", None)

    if file_size is None:
        raise ValueError("Could not determine uploaded file size.")

    max_size_bytes = int(max_size_mb * 1024 * 1024)

    if file_size > max_size_bytes:
        raise ValueError(
            f"File is too large. Maximum allowed size is {max_size_mb} MB."
        )

    return int(file_size)


def validate_sql_identifier(identifier):
    """
    Validate a SQL table/column identifier.

    This does not validate SQL values. Always pass values separately
    using parameterized queries.
    """
    identifier = str(identifier or "").strip()

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", identifier):
        raise ValueError("Invalid SQL identifier.")

    return identifier


def build_user_scoped_select(
    table_name,
    user_id_column="user_id",
):
    """
    Build a SELECT statement restricted to one user's records.

    The user ID must still be passed separately as a SQL parameter.
    """
    table = validate_sql_identifier(table_name)
    user_column = validate_sql_identifier(user_id_column)

    query = (
        f"SELECT * FROM `{table}` "
        f"WHERE `{user_column}` = %s"
    )

    return query


def build_user_scoped_insert(
    table_name,
    column_names,
):
    """
    Build a parameterized INSERT statement.

    The caller must include the authenticated user's ID in the
    user_id column and provide values as a separate tuple.
    """
    table = validate_sql_identifier(table_name)

    columns = [
        validate_sql_identifier(column)
        for column in column_names
    ]

    if not columns:
        raise ValueError("At least one column is required.")

    if len(columns) != len(set(columns)):
        raise ValueError("Duplicate column names are not allowed.")

    quoted_columns = ", ".join(f"`{column}`" for column in columns)
    placeholders = ", ".join(["%s"] * len(columns))

    return (
        f"INSERT INTO `{table}` "
        f"({quoted_columns}) VALUES ({placeholders})"
    )


def get_user_session_key(user_id, key_name):
    """Create a separate Streamlit session-state key per user."""
    clean_user_id = require_user_id(user_id)
    clean_key = validate_sql_identifier(key_name)

    return f"user_{clean_user_id}_{clean_key}"


def assert_record_owner(record_user_id, active_user_id):
    """Reject access when a record belongs to another user."""
    record_owner = require_user_id(record_user_id)
    active_user = require_user_id(active_user_id)

    if record_owner != active_user:
        raise PermissionError(
            "Access denied. This record belongs to another user."
        )

    return True
