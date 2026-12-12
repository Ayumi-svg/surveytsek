<p align="center">
  <img
    src="https://raw.githubusercontent.com/Ayumi-svg/surveytsek/main/assets/SurveyTsek Logo.svg"
    alt="SurveyTsek Banner"
    width="90%"
  />
</p>

# SurveyTsek

**SurveyTsek** is an object-oriented Python library for survey data validation and quality auditing. It helps students, researchers, and other users identify missing responses, duplicate records, invalid ratings, unexpected choices, incorrect text formats, and inconsistent (contradicting) answers across survey questions.

Instead of automatically deleting or correcting the responses, SurveyTsek will report the detected issues while preserving the original dataset. Users can review the results in a text summary or optionally export a highlighted Excel report.

## Overview

SurveyTsek provides reusable validation checks that can be configured for different survey datasets. Users choose which checks to run and what rules those checks should follow. The library then combines the findings into an `AuditReport`.

It is designed to help users inspect survey data **before proceeding with analysis**, without making corrections on their behalf.

## Features

**(1) Missing Value Detection** – Identifies missing, empty, and whitespace-only responses in selected columns.

**(2) Duplicate Response Detection** – Detects duplicate records based on a respondent ID or other selected key columns.

**(3) Rating Range Validation** – Checks numerical responses against a configured minimum, maximum, and decimal rule.

**(4) Allowed Choice Validation** – Flags answers that are not included in the permitted choices for a question.

**(5) Pattern Format Validation** – Uses a user-defined regular expression (regex) to check text formats, such as student IDs or reference numbers.

**(6) Conditional Consistency Validation** – Detects contradictory answers across related questions using user-defined conditions and required or forbidden answers.

**(7) Audit Report Generation** – Summarizes the number and types of issues found, including affected survey rows, columns, and explanations.

**(8) Highlighted Excel Export** – Optionally saves an `.xlsx` workbook with flagged responses highlighted in color and a separate worksheet listing the audit findings.

**(9) Dataset Preservation** – Validates responses without altering the original survey dataset.

## Object-Oriented Design

SurveyTsek demonstrates the following OOP concepts:

- **Encapsulation** – `SurveyDataset` stores a private copy of the DataFrame and returns copies through `get_data()`. Validation classes also maintain their own configuration.
- **Abstraction** – The abstract `BaseCheck` class defines the common `validate()` interface.
- **Inheritance** – All six validation check classes inherit from `BaseCheck`.
- **Polymorphism** – `SurveyAuditor` executes different check objects through the same `validate()` method.
- **Composition** – `SurveyAuditor` maintains a collection of validation checks, while `AuditReport` stores the detected `ValidationIssue` objects.
- **Dunder Methods** – The library includes methods such as `__len__()`, `__str__()`, and `__repr__()` for convenient object behavior.

The project currently contains **11 classes**: four core classes, one abstract base class, and six validation check classes. 
Also, to note, the Excel exporter is a separate function, and not an additional class.

## UML Class Diagram

This diagram shows SurveyTsek's 11 classes and their relationships.

![SurveyTsek UML Class Diagram](docs/SurveyTsek_UML_Class_Diagram.svg)

The editable diagram is available in [`docs/SurveyTsek_UML_Class_Diagram.drawio`](docs/SurveyTsek_UML_Class_Diagram.drawio).

## Project Structure

```text
SurveyTsek/
├── surveytsek/
│   ├── __init__.py
│   ├── auditor.py
│   ├── dataset.py
│   ├── export.py
│   ├── issues.py
│   ├── report.py
│   └── checks/
│       ├── __init__.py
│       ├── base.py
│       ├── missing.py
│       ├── duplicates.py
│       ├── rating.py
│       ├── choices.py
│       ├── pattern_format.py
│       └── conditional.py
├── examples/
│   └── sample_survey.csv
├── docs/
│   ├── SurveyTsek_UML_Class_Diagram.drawio
│   └── SurveyTsek_UML_Class_Diagram.svg
├── tests/
│   ├── test_auditor.py
│   ├── test_choices.py
│   ├── test_conditional.py
│   ├── test_dataset.py
│   ├── test_duplicates.py
│   ├── test_export.py
│   ├── test_issues.py
│   ├── test_missing.py
│   ├── test_pattern_format.py
│   ├── test_rating.py
│   └── test_report.py
├── .gitignore
├── demo.py
├── LICENSE
├── pyproject.toml
├── README.md
├── requirements.txt
└── setup.py
```

The `output/` folder is created when `demo.py` exports its Excel report. It is ignored by Git because it contains generated files.

## Installation

**Requirements:** Python 3.10 or newer. SurveyTsek uses `pandas` and `openpyxl`, which are installed as package dependencies.

### Install from PyPI (after publication)

Once SurveyTsek has been published to PyPI, users can install it in their own Python environment:

```bash
python -m pip install surveytsek
```

Users **do not need to clone this repository** to use an installed library.

### Install from the GitHub repository (development)

```bash
git clone https://github.com/Ayumi-svg/surveytsek.git
cd surveytsek
python -m pip install -e .
```

