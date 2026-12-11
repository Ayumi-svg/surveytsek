# Author: Love Odarve (Project Lead)
# Purpose: Check if our Excel audit export works properly.

import tempfile
import unittest
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from surveytsek.dataset import SurveyDataset
from surveytsek.export import export_highlighted_excel
from surveytsek.issues import ValidationIssue
from surveytsek.report import AuditReport

class TestExcelExport(unittest.TestCase):

    def setUp(self):
        # 1. Prepares a small sample survey with intentional issues
        self.data = pd.DataFrame({"student_id": ["STU-001", "STU002", "STU-003"],
            "employed": ["No", "Yes", "No"],
            "job_type": ["N/A", "Full-time", "Part-time"],
            "rating": [5, 6, None]})

        self.dataset = SurveyDataset(self.data)

        self.report = AuditReport([ValidationIssue("pattern_format", 2, ["student_id"], "Wrong ID format"),
            ValidationIssue("rating_range", 2, ["rating"], "Invalid rating"),
            ValidationIssue("conditional_consistency", 3, ["employed", "job_type"], "Inconsistent answers"),
            ValidationIssue("missing_value", 3, ["rating"], "Missing rating")], total_rows=3, checks_run=4)

        # 2. Uses a temporary folder for testing
        self.temp_folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_folder.cleanup)

        self.path = (Path(self.temp_folder.name) / "reports" / "audit.xlsx")

    def test_excel_sheets_and_details(self):
        # 3. Checks if our Excel sheets and issue details are correct
        saved_path = export_highlighted_excel(self.dataset, self.report, self.path)

        self.assertEqual(saved_path, self.path)

        book = load_workbook(self.path)

        self.assertEqual(book.sheetnames, ["Survey Data", "Audit Issues"])

        self.assertEqual(book["Survey Data"]["A3"].value, "STU002")

        self.assertEqual(book["Audit Issues"].max_row, 5)

        self.assertEqual(book["Audit Issues"]["A2"].value, 2)

        self.assertEqual(book["Audit Issues"]["B2"].value, 3)

        book.close()

    def test_highlighted_cells(self):
        # 4. Will make sure the problematic answers are highlighted
        export_highlighted_excel(self.dataset, self.report, self.path)

        book = load_workbook(self.path)
        sheet = book["Survey Data"]

        for address in ("A3", "D3", "C4", "D4"):
            self.assertEqual(sheet[address].fill.fgColor.rgb[-6:], "FCE8E6")

        # The triggering answer should not be highlightedd
        self.assertNotEqual(sheet["B4"].fill.fgColor.rgb[-6:], "FCE8E6")

        book.close()

        # Our original survey should remain unchanged
        pd.testing.assert_frame_equal(self.dataset.get_data(), self.data)

    def test_empty_survey(self):
        # 5. Will check if an empty survey can still be exported
        empty = SurveyDataset(pd.DataFrame(columns=["student_id"]))

        report = AuditReport([], total_rows=0, checks_run=0)

        export_highlighted_excel(empty, report, self.path)

        book = load_workbook(self.path)

        self.assertEqual(book["Survey Data"].max_row, 1)
        self.assertEqual(book["Audit Issues"].max_row, 1)

        book.close()

    def test_formula_like_text_is_safe(self):
        # 6. Survey text should not become an Excel formula
        text = '=HYPERLINK("https://example.com")'

        dataset = SurveyDataset(pd.DataFrame({"comment": [text]}))

        issue = ValidationIssue("custom", 1, ["comment"], text)

        report = AuditReport([issue], total_rows=1, checks_run=1)

        export_highlighted_excel(dataset, report, self.path)

        book = load_workbook(self.path)

        self.assertEqual(book["Survey Data"]["A2"].value, text)
        self.assertEqual(book["Survey Data"]["A2"].data_type, "s")
        self.assertEqual(book["Audit Issues"]["E2"].data_type, "s")

        book.close()

    def test_invalid_export_inputs(self):
        # 7. Check if invalid export inputs are rejected
        with self.assertRaises(ValueError):
            export_highlighted_excel(self.dataset, self.report, self.path.with_suffix(".csv"))

        bad_report = AuditReport([ValidationIssue("missing_value", 99, ["rating"], "Bad row")
        ], total_rows=3, checks_run=1)

        with self.assertRaises(ValueError):
            export_highlighted_excel(self.dataset, bad_report, self.path)

        unknown_column = AuditReport([ValidationIssue("missing_value", 1, ["unknown"], "Bad column")
        ], total_rows=3, checks_run=1)

        with self.assertRaises(ValueError):
            export_highlighted_excel(self.dataset, unknown_column, self.path)

if __name__ == "__main__":
    unittest.main()