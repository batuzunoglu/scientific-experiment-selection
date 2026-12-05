"""The proposed Stage B safeguards are exercised on fabricated workbooks only."""
from io import BytesIO
import unittest
from zipfile import ZipFile

from scripts import stage_b_qc_scope as scope
from test_audit_dataset_feasibility import cell, package, worksheet


def selected_book(path, *, invalid_selected=None, alias=None):
    header = '<row r="1">' + cell("C1", "A1") + "</row>"
    rows = []
    for i in range(2, 178):
        value = invalid_selected if i == 2 and invalid_selected else "0.125"
        rows.append(f'<row r="{i}"><c r="A{i}"><v>{350 + 2*(i-2)}</v></c>'
                    f'<c r="C{i}"><v>{value}</v></c>'
                    f'<c r="D{i}" t="s"><v>skip-before-decode</v></c></row>')
    package(path, {"Sheet1": worksheet(header + "".join(rows))}, locked_alias=alias)


class ScopedWorkbookTests(unittest.TestCase):
    def test_skips_excluded_columns_and_protected_sheet(self):
        fixture = BytesIO()
        selected_book(fixture)
        with ZipFile(fixture) as book:
            got = scope.read_selected_workbook(book, {"A1"})
        self.assertEqual(got, {"A1": (0.125,) * 176})

    def test_refuses_bad_selected_value_with_redacted_error(self):
        fixture = BytesIO()
        selected_book(fixture, invalid_selected="private-sentinel")
        with ZipFile(fixture) as book:
            with self.assertRaisesRegex(scope.AuditError, "numeric") as err:
                scope.read_selected_workbook(book, {"A1"})
        self.assertNotIn("private-sentinel", str(err.exception))

    def test_rejects_alias_before_reading_worksheet(self):
        fixture = BytesIO()
        selected_book(fixture, alias="worksheets/sheet1.xml")
        with ZipFile(fixture) as book:
            with self.assertRaisesRegex(scope.AuditError, "aliased"):
                scope.read_selected_workbook(book, {"A1"})

    def test_rejects_nonfinite_selected_value(self):
        fixture = BytesIO()
        selected_book(fixture, invalid_selected="inf")
        with ZipFile(fixture) as book:
            with self.assertRaisesRegex(scope.AuditError, "finite"):
                scope.read_selected_workbook(book, {"A1"})

    def test_frozen_manifest_comparison_catches_same_count_replacement(self):
        expected = {"Exp5": {"records": [{"well": "A1", "role": "acquisition"}]}}
        altered = {"Exp5": {"records": [{"well": "A2", "role": "fixed evaluation"}]}}
        scope.verify_frozen_manifest(expected, expected)
        with self.assertRaises(scope.AuditError):
            scope.verify_frozen_manifest(altered, expected)

    def test_rejects_alias_after_normalizing_package_target(self):
        fixture = BytesIO()
        selected_book(fixture, alias="worksheets/subdir/../sheet1.xml")
        with ZipFile(fixture) as book:
            with self.assertRaisesRegex(scope.AuditError, "aliased"):
                scope.read_selected_workbook(book, {"A1"})

    def test_same_plate_historical_flags_do_not_override_roles(self):
        sample = dict(experiment_id="Exp5", well="A1", master_role="individual_crossday",
                      condition_claim="TFA_10", historical_qc_status="include",
                      master_use_in_model="Yes")
        self.assertIsNone(scope.proposed_role(sample, set()))
        sample["condition_claim"] = "TFA_20"
        self.assertEqual(scope.proposed_role(sample, set()), "acquisition individual")
        self.assertIsNone(scope.proposed_role(sample, {("Exp5", "A1")}))
        sample.update(experiment_id="Exp6", master_role="external_mixture_test")
        self.assertIsNone(scope.proposed_role(sample, set()))

    def test_exp7_complete_vector_required_and_historical_scope_preserved(self):
        sample = dict(experiment_id="Exp7", well="A1", master_role="mixture_model_extension",
                      condition_claim="N42", historical_qc_status="include", master_use_in_model="Yes",
                      master_composition_ppm='{"TFA":"2","PFPA":"2","PFBA":"2","PFHxA":"2","PFOA":"2"}')
        self.assertIsNone(scope.proposed_role(sample, set()))
        sample["master_composition_ppm"] = sample["master_composition_ppm"][:-1] + ',"PFNA":"2"}'
        self.assertEqual(scope.proposed_role(sample, set()), "complete mixture development")
