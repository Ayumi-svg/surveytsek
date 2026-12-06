# Author: Love Odarve
# Purpose: Coordinates the overall surveytsek auditing process.
# Responsibility:
# - Manage the available validation checks.
# - Execute checks on the survey dataset.
# - Collect and organize validation results.
# - Coordinate report generation.

from surveytsek.checks.base import BaseCheck
from surveytsek.dataset import SurveyDataset
from surveytsek.issues import ValidationIssue
from surveytsek.report import AuditReport


class SurveyAuditor:
    """This will manage validation checks and will generate survey audit reports."""

    def __init__(self) -> None:
        """Will initialize the auditor with an empty list of checks."""
        self._checks: list[BaseCheck] = []

    def add_check(self, check: BaseCheck) -> None:
        """Will register a validation check in the auditor.

        Args:
            check: This is a validation check that inherits from BaseCheck.

        Raises:
            TypeError: If the provided object is not a BaseCheck.
        """
        if not isinstance(check, BaseCheck):
            raise TypeError("check must be an instance of BaseCheck.")

        self._checks.append(check)

    def run_audit(self, dataset: SurveyDataset) -> AuditReport:
        """Will execute all registered validation checks on a dataset.

        Args:
            dataset: The survey dataset to validate.

        Will return:
            AuditReport: A report containing the collected issues, total number of survey records, and checks performed.
        """
        all_issues: list[ValidationIssue] = []

        for check in self._checks:
            issues = check.validate(dataset)
            all_issues.extend(issues)

        report = AuditReport(
            issues=all_issues,
            total_rows=len(dataset),
            checks_run=len(self._checks)
        )

        return report