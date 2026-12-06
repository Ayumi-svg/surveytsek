# Author: Love Odarve
# Purpose: Tests the SurveyAuditor implementation.
# Responsibility:
# - Verify execution of validation checks.
# - Verify collection of validation findings.
# - Verify integration of the different components.

import unittest
import pandas as pd

from surveytsek.auditor import SurveyAuditor
from surveytsek.checks.base import BaseCheck
from surveytsek.dataset import SurveyDataset
from surveytsek.issues import ValidationIssue


class FakeCheck(BaseCheck):
    """This is a simple validation check used for testing."""

    def __init__(self, issues):
        """Will initialize the check with sample issues."""
        self._issues = issues
        self.received_dataset = None

    def validate(self, dataset: SurveyDataset) -> list[ValidationIssue]:
        """Will return the prepared issues."""
        self.received_dataset = dataset
        return self._issues


class TestSurveyAuditor(unittest.TestCase):
    """Will test the functionality of SurveyAuditor."""

    def setUp(self):
        """Will prepare a sample dataset and auditor."""
        data = pd.DataFrame({
            "respondent_id": ["R001", "R002", "R003"],
            "rating": [5, 4, 3]
        })

        self.dataset = SurveyDataset(data)
        self.auditor = SurveyAuditor()

    def test_audit_without_checks(self):
        """This should verify that an empty auditor produces an empty report."""
        report = self.auditor.run_audit(self.dataset)
        summary = report.get_summary()

        self.assertEqual(report.get_issue_count(), 0)
        self.assertIn("Total survey records: 3", summary)
        self.assertIn("Validation checks performed: 0", summary)
        self.assertIn("No issues found.", summary)

    def test_runs_multiple_checks(self):
        """This should also verify that multiple checks are executed and combined."""
        issue1 = ValidationIssue(
            "fake_check", 1, ["rating"], "First sample issue"
        )

        issue2 = ValidationIssue(
            "fake_check", 2, ["rating"], "Second sample issue"
        )

        check1 = FakeCheck([issue1])
        check2 = FakeCheck([issue2])

        self.auditor.add_check(check1)
        self.auditor.add_check(check2)

        report = self.auditor.run_audit(self.dataset)
        summary = report.get_summary()

        self.assertEqual(report.get_issue_count(), 2)
        self.assertIn("Validation checks performed: 2", summary)
        self.assertIn("First sample issue", summary)
        self.assertIn("Second sample issue", summary)

        self.assertIs(check1.received_dataset, self.dataset)
        self.assertIs(check2.received_dataset, self.dataset)

    def test_rejects_invalid_check(self):
        """This will verify that invalid objects cannot be registered."""
        with self.assertRaises(TypeError):
            self.auditor.add_check("not a check")


if __name__ == "__main__":
    unittest.main()