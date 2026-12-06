# Author: Love Odarve
# Purpose: Initializes the main surveytsek package.
# Responsibility: Organizes the public imports so users can conveniently access the library's main classes.

from .dataset import SurveyDataset
from .issues import ValidationIssue
from .report import AuditReport
from .auditor import SurveyAuditor

__version__ = "0.1.0"

__all__ = [
    "SurveyDataset",
    "ValidationIssue",
    "AuditReport",
    "SurveyAuditor",
]
