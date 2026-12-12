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
from surveytsek.export import export_highlighted_excel
from surveytsek.checks import (AllowedChoiceCheck,
    ConditionalConsistencyCheck,
    DuplicateResponseCheck,
    MissingValueCheck,
    PatternFormatCheck,
    RatingRangeCheck)

def main() -> None:
    """Run the six validation checks and display the results."""

    # 1. Load our sample survey data
    sample_path = Path(__file__).resolve().parent / "examples" / "sample_survey.csv"
    data = pd.read_csv(sample_path)
    dataset = SurveyDataset(data)

    # 2. Create our auditor
    auditor = SurveyAuditor()

    # 3. Check for missing survey responses
    auditor.add_check(MissingValueCheck(["overall_satisfaction", "would_recommend", "preferred_learning_mode"]))

    # 4. Check for duplicate respondent IDs
    auditor.add_check(DuplicateResponseCheck(["respondent_id"]))

    # 5. Check if the ratings are within 1 to 5
    auditor.add_check(RatingRangeCheck("overall_satisfaction", 1, 5, allow_decimals=False))

    # 6. Check if the answers follow our allowed choices
    auditor.add_check(AllowedChoiceCheck("would_recommend", ["Yes", "No", "Maybe"], case_sensitive=False))

    # 7. Check if student IDs follow the STU-001 format
    auditor.add_check(PatternFormatCheck("respondent_id", r"STU-\d{3}"))

    # 8. Check if related employment answers are consistent
    # Students who answered "No" should not have a paid employment status
    auditor.add_check(ConditionalConsistencyCheck(condition={"currently_employed": ["No"]},
        forbidden={"employment_status": ["Full-time", "Part-time"]},
        case_sensitive=False))

    # 9. Run all six checks on our dataset
    report = auditor.run_audit(dataset)

    # 10. Display our audit results
    print("Survey: Student Learning Experience and Course Feedback")
    print(report.get_summary())

    # 11. Export our audit results to Excel with highlighted issues
    output_path = (Path(__file__).resolve().parent / "output" / "survey_audit.xlsx")

    export_highlighted_excel(dataset, report, output_path)

    print(f"Highlighted Excel report saved to: {output_path}")

if __name__ == "__main__":
    main()