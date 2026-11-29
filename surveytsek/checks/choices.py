# Author: Patrick Cagampang
# Purpose: Validates categorical survey responses.
# Responsibility:
# - Check answers against permitted choices.
# - Identify invalid or unexpected categorical values.
# - Generate appropriate validation issues.
# Notes: Inherit from BaseCheck. Allow configurable answer choices depending on the survey.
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

        def __repr__(self):
            return (
                f"ValidationIssue(check_type={self.check_type!r}, "
                f"row_number={self.row_number!r}, columns={self.columns!r}, "
                f"message={self.message!r})"
            )


try:
    from surveytsek.checks.base import BaseCheck
except ImportError:
    class BaseCheck:
        def validate(self, dataset):
            raise NotImplementedError


class ChoicesCheck(BaseCheck):
    CHECK_TYPE = "invalid_choice"

    def __init__(
        self,
        column: str,
        allowed_choices: list | set | tuple,
        case_sensitive: bool = True,
    ):
        self.column = column
        self.case_sensitive = case_sensitive
        if case_sensitive:
            self.allowed_choices = set(allowed_choices)
        else:
            self.allowed_choices = {str(choice).lower() for choice in allowed_choices}

    def _is_allowed(self, value) -> bool:
        if self.case_sensitive:
            return value in self.allowed_choices
        return str(value).lower() in self.allowed_choices

    def validate(self, dataset: SurveyDataset) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        df = getattr(dataset, "df", getattr(dataset, "data", None))
        if df is None or self.column not in df.columns:
            return issues

        for idx, value in df[self.column].items():
            if pd.isna(value):
                continue

            if not self._is_allowed(value):
                row_num = int(idx) + 1 if isinstance(idx, (int, float)) else idx
                issues.append(
                    ValidationIssue(
                        check_type=self.CHECK_TYPE,
                        row_number=row_num,
                        columns=[self.column],
                        message=f"Invalid choice '{value}' in column '{self.column}'",
                    )
                )

        return issues