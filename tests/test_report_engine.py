
import unittest
from io import BytesIO

import pandas as pd
from openpyxl import load_workbook
from pypdf import PdfReader

from modules.report_engine import (
    build_report_data,
    generate_excel_report,
    generate_pdf_report,
)


class TestReportEngine(unittest.TestCase):

    def setUp(self):
        self.tables = {
            "Customers": pd.DataFrame({
                "customer_id": [1, 2, 3, 3],
                "name": ["A", "B", None, None],
                "city": ["Mumbai", "Delhi", "Pune", "Pune"],
            }),
            "Orders": pd.DataFrame({
                "order_id": [101, 102, 103],
                "amount": [500, 700, 900],
            }),
        }

    def test_build_report_data(self):
        result = build_report_data(self.tables)
        self.assertEqual(len(result["summary"]), 2)
        self.assertIn("Customers", result["profiles"])

    def test_summary_row_count(self):
        result = build_report_data(self.tables)
        customers = result["summary"].query(
            "Table == 'Customers'"
        ).iloc[0]
        self.assertEqual(customers["Rows"], 4)

    def test_missing_values_count(self):
        result = build_report_data(self.tables)
        customers = result["summary"].query(
            "Table == 'Customers'"
        ).iloc[0]
        self.assertEqual(customers["Missing Cells"], 2)

    def test_duplicate_rows_count(self):
        result = build_report_data(self.tables)
        customers = result["summary"].query(
            "Table == 'Customers'"
        ).iloc[0]
        self.assertEqual(customers["Duplicate Rows"], 1)

    def test_excel_report_created(self):
        content = generate_excel_report(self.tables)
        self.assertTrue(content.startswith(b"PK"))

    def test_excel_contains_sheets(self):
        content = generate_excel_report(self.tables)
        workbook = load_workbook(BytesIO(content))
        self.assertIn("Report Summary", workbook.sheetnames)
        self.assertIn("Customers_Profile", workbook.sheetnames)
        self.assertIn("Orders_Preview", workbook.sheetnames)

    def test_pdf_report_created(self):
        content = generate_pdf_report(self.tables)
        self.assertTrue(content.startswith(b"%PDF"))

    def test_pdf_has_pages(self):
        content = generate_pdf_report(self.tables)
        reader = PdfReader(BytesIO(content))
        self.assertGreaterEqual(len(reader.pages), 1)

    def test_empty_tables_rejected(self):
        with self.assertRaises(ValueError):
            build_report_data({})

    def test_invalid_table_ignored(self):
        result = build_report_data({
            "Invalid": "not a dataframe",
            "Valid": self.tables["Orders"],
        })
        self.assertEqual(len(result["summary"]), 1)
        
        
    
    def test_numeric_analysis_section(self):
        result = build_report_data(self.tables)

        self.assertIn("numeric_analysis", result)
        self.assertIn("Customers", result["numeric_analysis"])
        self.assertIn("Orders", result["numeric_analysis"])

    def test_categorical_analysis_section(self):
        result = build_report_data(self.tables)

        self.assertIn("categorical_analysis", result)
        self.assertIn("Customers", result["categorical_analysis"])

    def test_relationship_analysis(self):
        relationships = [
            {
                "source_table": "Customers",
                "source_column": "customer_id",
                "target_table": "Orders",
                "target_column": "customer_id",
                "match_percentage": 100,
                "relationship_type": "One-to-Many",
            }
        ]

        result = build_report_data(self.tables, relationships)

        self.assertIn("relationships", result)
        self.assertEqual(len(result["relationships"]), 1)

    def test_excel_report_with_relationships(self):
        relationships = [
            {
                "source_table": "Customers",
                "source_column": "customer_id",
                "target_table": "Orders",
                "target_column": "customer_id",
                "match_percentage": 100,
                "relationship_type": "One-to-Many",
            }
        ]

        content = generate_excel_report(
            self.tables,
            relationships=relationships
        )

        self.assertTrue(content.startswith(b"PK"))
    


if __name__ == "__main__":
    unittest.main()
