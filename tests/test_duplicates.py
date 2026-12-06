# Author: Ashley Vallejos
# Purpose: Tests duplicate respondent detection.
# Responsibility: Verify identification of duplicate
# and non-duplicate survey records.
# Notes: Include repeated and unique respondent identifiers.

import unittest

import pandas as pd

from surveytsek.checks.base import BaseCheck
from surveytsek.checks.duplicates import DuplicateResponseCheck
from surveytsek.dataset import SurveyDataset


def make_dataset(data: dict) -> SurveyDataset:
    """Turn a plain dictionary into a SurveyDataset, so each test stays short."""
    return SurveyDataset(pd.DataFrame(data))


class TestDuplicateResponseCheck(unittest.TestCase):
    """Tests for DuplicateResponseCheck. Row numbers are 1-based (first record = 1)."""

    def test_follows_the_base_check_interface(self):
        """DuplicateResponseCheck must be a kind of BaseCheck (inheritance)."""
        self.assertIsInstance(DuplicateResponseCheck(["respondent_id"]), BaseCheck)

    def test_both_records_with_the_same_id_are_reported(self):
        """The guide's example: respondent 103 is in rows 3 and 4. Report BOTH."""
        dataset = make_dataset({
            "respondent_id": [101, 102, 103, 103],
            "rating": [5, 9, None, 3],
        })
        issues = DuplicateResponseCheck(["respondent_id"]).validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [3, 4])

    def test_unique_respondents_give_no_issues(self):
        """Nobody repeats, so validate() returns an empty list."""
        dataset = make_dataset({"respondent_id": [1, 2, 3]})
        self.assertEqual(DuplicateResponseCheck(["respondent_id"]).validate(dataset), [])

    def test_three_records_with_the_same_id_are_all_reported(self):
        """Every record in the group is reported, and unique ones are left out."""
        dataset = make_dataset({"respondent_id": [7, 7, 7, 8]})
        issues = DuplicateResponseCheck(["respondent_id"]).validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [1, 2, 3])

    def test_two_different_duplicate_groups_are_sorted_by_row(self):
        """IDs 1 and 2 both repeat: all 4 rows are reported, in row order."""
        dataset = make_dataset({"respondent_id": [1, 2, 1, 2]})
        issues = DuplicateResponseCheck(["respondent_id"]).validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [1, 2, 3, 4])

    def test_issue_details_are_filled_in_correctly(self):
        """check_type, columns and message follow the team's issue format."""
        dataset = make_dataset({"respondent_id": [103, 103]})
        issue = DuplicateResponseCheck(["respondent_id"]).validate(dataset)[0]

        self.assertEqual(issue.check_type, "duplicate_response")
        self.assertEqual(issue.columns, ["respondent_id"])
        self.assertIn("respondent_id=103", issue.message)

    def test_key_can_use_several_columns(self):
        """Same first column is not enough: ALL key columns must match."""
        dataset = make_dataset({"a": [1, 1, 1], "b": ["x", "x", "y"]})
        issues = DuplicateResponseCheck(["a", "b"]).validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [1, 2])

    def test_missing_keys_are_skipped(self):
        """Blank IDs are MissingValueCheck's job, so they are not called duplicates."""
        dataset = make_dataset({"respondent_id": [None, None, 5, 5]})
        issues = DuplicateResponseCheck(["respondent_id"]).validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [3, 4])

    def test_unknown_key_column_raises_value_error(self):
        """Asking for a key column that is not in the dataset is a mistake."""
        dataset = make_dataset({"respondent_id": [1, 2]})
        with self.assertRaises(ValueError):
            DuplicateResponseCheck(["not_a_column"]).validate(dataset)

    def test_bad_constructor_input_raises_value_error(self):
        """key_columns must be a non-empty list of column names."""
        for bad in ([], "respondent_id", [1, 2], None):
            with self.assertRaises(ValueError):
                DuplicateResponseCheck(bad)

    def test_key_columns_property_is_read_only_and_returns_a_copy(self):
        """Encapsulation: nobody outside can change the check's own list."""
        check = DuplicateResponseCheck(["respondent_id"])
        with self.assertRaises(AttributeError):
            check.key_columns = ["other"]
        check.key_columns.append("hacked")
        self.assertEqual(check.key_columns, ["respondent_id"])

    def test_row_numbers_ignore_custom_dataframe_indices(self):
        """Row numbers count records from 1, whatever labels the DataFrame uses."""
        for index in ([50, 10, 99, 7], ["a", "b", "c", "d"], [0, 0, 0, 0]):
            with self.subTest(index=index):
                table = pd.DataFrame(
                    {"respondent_id": [101, 102, 103, 103]}, index=index)
                issues = DuplicateResponseCheck(["respondent_id"]).validate(
                    SurveyDataset(table))
                self.assertEqual([issue.row_number for issue in issues], [3, 4])

    def test_validate_does_not_change_the_dataset(self):
        """A check only reports problems. It must never edit the survey data."""
        table = pd.DataFrame({"respondent_id": [103, 103, 104]})
        dataset = SurveyDataset(table)
        DuplicateResponseCheck(["respondent_id"]).validate(dataset)
        self.assertTrue(dataset.get_data().equals(table))


if __name__ == "__main__":
    unittest.main()