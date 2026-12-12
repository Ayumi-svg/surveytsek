# Author: Ashley Vallejos
# Purpose: Detects logically inconsistent responses across related survey columns based on researcher-defined rules.
# Example: Employment survey.

"""ConditionalConsistencyCheck: finds answers that contradict each other."""

import pandas as pd

from surveytsek.checks.base import BaseCheck
from surveytsek.dataset import SurveyDataset
from surveytsek.issues import ValidationIssue


class ConditionalConsistencyCheck(BaseCheck):
    """Finds rows where related answers across two or more columns contradict.

    It works like an if-then rule:
      * condition: the columns and answers that make the rule apply (ALL must match)
      * forbidden: answers that must NOT appear in other columns when it applies
      * required:  the only answers allowed in other columns when it applies

    Example: if currently_employed is 'No', employment_status must not be
    'Full-time'. Answers are compared exactly (no ranges like age < 18).
    Missing answers are skipped, because MissingValueCheck reports those.
    """

    CHECK_TYPE = "conditional_consistency"

    def __init__(self, condition: dict, forbidden: dict = None,
                 required: dict = None, case_sensitive: bool = True):
        """Save the rule.

        Each of condition, forbidden and required is a dict like
        {"column": ["answer1", "answer2"]}. At least one of forbidden or
        required is needed, and no column may be used in two of the three.
        Raises ValueError if the rule is incomplete or badly formed.
        """
        if not isinstance(case_sensitive, bool):
            raise ValueError("case_sensitive must be True or False")

        self._condition = self._clean_rule(condition, "condition")
        self._forbidden = self._clean_rule(forbidden or {}, "forbidden", allow_empty=True)
        self._required = self._clean_rule(required or {}, "required", allow_empty=True)

        if not self._forbidden and not self._required:
            raise ValueError("give at least one of forbidden or required")

        used = list(self._condition) + list(self._forbidden) + list(self._required)
        if len(used) != len(set(used)):
            raise ValueError("a column can only be used once across condition, forbidden and required")

        self._case_sensitive = case_sensitive
        self._condition_match = self._normalise(self._condition)
        self._forbidden_match = self._normalise(self._forbidden)
        self._required_match = self._normalise(self._required)

    # ---- read-only properties (they give copies, so the originals stay safe) ----
    @property
    def condition(self) -> dict:
        """The columns and answers that make the rule apply."""
        return {column: list(values) for column, values in self._condition.items()}

    @property
    def forbidden(self) -> dict:
        """The answers that must not appear when the rule applies."""
        return {column: list(values) for column, values in self._forbidden.items()}

    @property
    def required(self) -> dict:
        """The only answers allowed when the rule applies."""
        return {column: list(values) for column, values in self._required.items()}

    @property
    def case_sensitive(self) -> bool:
        """True if 'No' and 'no' are treated as different answers."""
        return self._case_sensitive

    # ---- private helpers ----
    @staticmethod
    def _clean_rule(rule, name: str, allow_empty: bool = False) -> dict:
        """Check one part of the rule and return a clean copy of it.

        Raises ValueError unless rule is a dict of column name -> non-empty
        list, tuple or set of answers.
        """
        if not isinstance(rule, dict):
            raise ValueError(f"{name} must be a dict like {{'column': ['answer']}}")
        if not rule and not allow_empty:
            raise ValueError(f"{name} cannot be empty")

        clean = {}
        for column, values in rule.items():
            if not isinstance(column, str) or not column.strip():
                raise ValueError(f"{name}: column names must be non-empty strings")
            if not isinstance(values, (list, tuple, set)) or len(values) == 0:
                raise ValueError(f"{name}: answers for '{column}' must be a non-empty list")
            ordered = sorted(values, key=str) if isinstance(values, set) else list(values)
            clean[column] = ordered
        return clean

    @staticmethod
    def _is_missing(value) -> bool:
        """Return True if the value is NaN/None, or text that is empty or only spaces."""
        if not pd.api.types.is_scalar(value):
            return False
        if pd.isna(value):
            return True
        return isinstance(value, str) and value.strip() == ""

    def _norm(self, value):
        """Make an answer ready for comparing (lowercase text if not case sensitive)."""
        return value if self._case_sensitive else str(value).lower()

    def _normalise(self, rule: dict) -> dict:
        """Return the rule with every answer made ready for comparing."""
        return {column: [self._norm(v) for v in values] for column, values in rule.items()}

    # ---- behaviour ----
    def validate(self, dataset: SurveyDataset) -> list[ValidationIssue]:
        """Report every answer that contradicts the rule, in row order.

        One issue is created for each contradicting column in each row.
        Raises ValueError if a column used in the rule is not in the dataset.
        """
        data = dataset.get_data()
        every_column = list(self._condition) + list(self._forbidden) + list(self._required)
        unknown = [column for column in every_column if column not in data.columns]
        if unknown:
            raise ValueError(f"column(s) not found in dataset: {unknown}")

        issues = []
        for row_number, row in enumerate(data.to_dict("records"), start=1):
            if not self._rule_applies(row):
                continue
            condition_text = ", ".join(f"{c}='{row[c]}'" for c in self._condition)

            for column, banned in self._forbidden_match.items():
                value = row[column]
                if not self._is_missing(value) and self._norm(value) in banned:
                    issues.append(self._make_issue(
                        row_number, column,
                        f"Inconsistent answers: {condition_text}, "
                        f"but {column}='{value}' is not allowed"))

            for column, allowed in self._required_match.items():
                value = row[column]
                if not self._is_missing(value) and self._norm(value) not in allowed:
                    issues.append(self._make_issue(
                        row_number, column,
                        f"Inconsistent answers: {condition_text}, but {column}='{value}' "
                        f"is not one of {self._required[column]}"))
        return issues

    def _rule_applies(self, row: dict) -> bool:
        """True if every condition column holds one of its trigger answers."""
        for column, triggers in self._condition_match.items():
            value = row[column]
            if self._is_missing(value) or self._norm(value) not in triggers:
                return False
        return True

    def _make_issue(self, row_number: int, column: str, message: str) -> ValidationIssue:
        """Build the issue, listing the condition columns plus the contradicting one."""
        return ValidationIssue(
            check_type=self.CHECK_TYPE,
            row_number=row_number,
            columns=list(self._condition) + [column],
            message=message,
        )