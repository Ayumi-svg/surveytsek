# Author: Ashley Vallejos
# Purpose: Validates whether a response follows a user-defined text pattern using Regular Expressions (Regex).
# Example: Student ID validation.

"""PatternFormatCheck: finds text answers that do not follow a required format."""

import re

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