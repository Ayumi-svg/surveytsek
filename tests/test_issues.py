# Author: Aria Deligero
# Purpose: Tests the ValidationIssue implementation.
# Responsibility: Verify issue creation, attributes,
# and consistent representation of detected problems.
# Notes: Follow the agreed ValidationIssue structure.

import unittest

from surveytsek.issues import ValidationIssue


class TestValidationIssue(unittest.TestCase):

    def test_issue_creation(self):
        issue = ValidationIssue(
            check_type="missing",
            row_number=1,
            columns=["rating"],
            message="Rating is missing"
        )

        self.assertEqual(issue.check_type, "missing")
        self.assertEqual(issue.row_number, 1)
        self.assertEqual(issue.columns, ["rating"])
        self.assertEqual(issue.message, "Rating is missing")

    def test_issue_string_representation(self):
        issue = ValidationIssue(
            check_type="rating_range",
            row_number=2,
            columns=["rating"],
            message="Rating is outside the allowed range"
        )

        expected = (
            "rating_range at row 2 "
            "(columns: rating): Rating is outside the allowed range"
        )

        self.assertEqual(str(issue), expected)

    def test_rejects_zero_based_row_number(self):
        with self.assertRaises(ValueError):
            ValidationIssue(
                check_type="missing",
                row_number=0,
                columns=["rating"],
                message="Rating is missing"
            )

    def test_rejects_negative_row_number(self):
        with self.assertRaises(ValueError):
            ValidationIssue(
                check_type="missing",
                row_number=-1,
                columns=["rating"],
                message="Rating is missing"
            )

    def test_rejects_invalid_check_type(self):
        with self.assertRaises(TypeError):
            ValidationIssue(
                check_type=123,
                row_number=1,
                columns=["rating"],
                message="Rating is missing"
            )

    def test_rejects_invalid_columns(self):
        with self.assertRaises(TypeError):
            ValidationIssue(
                check_type="missing",
                row_number=1,
                columns="rating",
                message="Rating is missing"
            )

    def test_rejects_invalid_message(self):
        with self.assertRaises(TypeError):
            ValidationIssue(
                check_type="missing",
                row_number=1,
                columns=["rating"],
                message=123
            )


if __name__ == "__main__":
    unittest.main()
