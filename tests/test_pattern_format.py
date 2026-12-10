# Author: Ashley Vallejos

import re
import unittest

import pandas as pd

from surveytsek.checks.base import BaseCheck
from surveytsek.checks.pattern_format import PatternFormatCheck
from surveytsek.dataset import SurveyDataset

STUDENT_ID = r"^STU-\d{4}-\d{3}$"


def make_dataset(data: dict) -> SurveyDataset:
    """Turn a plain dictionary into a SurveyDataset, so each test stays short."""
    return SurveyDataset(pd.DataFrame(data))


class TestPatternFormatCheck(unittest.TestCase):
    """Tests for PatternFormatCheck. Row numbers are 1-based (first record = 1)."""

    def test_follows_the_base_check_interface(self):
        """PatternFormatCheck must be a kind of BaseCheck (inheritance)."""
        self.assertIsInstance(PatternFormatCheck("id", STUDENT_ID), BaseCheck)

    def test_valid_ids_give_no_issues(self):
        """Every answer follows the format, so validate() returns an empty list."""
        dataset = make_dataset({"id": ["STU-2026-001", "STU-2026-002"]})
        self.assertEqual(PatternFormatCheck("id", STUDENT_ID).validate(dataset), [])

    def test_invalid_formats_are_reported(self):
        """The example: STUDENT001 (row 3) and STU-26-001 (row 4) are invalid."""
        dataset = make_dataset({"id": ["STU-2026-001", "STU-2026-002",
                                       "STUDENT001", "STU-26-001"]})
        issues = PatternFormatCheck("id", STUDENT_ID).validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [3, 4])

    def test_issue_details_are_filled_in_correctly(self):
        """check_type, columns and message follow the team's issue format."""
        dataset = make_dataset({"id": ["STUDENT001"]})
        issue = PatternFormatCheck("id", STUDENT_ID).validate(dataset)[0]

        self.assertEqual(issue.check_type, "pattern_format")
        self.assertEqual(issue.columns, ["id"])
        self.assertIn("STUDENT001", issue.message)

    def test_the_whole_answer_must_match(self):
        """Extra characters before or after make the answer invalid."""
        bad_values = ["STU-2026-001x", " STU-2026-001", "STU-2026-0011", "xSTU-2026-001"]
        dataset = make_dataset({"id": bad_values})
        issues = PatternFormatCheck("id", STUDENT_ID).validate(dataset)
        self.assertEqual(len(issues), 4)

    def test_pattern_without_anchors_still_needs_a_full_match(self):
        """Even without ^ and $, '1234' does not match three digits."""
        dataset = make_dataset({"code": ["123", "1234"]})
        issues = PatternFormatCheck("code", r"\d{3}").validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [2])

    def test_missing_and_blank_answers_are_skipped(self):
        """Blanks are MissingValueCheck's job, so only the real mistake is reported."""
        dataset = make_dataset({"id": ["STU-2026-001", None, "", "   ", "BAD"]})
        issues = PatternFormatCheck("id", STUDENT_ID).validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [5])

    def test_numbers_are_checked_as_text(self):
        """2026001 is read as '2026001', and 101.0 (from a NaN column) as '101'."""
        whole = make_dataset({"code": [2026001, 2026002]})
        self.assertEqual(PatternFormatCheck("code", r"\d{7}").validate(whole), [])

        floats = make_dataset({"code": [101, None, 1000]})
        issues = PatternFormatCheck("code", r"\d{3}").validate(floats)
        self.assertEqual([issue.row_number for issue in issues], [3])

    def test_compiled_pattern_is_accepted(self):
        """A pattern made with re.compile() works the same as a plain string."""
        dataset = make_dataset({"id": ["STU-2026-001", "BAD"]})
        issues = PatternFormatCheck("id", re.compile(STUDENT_ID)).validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [2])

    def test_unknown_column_raises_value_error(self):
        """Asking for a column that is not in the dataset is a mistake."""
        dataset = make_dataset({"id": ["STU-2026-001"]})
        with self.assertRaises(ValueError):
            PatternFormatCheck("not_a_column", STUDENT_ID).validate(dataset)

    def test_bad_constructor_input_raises_value_error(self):
        """The column and the pattern must both be usable."""
        bad_inputs = [
            ("", STUDENT_ID),            # empty column name
            (None, STUDENT_ID),          # column is not text
            ("id", ""),                  # empty pattern
            ("id", 123),                 # pattern is not text
            ("id", "[abc"),              # not a valid regular expression
            ("id", re.compile(b"abc")),  # bytes pattern
        ]
        for column, pattern in bad_inputs:
            with self.subTest(column=column, pattern=pattern):
                with self.assertRaises(ValueError):
                    PatternFormatCheck(column, pattern)

    def test_properties_are_read_only(self):
        """Encapsulation: the column and pattern cannot be changed from outside."""
        check = PatternFormatCheck("id", STUDENT_ID)
        self.assertEqual((check.column, check.pattern), ("id", STUDENT_ID))
        with self.assertRaises(AttributeError):
            check.column = "other"
        with self.assertRaises(AttributeError):
            check.pattern = r"\d"

    def test_row_numbers_ignore_custom_dataframe_indices(self):
        """Row numbers count records from 1, whatever labels the DataFrame uses."""
        for index in ([50, 10, 99], ["a", "b", "c"], [0, 0, 0]):
            with self.subTest(index=index):
                table = pd.DataFrame({"id": ["STU-2026-001", "BAD", "STU-2026-003"]},
                                     index=index)
                issues = PatternFormatCheck("id", STUDENT_ID).validate(SurveyDataset(table))
                self.assertEqual([issue.row_number for issue in issues], [2])

    def test_validate_does_not_change_the_dataset(self):
        """A check only reports problems. It must never edit the survey data."""
        table = pd.DataFrame({"id": ["STU-2026-001", "BAD"]})
        dataset = SurveyDataset(table)
        PatternFormatCheck("id", STUDENT_ID).validate(dataset)
        self.assertTrue(dataset.get_data().equals(table))


if __name__ == "__main__":
    unittest.main()