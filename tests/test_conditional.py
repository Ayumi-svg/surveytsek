# Author: Ashley Vallejos

import unittest

import pandas as pd

from surveytsek.checks.base import BaseCheck
from surveytsek.checks.conditional import ConditionalConsistencyCheck
from surveytsek.dataset import SurveyDataset


def make_dataset(data: dict) -> SurveyDataset:
    """Turn a plain dictionary into a SurveyDataset, so each test stays short."""
    return SurveyDataset(pd.DataFrame(data))


def employment_check() -> ConditionalConsistencyCheck:
    """The example rule: if NOT employed, the status cannot be Full-time or Part-time."""
    return ConditionalConsistencyCheck(
        condition={"currently_employed": ["No"]},
        forbidden={"employment_status": ["Full-time", "Part-time"]},
    )


class TestConditionalConsistencyCheck(unittest.TestCase):
    """Tests for ConditionalConsistencyCheck. Row numbers are 1-based (first record = 1)."""

    def test_follows_the_base_check_interface(self):
        """ConditionalConsistencyCheck must be a kind of BaseCheck (inheritance)."""
        self.assertIsInstance(employment_check(), BaseCheck)

    def test_not_employed_but_full_time_is_reported(self):
        """The example: 'No' to employed but 'Full-time' status is a contradiction."""
        dataset = make_dataset({
            "currently_employed": ["Yes", "No", "No", "Yes"],
            "employment_status": ["Full-time", "Full-time", "Unemployed", "Part-time"],
        })
        issues = employment_check().validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [2])

    def test_consistent_answers_give_no_issues(self):
        """Nobody contradicts themselves, so validate() returns an empty list."""
        dataset = make_dataset({
            "currently_employed": ["Yes", "No"],
            "employment_status": ["Full-time", "Unemployed"],
        })
        self.assertEqual(employment_check().validate(dataset), [])

    def test_rule_only_applies_when_the_condition_matches(self):
        """'Yes' + 'Unemployed' is not judged, because this rule is only for 'No'."""
        dataset = make_dataset({
            "currently_employed": ["Yes", "Yes"],
            "employment_status": ["Unemployed", "Student"],
        })
        self.assertEqual(employment_check().validate(dataset), [])

    def test_issue_details_are_filled_in_correctly(self):
        """check_type, columns and message follow the team's issue format."""
        dataset = make_dataset({
            "currently_employed": ["No"],
            "employment_status": ["Full-time"],
        })
        issue = employment_check().validate(dataset)[0]

        self.assertEqual(issue.check_type, "conditional_consistency")
        self.assertEqual(issue.columns, ["currently_employed", "employment_status"])
        self.assertIn("currently_employed='No'", issue.message)
        self.assertIn("employment_status='Full-time'", issue.message)

    def test_required_answers_are_enforced(self):
        """When not employed, the status must be one of the allowed answers."""
        check = ConditionalConsistencyCheck(
            condition={"currently_employed": ["No"]},
            required={"employment_status": ["Unemployed", "Student", "Retired"]},
        )
        dataset = make_dataset({
            "currently_employed": ["No", "No", "Yes"],
            "employment_status": ["Student", "Full-time", "Full-time"],
        })
        issues = check.validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [2])

    def test_every_condition_column_must_match(self):
        """With two condition columns, the rule applies only when BOTH match."""
        check = ConditionalConsistencyCheck(
            condition={"employed": ["No"], "student": ["No"]},
            forbidden={"status": ["Full-time"]},
        )
        dataset = make_dataset({
            "employed": ["No", "No", "Yes"],
            "student": ["No", "Yes", "No"],
            "status": ["Full-time", "Full-time", "Full-time"],
        })
        issues = check.validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [1])

    def test_each_contradicting_column_gets_its_own_issue(self):
        """Two bad columns in the same row give two issues for that row."""
        check = ConditionalConsistencyCheck(
            condition={"employed": ["No"]},
            forbidden={"status": ["Full-time"], "hours": ["40+"]},
        )
        dataset = make_dataset({
            "employed": ["No"],
            "status": ["Full-time"],
            "hours": ["40+"],
        })
        issues = check.validate(dataset)
        self.assertEqual([issue.columns for issue in issues],
                         [["employed", "status"], ["employed", "hours"]])

    def test_missing_answers_are_skipped(self):
        """Blank answers are MissingValueCheck's job, so they cannot be contradictions."""
        dataset = make_dataset({
            "currently_employed": [None, "No", "No", "", "No"],
            "employment_status": ["Full-time", None, "", "Full-time", "Full-time"],
        })
        issues = employment_check().validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [5])

    def test_case_sensitivity_can_be_turned_off(self):
        """By default 'no' and 'No' differ. With case_sensitive=False they match."""
        dataset = make_dataset({
            "currently_employed": ["no", "NO"],
            "employment_status": ["FULL-TIME", "full-time"],
        })
        self.assertEqual(employment_check().validate(dataset), [])

        relaxed = ConditionalConsistencyCheck(
            condition={"currently_employed": ["No"]},
            forbidden={"employment_status": ["Full-time"]},
            case_sensitive=False,
        )
        issues = relaxed.validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [1, 2])

    def test_number_answers_work_too(self):
        """Answers can be numbers. 0 matches 0.0 when pandas stores a NaN column as float."""
        check = ConditionalConsistencyCheck(
            condition={"works": [0]},
            forbidden={"hours": [40]},
        )
        dataset = make_dataset({"works": [0, 1, None], "hours": [40, 40, 40]})
        issues = check.validate(dataset)
        self.assertEqual([issue.row_number for issue in issues], [1])

    def test_unknown_columns_raise_value_error(self):
        """A column in the rule that is not in the dataset is a mistake."""
        dataset = make_dataset({"currently_employed": ["No"], "employment_status": ["Student"]})
        wrong_condition = ConditionalConsistencyCheck(
            condition={"nope": ["No"]}, forbidden={"employment_status": ["Full-time"]})
        wrong_target = ConditionalConsistencyCheck(
            condition={"currently_employed": ["No"]}, forbidden={"nope": ["Full-time"]})
        for check in (wrong_condition, wrong_target):
            with self.assertRaises(ValueError):
                check.validate(dataset)

    def test_bad_constructor_input_raises_value_error(self):
        """The rule must be complete and well formed."""
        good = {"a": ["x"]}
        bad_inputs = [
            dict(condition={}, forbidden=good),                       # empty condition
            dict(condition="a", forbidden=good),                      # not a dict
            dict(condition={"a": "No"}, forbidden={"b": ["x"]}),      # text instead of a list
            dict(condition={"a": []}, forbidden={"b": ["x"]}),        # empty list
            dict(condition=good),                                     # no forbidden or required
            dict(condition=good, forbidden={"a": ["y"]}),             # column used twice
            dict(condition=good, forbidden={"b": ["x"]}, required={"b": ["y"]}),
            dict(condition=good, forbidden={"b": ["x"]}, case_sensitive="yes"),
        ]
        for kwargs in bad_inputs:
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    ConditionalConsistencyCheck(**kwargs)

    def test_properties_are_read_only_and_return_copies(self):
        """Encapsulation: nobody outside can change the rule inside the check."""
        check = employment_check()
        with self.assertRaises(AttributeError):
            check.condition = {}
        check.condition["currently_employed"].append("Maybe")
        check.forbidden["extra"] = ["x"]
        self.assertEqual(check.condition, {"currently_employed": ["No"]})
        self.assertEqual(check.forbidden, {"employment_status": ["Full-time", "Part-time"]})
        self.assertEqual(check.required, {})
        self.assertTrue(check.case_sensitive)

    def test_row_numbers_ignore_custom_dataframe_indices(self):
        """Row numbers count records from 1, whatever labels the DataFrame uses."""
        for index in ([50, 10, 99], ["a", "b", "c"], [0, 0, 0]):
            with self.subTest(index=index):
                table = pd.DataFrame({
                    "currently_employed": ["Yes", "No", "No"],
                    "employment_status": ["Full-time", "Full-time", "Student"],
                }, index=index)
                issues = employment_check().validate(SurveyDataset(table))
                self.assertEqual([issue.row_number for issue in issues], [2])

    def test_validate_does_not_change_the_dataset(self):
        """A check only reports problems. It must never edit the survey data."""
        table = pd.DataFrame({
            "currently_employed": ["No", "Yes"],
            "employment_status": ["Full-time", "Full-time"],
        })
        dataset = SurveyDataset(table)
        employment_check().validate(dataset)
        self.assertTrue(dataset.get_data().equals(table))


if __name__ == "__main__":
    unittest.main()