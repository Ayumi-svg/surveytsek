# Author: Patrick Cagampang
# Purpose: Tests categorical answer validation.
# Responsibility: Verify permitted and invalid answer choices.
# Notes: Include valid, invalid, and unexpected responses.






"""Unit tests for AllowedChoiceCheck."""

import unittest
import pandas as pd

from surveytsek.checks.choices import AllowedChoiceCheck
from surveytsek.dataset import SurveyDataset


class TestAllowedChoiceCheck(unittest.TestCase):
    """Test cases for AllowedChoiceCheck behavior and edge cases."""

    def test_valid_choices_and_skips_missing_values(self) -> None:
        df = pd.DataFrame({"gender": ["M", "F", "M", None, float("nan")]})
        dataset = SurveyDataset(df)
        check = AllowedChoiceCheck(column="gender", allowed_values=["M", "F"])

        issues = check.validate(dataset)
        self.assertEqual(issues, [])

    def test_invalid_choices_detected_with_one_based_rows(self) -> None:
        df = pd.DataFrame({"gender": ["M", "X", "F", "Z"]})
        dataset = SurveyDataset(df)
        check = AllowedChoiceCheck(column="gender", allowed_values=["M", "F"])

        issues = check.validate(dataset)
        self.assertEqual(len(issues), 2)
        self.assertEqual(issues[0].check_type, "allowed_choice")
        self.assertEqual(issues[0].row_number, 2)
        self.assertEqual(issues[0].columns, ["gender"])
        self.assertEqual(issues[1].row_number, 4)

    def test_case_sensitivity_and_case_insensitive_matching(self) -> None:
        df = pd.DataFrame({"agree": ["yes", "NO", "Maybe"]})
        dataset = SurveyDataset(df)

        strict_check = AllowedChoiceCheck(
            column="agree",
            allowed_values=["Yes", "No"],
            case_sensitive=True,
        )
        strict_issues = strict_check.validate(dataset)
        self.assertEqual(len(strict_issues), 3)

        flexible_check = AllowedChoiceCheck(
            column="agree",
            allowed_values=["Yes", "No"],
            case_sensitive=False,
        )
        flexible_issues = flexible_check.validate(dataset)
        self.assertEqual(len(flexible_issues), 1)
        self.assertEqual(flexible_issues[0].row_number, 3)

    def test_custom_dataframe_index_uses_positional_row_number(self) -> None:
        df = pd.DataFrame({"choice": ["A", "Invalid", "B"]}, index=["r10", "r20", "r30"])
        dataset = SurveyDataset(df)
        check = AllowedChoiceCheck(column="choice", allowed_values=["A", "B"])

        issues = check.validate(dataset)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].row_number, 2)

    def test_nonexistent_column_raises_value_error(self) -> None:
        df = pd.DataFrame({"other_col": ["A", "B"]})
        dataset = SurveyDataset(df)
        check = AllowedChoiceCheck(column="gender", allowed_values=["M", "F"])

        with self.assertRaises(ValueError):
            check.validate(dataset)

    def test_dataset_is_not_mutated(self) -> None:
        original_df = pd.DataFrame({"gender": ["M", "Invalid", "F"]})
        dataset = SurveyDataset(original_df.copy())
        check = AllowedChoiceCheck(column="gender", allowed_values=["M", "F"])

        _ = check.validate(dataset)
        pd.testing.assert_frame_equal(dataset.get_data(), original_df)


if __name__ == "__main__":
    unittest.main()