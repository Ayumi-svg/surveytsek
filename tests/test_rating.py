# Author: Patrick Cagampang
# Purpose: Tests numerical rating validation.
# Responsibility: Verify valid and invalid rating values,
# including configurable rating ranges.
# Notes: Test values within, below, and above the allowed range.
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

from surveytsek.checks.rating import RatingCheck


class TestRatingCheck(unittest.TestCase):
    def test_valid_ratings_no_issues(self):
        df = pd.DataFrame({"rating": [1, 3, 5, None]})
        dataset = SurveyDataset(df)
        check = RatingCheck(column="rating", min_rating=1, max_rating=5)

        issues = check.validate(dataset)
        self.assertEqual(issues, [])

    def test_out_of_range_ratings_detected(self):
        df = pd.DataFrame({"rating": [1, 0, 4, 6]})
        dataset = SurveyDataset(df)
        check = RatingCheck(column="rating", min_rating=1, max_rating=5)

        issues = check.validate(dataset)
        self.assertEqual(len(issues), 2)
        self.assertEqual(issues[0].check_type, RatingCheck.CHECK_TYPE)
        self.assertEqual(issues[0].row_number, 2)
        self.assertEqual(issues[0].columns, ["rating"])
        self.assertEqual(issues[1].row_number, 4)

    def test_non_numeric_and_decimal_rules(self):
        df = pd.DataFrame({"rating": [2, 2.5, "abc", 4]})
        dataset = SurveyDataset(df)
        check = RatingCheck(
            column="rating",
            min_rating=1,
            max_rating=5,
            allow_decimals=False,
        )

        issues = check.validate(dataset)
        self.assertEqual(len(issues), 2)
        self.assertEqual(issues[0].row_number, 2)
        self.assertEqual(issues[1].row_number, 3)

    def test_invalid_min_max_raises_value_error(self):
        with self.assertRaises(ValueError):
            RatingCheck(column="rating", min_rating=5, max_rating=1)


if __name__ == "__main__":
    unittest.main()