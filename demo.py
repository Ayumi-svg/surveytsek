# Author: Love Odarve (Project Lead)
# Purpose: Demonstrates the complete surveytsek library.
# Responsibility:
# - Load the sample survey dataset.
# - Initialize the SurveyAuditor.
# - Execute all available validation checks.
# - Generate and display the audit report.

from pathlib import Path

import pandas as pd

from surveytsek import SurveyAuditor, SurveyDataset
from surveytsek.checks.missing import MissingValueCheck
from surveytsek.checks.duplicates import DuplicateResponseCheck
from surveytsek.checks.rating import RatingRangeCheck
from surveytsek.checks.choices import AllowedChoiceCheck


def main() -> None:
    """This should run four data quality checks on a student course feedback survey."""

    # 1. Load the sample survey.
    sample_path = Path(__file__).resolve().parent / "examples" / "sample_survey.csv"
    data = pd.read_csv(sample_path)
    dataset = SurveyDataset(data)

    # 2. Set up the validation checks.
    auditor = SurveyAuditor()
    auditor.add_check(MissingValueCheck([
        "overall_satisfaction", "would_recommend", "preferred_learning_mode"
    ]))
    auditor.add_check(DuplicateResponseCheck(["respondent_id"]))
    auditor.add_check(RatingRangeCheck("overall_satisfaction", 1, 5, allow_decimals=False))
    auditor.add_check(AllowedChoiceCheck(
        "would_recommend", ["Yes", "No", "Maybe"], case_sensitive=False
    ))

    # 3. Run the audit and show the results.
    report = auditor.run_audit(dataset)
    print("Survey: Student Learning Experience and Course Feedback")
    print(report.get_summary())


if __name__ == "__main__":
    main()