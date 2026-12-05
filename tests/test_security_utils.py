
import unittest
from io import BytesIO

from modules.security_utils import (
    require_user_id,
    require_authenticated_user,
    sanitize_filename,
    validate_file_extension,
    validate_upload_size,
    validate_sql_identifier,
    build_user_scoped_select,
    build_user_scoped_insert,
    get_user_session_key,
    assert_record_owner,
)


class TestSecurityUtils(unittest.TestCase):

    def test_valid_user_id(self):
        self.assertEqual(require_user_id(101), "101")

    def test_missing_user_id_rejected(self):
        with self.assertRaises(PermissionError):
            require_user_id(None)

    def test_login_required(self):
        session = {
            "logged_in": True,
            "user_id": 101,
        }
        self.assertEqual(
            require_authenticated_user(session),
            "101"
        )

    def test_unauthenticated_session_rejected(self):
        with self.assertRaises(PermissionError):
            require_authenticated_user({
                "logged_in": False,
                "user_id": 101,
            })

    def test_filename_sanitization(self):
        result = sanitize_filename("../../sales report.csv")
        self.assertEqual(result, "sales report.csv")

    def test_valid_extension(self):
        result = validate_file_extension("customers.xlsx")
        self.assertEqual(result, "customers.xlsx")

    def test_invalid_extension(self):
        with self.assertRaises(ValueError):
            validate_file_extension("script.exe")

    def test_file_size_validation(self):
        file_obj = BytesIO(b"small file")
        size = validate_upload_size(file_obj, max_size_mb=1)
        self.assertEqual(size, 10)

    def test_invalid_sql_identifier(self):
        with self.assertRaises(ValueError):
            validate_sql_identifier("users; DROP TABLE users")

    def test_user_scoped_select(self):
        query = build_user_scoped_select("customer_data")
        self.assertEqual(
            query,
            "SELECT * FROM `customer_data` WHERE `user_id` = %s"
        )

    def test_parameterized_insert(self):
        query = build_user_scoped_insert(
            "customer_data",
            ["user_id", "customer_name"]
        )
        self.assertEqual(
            query,
            "INSERT INTO `customer_data` "
            "(`user_id`, `customer_name`) VALUES (%s, %s)"
        )

    def test_user_session_key(self):
        key = get_user_session_key(101, "tables")
        self.assertEqual(key, "user_101_tables")

    def test_other_user_access_rejected(self):
        with self.assertRaises(PermissionError):
            assert_record_owner(202, 101)

    def test_same_user_access_allowed(self):
        self.assertTrue(assert_record_owner(101, 101))


if __name__ == "__main__":
    unittest.main()
