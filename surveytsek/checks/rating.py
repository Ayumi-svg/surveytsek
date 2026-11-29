# Author: Patrick Cagampang
# Purpose: Validates numerical survey rating responses.
# Responsibility:
# - Check if ratings fall within the allowed range.
# - Support configurable rating scales.
# - Generate appropriate validation issues.
# Notes: Inherit from BaseCheck. Ayaw i-hardcode ang 1-5
# kay different surveys may use different rating scales.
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


class RatingCheck(BaseCheck):
    CHECK_TYPE = "rating_out_of_range"

    def __init__(
        self,
        column: str,
        min_rating: float,
        max_rating: float,
        allow_decimals: bool = True,
    ):
        if min_rating > max_rating:
            raise ValueError("min_rating cannot be greater than max_rating.")
        self.column = column
        self.min_rating = min_rating
        self.max_rating = max_rating
        self.allow_decimals = allow_decimals

    def _parse_numeric(self, value) -> float | None:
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
        issues: list[ValidationIssue] = []
        df = getattr(dataset, "df", getattr(dataset, "data", None))
        if df is None or self.column not in df.columns:
            return issues

        for idx, value in df[self.column].items():
            if pd.isna(value):
                continue

            row_num = int(idx) + 1 if isinstance(idx, (int, float)) else idx
            num_val = self._parse_numeric(value)
            if num_val is None:
                issues.append(
                    ValidationIssue(
                        check_type=self.CHECK_TYPE,
                        row_number=row_num,
                        columns=[self.column],
                        message=(
                            f"Value '{value}' in column '{self.column}' is not a valid "
                            f"{'number' if self.allow_decimals else 'integer'} rating."
                        ),
                    )
                )
                continue

            if num_val < self.min_rating or num_val > self.max_rating:
                issues.append(
                    ValidationIssue(
                        check_type=self.CHECK_TYPE,
                        row_number=row_num,
                        columns=[self.column],
                        message=(
                            f"Rating {value} in column '{self.column}' is outside allowed range "
                            f"[{self.min_rating}, {self.max_rating}]."
                        ),
                    )
                )

        return issues
