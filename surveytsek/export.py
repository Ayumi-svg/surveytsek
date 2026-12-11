
# Author: Love Odarve (Project Lead)
# Purpose: Export our survey audit results to a highlighted Excel file.

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from surveytsek.dataset import SurveyDataset
from surveytsek.report import AuditReport


_HEADER_FILL = PatternFill("solid", fgColor="17365D")
_FLAG_FILL = PatternFill("solid", fgColor="FCE8E6")


def _write_value(cell, value) -> None:
    """Will write values safely and leave missing answers blank."""
    if pd.api.types.is_scalar(value) and pd.isna(value):
        cell.value = None
        return

    # Convert NumPy values to normal Python values
    if hasattr(value, "item") and callable(value.item):
        value = value.item()

    cell.value = value

    # Will make sure that survey text is not treated as an Excel formula
    if isinstance(value, str):
        cell.data_type = "s"


def _format_sheet(sheet, widths: list[int]) -> None:
    """Makes the Excel sheets easier to read."""
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.row_dimensions[1].height = 25

    for cell in sheet[1]:
        cell.fill = _HEADER_FILL
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(vertical="center")

    for number, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(number)].width = width


def export_highlighted_excel(dataset: SurveyDataset,
    report: AuditReport,
    filename: str | Path) -> Path:
    """Saves survey data and detected issues in a highlighted Excel file."""

    # 1. Checks if the provided inputs are valid
    if not isinstance(dataset, SurveyDataset):
        raise TypeError("dataset must be a SurveyDataset")

    if not isinstance(report, AuditReport):
        raise TypeError("report must be an AuditReport")

    if not isinstance(filename, (str, Path)):
        raise TypeError("filename must be a string or Path")

    path = Path(filename)

    if path.suffix.lower() != ".xlsx":
        raise ValueError("filename must end with .xlsx")

    # 2. Get a copy of the original survey and its issues
    frame = dataset.get_data()
    issues = report.get_issues()
    headers = list(frame.columns)

    column_positions = {column: position for position, column in enumerate(headers, start=1)}

    # 3. This will then check if the reported rows and columns exist
    for issue in issues:
        if not 1 <= issue.row_number <= len(frame):
            raise ValueError(f"Issue row {issue.row_number} is outside the dataset")

        unknown = [column for column in issue.columns if column not in column_positions]

        if unknown:
            raise ValueError(f"Issue refers to unknown column(s): {unknown}")

    # 4. Create our Excel workbook with two sheets
    workbook = Workbook()

    survey_sheet = workbook.active
    survey_sheet.title = "Survey Data"

    issues_sheet = workbook.create_sheet("Audit Issues")

    # 5. Copies the survey headers and responses
    for col, header in enumerate(headers, start=1):
        _write_value(survey_sheet.cell(1, col), str(header))

    for row, values in enumerate(frame.itertuples(index=False, name=None), start=2):
        for col, value in enumerate(values, start=1):
            _write_value(survey_sheet.cell(row, col), value)

    # 6. Prepares the Audit Issues sheet
    issue_headers = ["Survey Row",
        "Excel Row",
        "Check Type",
        "Columns",
        "Explanation"]

    for col, header in enumerate(issue_headers, start=1):
        _write_value(issues_sheet.cell(1, col), header)

    # 7. Will add each issue and highlight the affected cells
    for issue in issues:
        excel_row = issue.row_number + 1
        next_row = issues_sheet.max_row + 1

        details = [issue.row_number,
            excel_row,
            issue.check_type,
            ", ".join(issue.columns),
            issue.message]

        for col, value in enumerate(details, start=1):
            _write_value(issues_sheet.cell(next_row, col), value)

        # For the conditional checks, this should highlight the contradictory answer
        flagged_columns = (issue.columns[-1:]
            if issue.check_type == "conditional_consistency"
            else issue.columns)

        for column in flagged_columns:
            cell = survey_sheet.cell(excel_row, column_positions[column])

            cell.fill = _FLAG_FILL
            cell.font = Font(color="B42318", bold=True)

    # 8. Makes the sheets readable
    survey_widths = []

    for col_index, header in enumerate(headers):
        examples = [
            len(str(value))
            for value in frame.iloc[:50, col_index]
            if not (pd.api.types.is_scalar(value) and pd.isna(value))]

        width = min(46, max(16, len(str(header)) + 3, max(examples, default=0) + 2))
        survey_widths.append(width)

    _format_sheet(survey_sheet, survey_widths)
    _format_sheet(issues_sheet, [15, 14, 27, 38, 85])

    for row in issues_sheet.iter_rows(min_row=2):
        row[-1].alignment = Alignment(wrap_text=True, vertical="top")

    # 9. Saves the Excel file in the user's chosen location
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)

    return path