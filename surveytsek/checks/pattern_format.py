# Author: Ashley Vallejos
# Purpose: Validates whether a response follows a user-defined text pattern using Regular Expressions (Regex).
# Example: Student ID validation.

"""PatternFormatCheck: finds text answers that do not follow a required format."""

import re

import pandas as pd

from surveytsek.checks.base import BaseCheck
from surveytsek.dataset import SurveyDataset
from surveytsek.issues import ValidationIssue


class PatternFormatCheck(BaseCheck):
    """Checks that the answers in one column follow a format written as a regex.

    The WHOLE answer must match the pattern, so 'STU-2026-001x' fails even if
    the pattern has no ^ and $. Missing answers (empty, NaN or only spaces) are
    skipped, because MissingValueCheck already reports those. Numbers are
    checked as text, so 2026001 is read as '2026001'.
    """

    CHECK_TYPE = "pattern_format"

    def __init__(self, column: str, pattern):
        """Save the column and the format it must follow.

        pattern can be a string like r"^STU-\\d{4}-\\d{3}$" or a compiled regex.
        Raises ValueError for an empty column name, an empty or invalid pattern.
        """
        if not isinstance(column, str) or not column.strip():
            raise ValueError("column must be a non-empty string")

        if isinstance(pattern, re.Pattern):
            if not isinstance(pattern.pattern, str):
                raise ValueError("pattern must be a text pattern, not a bytes pattern")
            regex = pattern
        elif isinstance(pattern, str) and pattern:
            try:
                regex = re.compile(pattern)
            except re.error as error:
                raise ValueError(f"pattern is not a valid regular expression: {error}") from error
        else:
            raise ValueError("pattern must be a non-empty string or a compiled regex")

        self._column = column
        self._regex = regex

    @property
    def column(self) -> str:
        """The column being checked."""
        return self._column

    @property
    def pattern(self) -> str:
        """The regular expression the answers must match, as text."""
        return self._regex.pattern

    @staticmethod
    def _is_missing(value) -> bool:
        """Return True if the value is NaN/None, or text that is empty or only spaces."""
        if not pd.api.types.is_scalar(value):
            return False
        if pd.isna(value):
            return True
        return isinstance(value, str) and value.strip() == ""

    @staticmethod
    def _to_text(value) -> str:
        """Turn an answer into text. A whole-number float like 101.0 becomes '101'."""
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

    def validate(self, dataset: SurveyDataset) -> list[ValidationIssue]:
        """Report every answer that does not match the pattern, in row order.

        Raises ValueError if the column is not in the dataset.
        """
        data = dataset.get_data()
        if self._column not in data.columns:
            raise ValueError(f"column not found in dataset: '{self._column}'")

        issues = []
        for row_number, value in enumerate(data[self._column].tolist(), start=1):
            if self._is_missing(value):
                continue                     # missing answer: not our job
            if self._regex.fullmatch(self._to_text(value)) is None:
                issues.append(ValidationIssue(
                    check_type=self.CHECK_TYPE,
                    row_number=row_number,
                    columns=[self._column],
                    message=(f"Value '{value}' in column '{self._column}' "
                             f"does not match the required format {self._regex.pattern}"),
                ))
        return issues