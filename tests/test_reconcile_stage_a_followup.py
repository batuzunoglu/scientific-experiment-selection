"""A fabricated plan distinguishes explicit zeros, proposed zeros and execution."""
from copy import deepcopy
from decimal import Decimal
import json
import unittest

from scripts.reconcile_stage_a_followup import reconcile_exp7
from scripts.stage_b_qc_scope import AuditError, registered_path


class ReconciliationTests(unittest.TestCase):
    def test_archive_input_is_resolved_without_a_fixed_private_directory(self):
        self.assertEqual(
            registered_path({"fixture/new-layout/plan.xlsx": "synthetic-digest"}, "plan.xlsx"),
            "fixture/new-layout/plan.xlsx",
        )

    def test_archive_input_refuses_duplicate_or_outside_paths(self):
        for index in (
            {"a/plan.xlsx": "one", "b/plan.xlsx": "two"},
            {"../plan.xlsx": "one"},
            {"/placeholder/plan.xlsx": "one"},
        ):
            with self.subTest(index=index), self.assertRaises(AuditError):
                registered_path(index, "plan.xlsx")

    def test_plan_supported_value_does_not_overwrite_missing_or_explicit_zero(self):
        row = {
            "master_role": "mixture_model_extension", "master_partition": "mixture_development_extension",
            "condition_claim": "N42", "historical_qc_status": "review",
            "master_composition_ppm": json.dumps({"TFA": "5", "PFPA": "0", "PFBA": "0",
                                                  "PFHxA": "0", "PFOA": "0"}),
            "reported_as_executed": "review annotation only",
        }
        prior = {("Exp7", "A1"): row}
        plan = (
            {"A1": "N42"},
            {"N42": (18, (Decimal(5),) + (Decimal(0),) * 5, Decimal(5))},
        )
        before = deepcopy(prior)
        counts, proposed = reconcile_exp7(prior, plan)
        self.assertEqual(prior, before)
        self.assertEqual((counts["explicit_zero"], counts["missing_cells"],
                          counts["plan_zero_for_missing"], counts["recorded_execution_notes"]), (4, 1, 1, 1))
        self.assertEqual(len(proposed), 1)
        entry = proposed[0]
        self.assertEqual((entry["component"], entry["source_value"], entry["proposed_plan_value_ppm"]),
                         ("PFNA", None, "0"))
        self.assertIs(entry["execution_confirmed"], False)
        self.assertEqual(entry["historical_qc"], "review")
