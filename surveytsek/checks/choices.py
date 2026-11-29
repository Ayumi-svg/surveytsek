# Author: Patrick Cagampang
# Purpose: Validates categorical survey responses.
# Responsibility:
# - Check answers against permitted choices.
# - Identify invalid or unexpected categorical values.
# - Generate appropriate validation issues.
# Notes: Inherit from BaseCheck. Allow configurable answer choices depending on the survey.
# wadadeng
import pandas as pd
from surveytsek.checks.base import BaseCheck
from surveytsek.issues import ValidationIssue


def _extract_dataframe(dataset) -> pd.DataFrame:
    if isinstance(dataset, pd.DataFrame):
        return dataset
    for attr in ("df", "data"):
        if hasattr(dataset, attr) and isinstance(getattr(dataset, attr), pd.DataFrame):
            return getattr(dataset, attr)
    if hasattr(dataset, "to_dataframe") and callable(dataset.to_dataframe):
        return dataset.to_dataframe()
    raise TypeError("Unsupported dataset object: expected DataFrame or SurveyDataset.")


class ChoicesCheck(BaseCheck):
    def __init__(self, column: str, allowed_choices: list | set | tuple, case_sensitive: bool = True):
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

    def validate(self, dataset) -> list[ValidationIssue]:
        df = _extract_dataframe(dataset)
        issues: list[ValidationIssue] = []

        if self.column not in df.columns:
            return issues

        for row_idx, value in df[self.column].items():
            if pd.isna(value):
                continue

            if not self._is_allowed(value):
                issues.append(
                    ValidationIssue(
                        row=row_idx,
                        column=self.column,
                        value=value,
                        message=f"Value '{value}' is not in allowed choices {sorted(self.allowed_choices, key=str)}",
                    )
                )

        return issues