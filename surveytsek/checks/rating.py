# Author: Patrick Cagampang
# Purpose: Validates numerical survey rating responses.
# Responsibility:
# - Check if ratings fall within the allowed range.
# - Support configurable rating scales.
# - Generate appropriate validation issues.
# Notes: Inherit from BaseCheck. Ayaw i-hardcode ang 1-5
# kay different surveys may use different rating scales.


"""Rating range validation check for SurveyTsek."""

import pandas as pd

from surveytsek.checks.base import BaseCheck
from surveytsek.dataset import SurveyDataset
from surveytsek.issues import ValidationIssue


class RatingRangeCheck(BaseCheck):
    """Validates that non-missing numeric ratings fall within [min_value, max_value]."""

    CHECK_TYPE = "rating_range"

    def __init__(
        self,
        column: str,
        min_value: float,
        max_value: float,
        allow_decimals: bool = True,
    ) -> None:
        """Initialize the rating range check.

        Args:
            column: Name of the target rating column.
            min_value: Minimum allowed rating (inclusive).
            max_value: Maximum allowed rating (inclusive).
            allow_decimals: Whether decimal ratings are permitted.
        """
        if min_value > max_value:
            raise ValueError("min_value cannot be greater than max_value.")
        self.column = column
        self.min_value = min_value
        self.max_value = max_value
        self.allow_decimals = allow_decimals

    def _parse_numeric(self, value) -> float | None:
        """Parse a rating value into a float if valid, otherwise return None."""
        if isinstance(value, bool):
            return None
        try:
            num = float(value)
        except (ValueError, TypeError):
            return None

        if pd.isna(num):
            return None

        if not self.allow_decimals and not num.is_integer():
            return None

        return num

    def validate(self, dataset: SurveyDataset) -> list[ValidationIssue]:
        """Validate ratings in the target column using 1-based row positions.

        Args:
            dataset: SurveyDataset instance containing survey records.

        Returns:
            List of ValidationIssue objects for invalid or out-of-range ratings.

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

            num_val = self._parse_numeric(value)
            if num_val is None:
                issues.append(
                    ValidationIssue(
                        check_type=self.CHECK_TYPE,
                        row_number=pos,
                        columns=[self.column],
                        message=(
                            f"Value '{value}' in column '{self.column}' is not a valid "
                            f"{'number' if self.allow_decimals else 'integer'} rating."
                        ),
                    )
                )
                continue

            if num_val < self.min_value or num_val > self.max_value:
                issues.append(
                    ValidationIssue(
                        check_type=self.CHECK_TYPE,
                        row_number=pos,
                        columns=[self.column],
                        message=(
                            f"Rating {value} in column '{self.column}' is outside allowed range "
                            f"[{self.min_value}, {self.max_value}]."
                        ),
                    )
                )

        return issues