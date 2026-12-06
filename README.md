# SurveyTsek

**SurveyTsek** is an object-oriented Python library for survey data validation and quality auditing. It helps identify common data quality issues, such as missing responses, duplicate entries, invalid ratings, and answers outside permitted choices.

Instead of automatically modifying the original dataset, SurveyTsek generates an audit report that allows users to review detected issues before deciding what corrections are necessary.

(will finish writing this README once everything is settleddd..)

## Overview

SurveyTsek was developed as a practical tool for students, researchers, and other users who work with survey data. It provides reusable validation checks that help identify potential data quality problems before conducting further analysis.

The library focuses on detecting and reporting issues while preserving the original survey dataset.

## Features

**(1) Missing Value Detection** – Identifies unanswered questions, empty cells, and whitespace-only responses.

**(2) Duplicate Response Detection** – Identifies repeated responses based on selected respondent identifiers or key columns.

**(3) Rating Range Validation** – Checks whether numerical ratings fall within a specified range and follow configured decimal rules.

**(4) Allowed Choice Validation** – Identifies categorical responses that do not match the permitted choices.

**(5) Audit Report Generation** – Summarizes detected issues and provides details about affected rows and columns.

**(6) Dataset Preservation** – Keeps the original survey data unchanged during validation.

## Object-Oriented Design

SurveyTsek applies the following object-oriented programming principles:

- **Encapsulation** – Protects the stored survey dataset through controlled access and independent copies.
- **Abstraction** – Uses the abstract `BaseCheck` class to establish a common validation interface.
- **Inheritance** – Allows the four validation classes to inherit from `BaseCheck`.
- **Polymorphism** – Enables `SurveyAuditor` to execute different validation checks through their shared `validate()` method.

## UML Class Diagram

The UML class diagram illustrates the structure of SurveyTsek, including its main classes, inheritance relationships, and interactions between the auditor, validation checks, dataset, and audit report.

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
│   ├── surveytsek UML Diagram.png
│   └── surveytsek UML Diagram.mmd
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

The following example demonstrates how to load a survey dataset, initialize the auditor, register a validation check, and generate an audit report.

```python
import pandas as pd

from surveytsek import SurveyDataset, SurveyAuditor
from surveytsek.checks import MissingValueCheck

# Load the survey dataset.
data = pd.read_csv("examples/sample_survey.csv")
dataset = SurveyDataset(data)

# Initialize the auditor and register a check.
auditor = SurveyAuditor()
auditor.add_check(MissingValueCheck(["overall_satisfaction"]))

# Run the audit and display the results.
report = auditor.run_audit(dataset)
print(report.get_summary())
```

For a demonstration of all four available validation checks, see `demo.py`.

## Sample Dataset and Demonstration

SurveyTsek includes a sample dataset named `sample_survey.csv`, containing 24 fictional responses from a **Student Learning Experience and Course Feedback Survey**.

The dataset represents a university feedback survey about students' course satisfaction, recommendation preferences, and preferred learning modes.

It includes intentional data quality issues to demonstrate the library's validation capabilities, such as:

- Missing or unanswered responses
- Duplicate respondent identifiers
- Ratings outside the permitted range
- Invalid categorical choices

To run the demonstration:

```bash
python demo.py
```

The script loads the sample dataset, executes all four validation checks, and displays the generated audit report.

## Testing

SurveyTsek uses Python's built-in `unittest` framework for testing its classes and validation functionality.

To run all unit tests:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

To run an individual test file (let's say, for test_missing.py):

```bash
python -m unittest discover -s tests -p "test_missing.py" -v
```
## Development Workflow

SurveyTsek uses a Git branching workflow consisting of two main shared branches and four individual development branches.

### Branch Structure

| Branch | Assigned Member | Purpose |
|---|---|---|
| `main` | All contributors | Contains the stable and reviewed version of the project. |
| `develop` | Project Leader | Serves as the central integration branch for combining, testing, and reviewing contributions before release. |
| `aria-dataset-report` | Deligero | Development of dataset management, validation issues, and audit report components. |
| `ashley-validation` | Vallejos | Development of the base validation interface, missing value detection, and duplicate response detection. |
| `patrick-rating-choices-v2` | Cagampang | Development of rating range and allowed choice validation. |
| `love-auditor` | Odarve | Development of the SurveyAuditor class, package integration, and related project components. |

## Contributors

| Member | Role and Contributions |
|---|---|
| **Love Odarve** | Project Leader; `SurveyAuditor`, integration, and package configuration |
| **Aria Deligero** | `SurveyDataset`, `ValidationIssue`, and `AuditReport` |
| **Ashley Vallejos** | `BaseCheck`, `MissingValueCheck`, and `DuplicateResponseCheck` |
| **Patrick Cagampang** | `RatingRangeCheck` and `AllowedChoiceCheck` |

## License

This project is licensed under the MIT License. 

See the [LICENSE](LICENSE) file for details.
