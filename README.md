<!-- Author: Love Odarve (Project Leader), pero pwede ramo mag add pud sa README if gusto ninyo -->

# SurveyTsek

**SurveyTsek** is an object-oriented Python library designed for survey data validation and quality auditing. It identifies common data quality issues in survey datasets, including missing responses, duplicate entries, invalid rating values, and answers outside permitted choices.

Instead of automatically modifying the original dataset, SurveyTsek generates an audit report that allows users to review detected issues before deciding what corrections or data-cleaning procedures are necessary.

## Project Overview

SurveyTsek was developed to provide a practical and reusable tool for checking survey responses before they are used for statistical analysis, research, or other data-related activities.

It is intended for Data Science students, researchers, and other users who regularly work with survey datasets. The library uses object-oriented programming to organize its validation checks and reporting processes.

## Features

- **Missing Value Detection** – Identifies unanswered questions, empty cells, and whitespace-only responses.
- **Duplicate Response Detection** – Identifies repeated survey records based on selected respondent identifiers or key columns.
- **Rating Range Validation** – Checks whether numerical ratings fall within a specified range and follow the configured decimal rules.
- **Allowed Choice Validation** – Identifies categorical responses that do not match the permitted choices.
- **Audit Report Generation** – Summarizes detected issues and provides details about affected rows and columns.
- **Dataset Preservation** – Keeps the original survey data unchanged during validation.

## Object-Oriented Design

SurveyTsek applies the following object-oriented programming principles:

- **Encapsulation** – The `SurveyDataset` class maintains a protected copy of the original dataset and provides controlled access to its data.
- **Abstraction** – The abstract `BaseCheck` class establishes a common validation interface for all checking classes.
- **Inheritance** – The four validation classes inherit from `BaseCheck`.
- **Polymorphism** – The `SurveyAuditor` executes different validation checks through their shared `validate()` method.

## UML Class Diagram

The following diagram presents the class structure and relationships of SurveyTsek, including its main components, validation classes, and reporting process.

![SurveyTsek UML Class Diagram](docs/surveytsek%20UML%20Diagram.png)

## Project Structure

```text
SurveyTsek/
│
├── surveytsek/
│   ├── __init__.py
│   ├── auditor.py
│   ├── dataset.py
│   ├── issues.py
│   ├── report.py
│   │
│   └── checks/
│       ├── __init__.py
│       ├── base.py
│       ├── missing.py
│       ├── duplicates.py
│       ├── rating.py
│       └── choices.py
│
├── examples/
│   └── sample_survey.csv
│
├── docs/
│   └── surveytsek UML Diagram.png
│
├── tests/
│   ├── test_auditor.py
│   ├── test_choices.py
│   ├── test_dataset.py
│   ├── test_duplicates.py
│   ├── test_issues.py
│   ├── test_missing.py
│   ├── test_rating.py
│   └── test_report.py
│
├── demo.py
├── README.md
├── requirements.txt
├── setup.py
└── LICENSE
```

## Installation

**Requirements:**
- Python 3.10 or newer
- pandas

Clone the repository:

```bash
git clone https://github.com/Ayumi-svg/surveytsek.git
cd surveytsek
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Install SurveyTsek in editable mode:

```bash
pip install -e .
```

## Basic Usage

The following example demonstrates how to load a survey dataset, register validation checks, and generate an audit report.

```python
import pandas as pd

from surveytsek import SurveyAuditor, SurveyDataset
from surveytsek.checks import (
    MissingValueCheck,
    DuplicateResponseCheck,
    RatingRangeCheck,
    AllowedChoiceCheck,
)

# Load the survey dataset.
data = pd.read_csv("examples/sample_survey.csv")
dataset = SurveyDataset(data)

# Initialize the auditor.
auditor = SurveyAuditor()

# Register the validation checks.
auditor.add_check(MissingValueCheck([
    "overall_satisfaction",
    "would_recommend",
    "preferred_learning_mode"
]))

auditor.add_check(DuplicateResponseCheck(["respondent_id"]))

auditor.add_check(RatingRangeCheck(
    "overall_satisfaction",
    min_value=1,
    max_value=5,
    allow_decimals=False
))

auditor.add_check(AllowedChoiceCheck(
    "would_recommend",
    ["Yes", "No", "Maybe"],
    case_sensitive=False
))

# Run the audit and display the report.
report = auditor.run_audit(dataset)
print(report.get_summary())
```

## Sample Dataset and Demonstration

SurveyTsek includes a sample dataset named `sample_survey.csv`, containing 24 fictional responses from a Student Learning Experience and Course Feedback Survey.

The dataset includes intentional data quality issues to demonstrate the library's four validation checks.

To run the demonstration:

```bash
python demo.py
```

The script loads the sample survey, executes all four validation checks, and displays the generated audit report.

## Testing

SurveyTsek uses Python's built-in `unittest` framework for its unit tests.

To run all tests:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

To run an individual test file:

```bash
python -m unittest discover -s tests -p "test_missing.py" -v
```

## Contributors

- **Love Odarve** – Project Leader; SurveyAuditor implementation, integration, and package configuration.
- **Aria Deligero** – SurveyDataset, ValidationIssue, and AuditReport implementation.
- **Ashley Vallejos** – BaseCheck, MissingValueCheck, and DuplicateResponseCheck implementation.
- **Patrick Cagampang** – RatingRangeCheck and AllowedChoiceCheck implementation.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.