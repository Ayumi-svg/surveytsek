# Author: Patrick Cagampang
# Purpose: Tests numerical rating validation.
# Responsibility: Verify valid and invalid rating values,
# including configurable rating ranges.
# Notes: Test values within, below, and above the allowed range.





"""Unit tests for RatingRangeCheck."""

import unittest
import pandas as pd

from surveytsek.checks.rating import RatingRangeCheck
from surveytsek.dataset import SurveyDataset


class TestRatingRangeCheck(unittest.TestCase):
    """Test cases for RatingRangeCheck behavior and edge cases."""

    def test_valid_ratings_and_skips_missing_values(self) -> None:
        df = pd.DataFrame({"rating": [1, 3, 5, None, float("nan")]})
        dataset = SurveyDataset(df)
        check = RatingRangeCheck(column="rating", min_value=1, max_value=5)

        issues = check.validate(dataset)
        self.assertEqual(issues, [])

    def test_out_of_range_inclusive_boundaries(self) -> None:
        df = pd.DataFrame({"rating": [1, 0, 5, 6, -2.5]})
        dataset = SurveyDataset(df)
        check = RatingRangeCheck(column="rating", min_value=1, max_value=5)

        issues = check.validate(dataset)
        self.assertEqual(len(issues), 3)
        self.assertEqual([i.row_number for i in issues], [2, 4, 5])
        for issue in issues:
            self.assertEqual(issue.check_type, "rating_range")
            self.assertEqual(issue.columns, ["rating"])

    def test_non_numeric_and_decimal_rules(self) -> None:
        df = pd.DataFrame({"rating": [2, 2.5, "abc", True, 4]})
        dataset = SurveyDataset(df)
        check = RatingRangeCheck(
            column="rating",
            min_value=1,
            max_value=5,
            allow_decimals=False,
        )

        issues = check.validate(dataset)
        self.assertEqual(len(issues), 3)
        self.assertEqual([i.row_number for i in issues], [2, 3, 4])

    def test_one_based_row_numbering_with_custom_index(self) -> None:
        df = pd.DataFrame({"rating": [3, 9, 4]}, index=[100, 205, 310])
        dataset = SurveyDataset(df)
        check = RatingRangeCheck(column="rating", min_value=1, max_value=5)

        issues = check.validate(dataset)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].row_number, 2)

    def test_nonexistent_column_raises_value_error(self) -> None:
        df = pd.DataFrame({"other_col": [1, 2, 3]})
        dataset = SurveyDataset(df)
        check = RatingRangeCheck(column="rating", min_value=1, max_value=5)

        with self.assertRaises(ValueError):
            check.validate(dataset)

    def test_invalid_min_max_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            RatingRangeCheck(column="rating", min_value=5, max_value=1)

    def test_dataset_is_not_mutated(self) -> None:
        original_df = pd.DataFrame({"rating": [1, 7, "bad"]})
        dataset = SurveyDataset(original_df.copy())
        check = RatingRangeCheck(column="rating", min_value=1, max_value=5)

        _ = check.validate(dataset)
        pd.testing.assert_frame_equal(dataset.get_data(), original_df)


if __name__ == "__main__":
    unittest.main()