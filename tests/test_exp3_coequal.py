"""Fabricated records only for the source-only coequal runner."""
import copy
from importlib.util import find_spec
import unittest
from unittest.mock import patch

from scientific_experiment_selection import exp3_coequal as run
from scientific_experiment_selection.logo_plan import generate_logo_plan
from scientific_experiment_selection.raw_spectra import WELLS, _column
from test_exp3_eligibility import fixture


def candidate_fixture():
    rows = fixture()
    records = []
    for row in rows:
        well = row["physical_well"]
        col = _column(WELLS.index(well) + 3)
        fields = {
            "source_file": "Exp3 Plt3.xlsx",
            "raw_header_cell": col + "1",
            "raw_value_range": f"{col}2:{col}177",
        }
        row.update(fields)
        row["source_evidence"].update(raw_file=fields["source_file"], raw_header_cell=fields["raw_header_cell"],
                                      raw_value_range=fields["raw_value_range"], master_role="individual_crossday")
        if row["candidate_included"] and well not in {"D6", "D7"}:
            records.append({"well": well, "column": col, "role": "source individual",
                            "original_role": "individual_crossday", "original_partition": "individual_dataset",
                            "condition": row["condition_claim"], "source_model_use": "Yes", "qc": "include"})
    return rows, {"archive_file": run.WORKBOOK, "historical_sha256": "a" * 64,
                  "worksheet": "Sheet1", "records": records}


class Exp3CoequalTests(unittest.TestCase):
    def test_bind_exact_metadata_and_disjoint_logo(self):
        candidates, registration = candidate_fixture()
        eligible = run.bind_inputs(candidates, registration)
        self.assertEqual(len(eligible), 70)
        for fold in generate_logo_plan():
            train, target = run.fold_rows(fold, eligible, "identity")
            self.assertEqual(len({r["technical_replicate_group"] for r in train}), 17)
            self.assertEqual({r["technical_replicate_group"] for r in target}, {fold["validation_group_id"]})
            self.assertFalse({r["well"] for r in train} & {r["well"] for r in target})
            other, _ = run.fold_rows(fold, eligible, "concentration")
            self.assertEqual(len({r["technical_replicate_group"] for r in other}), 2)
            self.assertEqual({r["label_claim"] for r in other}, {fold["held_out_pfas"]})
        self.assertNotIn("D6", {r["well"] for r in eligible})

    def test_changed_registration_same_count_and_bad_metadata_fail(self):
        candidates, registration = candidate_fixture()
        for field, value in (("condition", "PFBA_5"), ("column", "ZZ"), ("qc", "review")):
            revised = copy.deepcopy(registration)
            revised["records"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                run.bind_inputs(candidates, revised)
        for field, value in (("archive_file", "raw/Exp8/other.xlsx"),
                             ("historical_sha256", "b" * 64), ("worksheet", "Other")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                run.bind_inputs(candidates, registration | {field: value})

    def test_group_weights_equal_total(self):
        rows = [{"technical_replicate_group": g} for g in ("a", "a", "b", "b", "b", "b")]
        weights = run.condition_weights(rows)
        self.assertEqual(sum(weights[:2]), 3)
        self.assertEqual(sum(weights[2:]), 3)

    def test_pooled_identity_metrics_and_condition_weights(self):
        rows = []
        for fold in generate_logo_plan():
            species = fold["held_out_pfas"]
            predictions = [species] if species != "TFA" else ["TFA", "PFPA"]
            rows.append({"species": species, "nominal_ppm": fold["held_out_concentration_ppm"],
                         "predictions": predictions})
        result = run.identity_scores(rows)
        self.assertAlmostEqual(result["balanced_accuracy"], 5.5 / 6)
        self.assertEqual(result["confusion"]["TFA"]["PFPA"], 1.5)
        self.assertAlmostEqual(result["macro_f1"], (2/3 + .8 + 4)/6)

    def test_concentration_equal_group_aggregation(self):
        rows = [{"species": fold["held_out_pfas"], "nominal_ppm": fold["held_out_concentration_ppm"],
                 "predictions": [fold["held_out_concentration_ppm"] + (2 if i % 3 == 0 else -1)] * (1 + i % 3)}
                for i, fold in enumerate(generate_logo_plan())]
        result = run.concentration_scores(rows)
        self.assertAlmostEqual(result["mae_ppm"], 4 / 3)
        self.assertAlmostEqual(result["rmse_ppm"], 2 ** .5)
        self.assertAlmostEqual(result["mean_signed_error_ppm"], 0)
        self.assertEqual(result["by_nominal_ppm"]["10"]["design"], "interpolation")

    @unittest.skipUnless(find_spec("sklearn"), "Optional pinned Logistic Regression environment")
    def test_weighted_scaler_sees_training_rows_only(self):
        _, trace = run.fit_predict("concentration", [(1.0,), (3.0,), (9.0,)], [5, 5, 20],
                                   [0.75, 0.75, 1.5], [(999.0,)])
        self.assertEqual(trace["scaler_mean"], [5.5])

    @unittest.skipUnless(find_spec("sklearn"), "Optional pinned Logistic Regression environment")
    def test_bad_transform_marks_arm_incomplete_and_preserves_other_task_results(self):
        candidates, registration = candidate_fixture()
        rows = run.bind_inputs(candidates, registration)
        spectra = {row["well"]: (1.0,) * 176 for row in rows}
        original = run.feature_rows

        def features(spectra, arm):
            if arm == "B":
                raise ValueError("fabricated invalid transform")
            return original(spectra, arm)

        with patch.object(run, "feature_rows", side_effect=features):
            summary, _ = run.evaluate(rows, spectra)
        self.assertEqual(summary["arms"]["B"]["identity"]["status"], "incomplete")
        self.assertEqual(summary["arms"]["B"]["identity"]["completed_fits"], 0)
        self.assertEqual(summary["arms"]["A"]["identity"]["completed_fits"], 18)
        self.assertEqual(summary["arms"]["A"]["concentration"]["completed_fits"], 18)
        self.assertAlmostEqual(summary["mean_reference"]["mae_ppm"], 25 / 3)
