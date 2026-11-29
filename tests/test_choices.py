# Author: Patrick Cagampang
# Purpose: Tests categorical answer validation.
# Responsibility: Verify permitted and invalid answer choices.
# Notes: Include valid, invalid, and unexpected responses.
import unittest
import pandas as pd

try:
    from surveytsek.dataset import SurveyDataset
except ImportError:
    class SurveyDataset:
        def __init__(self, df):
            self.df = df

try:
    from surveytsek.issues import ValidationIssue
except ImportError:
    class ValidationIssue:
        def __init__(self, check_type, row_number, columns, message):
            self.check_type = check_type
            self.row_number = row_number
            self.columns = columns
            self.message = message

from surveytsek.checks.choices import ChoicesCheck


class TestChoicesCheck(unittest.TestCase):
    def test_valid_choices_no_issues(self):
        df = pd.DataFrame({"gender": ["M", "F", "M", None]})
        dataset = SurveyDataset(df)
        check = ChoicesCheck(column="gender", allowed_choices=["M", "F"])

        issues = check.validate(dataset)
        self.assertEqual(issues, [])

    def test_invalid_choice_detected(self):
        df = pd.DataFrame({"gender": ["M", "X", "F", "Z"]})
        dataset = SurveyDataset(df)
        check = ChoicesCheck(column="gender", allowed_choices=["M", "F"])

        issues = check.validate(dataset)
        self.assertEqual(len(issues), 2)
        self.assertEqual(issues[0].check_type, ChoicesCheck.CHECK_TYPE)
        self.assertEqual(issues[0].row_number, 2)
        self.assertEqual(issues[0].columns, ["gender"])
        self.assertEqual(issues[1].row_number, 4)

    def test_case_insensitive_matching(self):
        df = pd.DataFrame({"agree": ["yes", "NO", "Maybe"]})
        dataset = SurveyDataset(df)
        check = ChoicesCheck(
            column="agree",
            allowed_choices=["Yes", "No"],
            case_sensitive=False,
        )

        issues = check.validate(dataset)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].row_number, 3)

    def test_missing_column_returns_empty_list(self):
        df = pd.DataFrame({"other_col": ["A", "B"]})
        dataset = SurveyDataset(df)
        check = ChoicesCheck(column="gender", allowed_choices=["M", "F"])

        issues = check.validate(dataset)
        self.assertEqual(issues, [])


if __name__ == "__main__":
    unittest.main()