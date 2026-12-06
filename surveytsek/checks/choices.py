# Author: Patrick Cagampang
# Purpose: Validates categorical survey responses.
# Responsibility:
# - Check answers against permitted choices.
# - Identify invalid or unexpected categorical values.
# - Generate appropriate validation issues.
# Notes: Inherit from BaseCheck. Allow configurable answer choices depending on the survey.




"""Allowed choice validation check for SurveyTsek."""

import pandas as pd

from surveytsek.checks.base import BaseCheck
from surveytsek.dataset import SurveyDataset
from surveytsek.issues import ValidationIssue


class AllowedChoiceCheck(BaseCheck):
    """Validates that non-missing categorical responses match allowed_values."""

    CHECK_TYPE = "allowed_choice"

    def __init__(
        self,
        column: str,
        allowed_values: list | set | tuple,
        case_sensitive: bool = True,
    ) -> None:
        """Initialize the allowed choice check.

        Args:
            column: Name of the target categorical column.
            allowed_values: Collection of permitted response values.
            case_sensitive: Whether string matching should be case-sensitive.
        """
        self.column = column
        self.case_sensitive = case_sensitive
        if case_sensitive:
            self.allowed_values = set(allowed_values)
        else:
            self.allowed_values = {str(choice).lower() for choice in allowed_values}

    def _is_allowed(self, value) -> bool:
        """Check whether a single non-missing value is within allowed_values."""
        if self.case_sensitive:
            return value in self.allowed_values
        return str(value).lower() in self.allowed_values

    def validate(self, dataset: SurveyDataset) -> list[ValidationIssue]:
        """Validate choices in the target column using 1-based row positions.

        Args:
            dataset: SurveyDataset instance containing survey records.

        Returns:
            List of ValidationIssue objects for invalid choice values.

        Raises:
            ValueError: If the target column does not exist in the dataset.
        """
        issues: list[ValidationIssue] = []
        df = dataset.get_data()

        if self.column not in df.columns:
            raise ValueError(f"Column '{self.column}' does not exist in dataset.")

        for pos, value in enumerate(df[self.column].tolist(), start=1):
            if pd.isna(value):
                continue

            if not self._is_allowed(value):
                issues.append(
                    ValidationIssue(
                        check_type=self.CHECK_TYPE,
                        row_number=pos,
                        columns=[self.column],
                        message=f"Invalid choice '{value}' in column '{self.column}'",
                    )
                )

        return issues