The editable installation makes local source-code changes available in the installed package. To install the listed development dependencies separately, use `python -m pip install -r requirements.txt`.

## Basic Usage

The example below uses the included sample survey. For your own research, replace the CSV path and configure the checks for your dataset's column names and rules.

```python
import pandas as pd

from surveytsek import SurveyAuditor, SurveyDataset
from surveytsek.checks import (
    AllowedChoiceCheck,
    ConditionalConsistencyCheck,
    DuplicateResponseCheck,
    MissingValueCheck,
    PatternFormatCheck,
    RatingRangeCheck,
)

# 1. Load survey
data = pd.read_csv("examples/sample_survey.csv", dtype={"respondent_id": str})
dataset = SurveyDataset(data)

# 2. Create the auditor and register six checks
auditor = SurveyAuditor()
auditor.add_check(MissingValueCheck([
    "overall_satisfaction", "would_recommend", "preferred_learning_mode"
]))
auditor.add_check(DuplicateResponseCheck(["respondent_id"]))
auditor.add_check(RatingRangeCheck("overall_satisfaction", 1, 5, allow_decimals=False))
auditor.add_check(AllowedChoiceCheck(
    "would_recommend", ["Yes", "No", "Maybe"], case_sensitive=False
))
auditor.add_check(PatternFormatCheck("respondent_id", r"STU-\d{3}"))
auditor.add_check(ConditionalConsistencyCheck(
    condition={"currently_employed": ["No"]},
    forbidden={"employment_status": ["Full-time", "Part-time"]},
    case_sensitive=False,
))

# 3. Run the audit and display the summary
report = auditor.run_audit(dataset)
print(report.get_summary())
```

**The checks are configurable.** For example, an ID format consisting of exactly 10 digits can be validated with `PatternFormatCheck("respondent_id", r"[0-9]{10}")`. You can also register more than one instance of a check to apply different rules.

## Optional Excel Audit Export

After generating an `AuditReport`, users can export the results to their preferred folder:

```python
from surveytsek.export import export_highlighted_excel

# Saves the report in a folder within the current working directory
export_highlighted_excel(dataset, report, "reports/survey_audit.xlsx")
```

The exporter creates the destination folder if it does not exist and saves an Excel workbook containing tabs, such as:

- **Survey Data** – A copy of the responses, with detected problem cells highlighted in light red.
- **Audit Issues** – A table with survey row numbers, Excel row numbers, check types, affected columns, and explanations.

Excel export is **optional**. Users can still access the text summary with `report.get_summary()` or retrieve issue objects through `report.get_issues()`. The source CSV and original `SurveyDataset` remain unchanged.

**Note:** Exporting again to the same filename replaces that output file. Close the workbook in Excel before running the export again if Windows is preventing it from being overwritten.

## Sample Dataset and Demonstration

The included `examples/sample_survey.csv` contains **24 fictional responses** to a *Student Learning Experience and Course Feedback Survey*. It includes intentional issues involving missing responses, duplicate IDs, out-of-range ratings, unexpected choices, incorrect ID formats, and inconsistent employment answers.

Run the complete demonstration from the repository's root folder:

```bash
python demo.py
```

For the current sample dataset, the demo performs **six checks** and reports **16 intentional data-quality issues**. It displays the summary in the terminal and creates `output/survey_audit.xlsx` with highlighted findings.

The number of issues reflects problems intentionally included in the sample data; it does not mean the software tests failed.

## Testing

SurveyTsek uses Python's built-in `unittest` framework to test its classes, validation rules, error handling, and Excel export.

Run all tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

Run an individual test file, for example:

```bash
python -m unittest discover -s tests -p "test_export.py" -v
```

The current development snapshot has **88 passing unit tests**, including five tests for the Excel exporter.

## Development Workflow

The project uses `main` for the reviewed version and `develop` for integrating and testing changes before a release. Individual feature branches were also used during development.

| Branch | Contributor / Purpose |
|---|---|
| `main` | Reviewed, stable version of SurveyTsek |
| `develop` | Shared integration branch for new features, tests, and documentation |
| `aria-dataset-report` | Aria: dataset, issues, and report components |
| `ashley-validation` | Ashley: original base, missing, and duplicate checks |
| `patrick-rating-choices-v2` | Patrick: rating and allowed-choice checks |
| `love-auditor` | Love: auditor and overall integration |

New changes are tested on `develop` before a Pull Request is created to merge them into `main`.

## Contributors

| Member | Role and Contributions |
|---|---|
| **Love Odarve** | Project Leader; `SurveyAuditor`, package integration, demo, Excel exporter, tests, and documentation |
| **Aria Deligero** | `SurveyDataset`, `ValidationIssue`, and `AuditReport` |
| **Ashley Vallejos** | `BaseCheck`, `MissingValueCheck`, `DuplicateResponseCheck`, `PatternFormatCheck`, and `ConditionalConsistencyCheck` |
| **Patrick Cagampang** | `RatingRangeCheck` and `AllowedChoiceCheck` |

## License

This project is licensed under the MIT License. 

See the [LICENSE](LICENSE) file for details.
