# Author: Ashley Vallejos
# Purpose: Tests missing-response detection.
# Responsibility: Verify detection of empty, missing,
# and valid survey responses.
# Notes: Include different missing-value scenarios.

import unittest

import pandas as pd

from surveytsek.checks.base import BaseCheck
from surveytsek.checks.missing import MissingValueCheck
from surveytsek.dataset import SurveyDataset


def make_dataset(data: dict) -> SurveyDataset:
    """Turn a plain dictionary into a SurveyDataset, so each test stays short."""
    return SurveyDataset(pd.DataFrame(data))


class TestMissingValueCheck(unittest.TestCase):
    """Tests for MissingValueCheck. Row numbers are 1-based (first record = 1)."""

    def test_follows_the_base_check_interface(self):
        """MissingValueCheck must be a kind of BaseCheck (inheritance)."""
        self.assertIsInstance(MissingValueCheck(["rating"]), BaseCheck)

    def test_one_blank_rating_gives_one_issue_on_row_2(self):
        """3 respondents, the 2nd has no rating: expect exactly 1 issue, on row 2."""
        dataset = make_dataset({"respondent_id": [1, 2, 3], "rating": [4, None, 5]})
        issues = MissingValueCheck(["rating"]).validate(dataset)

        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].row_number, 2)
        self.assertEqual(issues[0].check_type, "missing_value")
        self.assertEqual(issues[0].columns, ["rating"])

    def test_complete_data_gives_no_issues(self):
        """Nothing is missing, so validate() returns an empty list."""
        dataset = make_dataset({"rating": [4, 5, 3]})
        self.assertEqual(MissingValueCheck(["rating"]).validate(dataset), [])

    def test_empty_text_and_spaces_count_as_missing(self):
        """An empty string and a string with only spaces are both unanswered."""
        dataset = make_dataset({"answer": ["Yes", "", "   ", "No"]})
        issues = MissingValueCheck(["answer"]).validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [2, 3])

    def test_each_missing_cell_gets_its_own_issue_in_row_order(self):
        """Two columns checked: one issue per missing cell, sorted by row."""
        dataset = make_dataset({
            "rating": [None, 3, None],
            "comment": ["ok", None, "fine"],
        })
        issues = MissingValueCheck(["rating", "comment"]).validate(dataset)

        found = [(issue.row_number, issue.columns) for issue in issues]
        self.assertEqual(found, [(1, ["rating"]), (2, ["comment"]), (3, ["rating"])])

    def test_only_the_chosen_columns_are_checked(self):
        """A blank in a column we did NOT choose must be ignored."""
        dataset = make_dataset({"rating": [5, 4], "comment": [None, None]})
        self.assertEqual(MissingValueCheck(["rating"]).validate(dataset), [])

    def test_unknown_column_raises_value_error(self):
        """Asking for a column that is not in the dataset is a mistake."""
        dataset = make_dataset({"rating": [5, 4]})
        with self.assertRaises(ValueError):
            MissingValueCheck(["not_a_column"]).validate(dataset)

    def test_bad_constructor_input_raises_value_error(self):
        """columns must be a non-empty list of column names."""
        for bad in ([], "rating", [1, 2], None):
            with self.assertRaises(ValueError):
                MissingValueCheck(bad)

    def test_columns_property_is_read_only_and_returns_a_copy(self):
        """Encapsulation: nobody outside can change the check's own list."""
        check = MissingValueCheck(["rating"])
        with self.assertRaises(AttributeError):
            check.columns = ["other"]
        check.columns.append("hacked")
        self.assertEqual(check.columns, ["rating"])

    def test_row_numbers_ignore_custom_dataframe_indices(self):
        """Row numbers count records from 1, whatever labels the DataFrame uses."""
        for index in ([50, 10, 99], ["a", "b", "c"], [0, 0, 0]):
            with self.subTest(index=index):
                table = pd.DataFrame({"rating": [4, None, 5]}, index=index)
                issues = MissingValueCheck(["rating"]).validate(SurveyDataset(table))
                self.assertEqual([issue.row_number for issue in issues], [2])

    def test_validate_does_not_change_the_dataset(self):
        """A check only reports problems. It must never edit the survey data."""
        table = pd.DataFrame({"rating": [4, None, 5]})
        dataset = SurveyDataset(table)
        MissingValueCheck(["rating"]).validate(dataset)
        self.assertTrue(dataset.get_data().equals(table))


if __name__ == "__main__":
    unittest.main()