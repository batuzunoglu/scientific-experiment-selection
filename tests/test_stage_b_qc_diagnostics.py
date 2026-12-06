"""Analytic fixture checks for the frozen descriptive formulas."""
import unittest

from scripts.stage_b_qc_diagnostics import describe, raw_rms, spectrum_summary
from test_stage_b_qc_guard import fixture_manifest, fixture_provenance


class DiagnosticsTests(unittest.TestCase):
    def test_signed_full_grid_area_and_inclusive_long_wavelength_mean(self):
        linear = tuple(float(n - 100) for n in range(176))
        metrics = spectrum_summary(linear)
        self.assertAlmostEqual(metrics["signed_area"], -4375.0)
        self.assertAlmostEqual(metrics["baseline_mean"], 62.5)
        self.assertAlmostEqual(raw_rms((4.0,) * 176, (1.0,) * 176), 3.0)

    def test_exact_protocol_denominators_and_review_sensitivity(self):
        manifest = fixture_manifest()
        spectra = {p: {r["well"]: ((9.0 if r["qc"] == "review" else 1.0),) * 176
                       for r in entry["records"]} for p, entry in manifest.items()}
        report = describe(manifest, spectra, fixture_provenance())
        pairs = report["contrasts"]
        self.assertEqual({k: v["expected_pairs"] for k, v in pairs.items()}, {
            "exp3_same_level": 45, "exp3_same_species": 18,
            "exp3_exp5_acquisition": 12, "exp3_exp4_single_component": 6, "exp4_mixture": 253,
        })
        self.assertEqual(pairs["exp3_exp4_single_component"]["paired_change"]["distance"]["min"], -8.0)
        ref = report["groups"]["Exp4"]["mixture development"]
        self.assertEqual((ref["full"]["technical_pairs"], ref["include_only"]["technical_pairs"]), (69, 66))
        self.assertEqual(ref["include_only"]["valid_repeatability_groups"], 22)
        self.assertEqual(ref["full"]["technical_pair_range"], {"min": 0.0, "max": 8.0})
        self.assertEqual(ref["include_only"]["technical_pair_range"], {"min": 0.0, "max": 0.0})
        self.assertEqual(report["groups"]["Exp5"]["Ce–ARS blank"]["include_only"]["technical_pairs"], 10)
        self.assertEqual(report["exact_cross_plate_mixture_matches"],
                         {"Exp4–Exp5": 0, "Exp4–Exp7": 0, "Exp5–Exp7": 0})

    def test_blank_residual_uses_only_explicitly_evidenced_pairs_and_include_reference(self):
        manifest = fixture_manifest()
        spectra = {p: {r["well"]: ((2.0 if p == "Exp3" else 4.0),) * 176 for r in entry["records"]}
                   for p, entry in manifest.items()}
        for p, value in (("Exp3", 1.0), ("Exp5", 2.0)):
            for r in manifest[p]["records"]:
                if r["role"] == "Ce–ARS blank":
                    spectra[p][r["well"]] = ((value if r["qc"] == "include" else 100.0),) * 176
        provenance = fixture_provenance()
        result = describe(manifest, spectra, provenance)["matched_reagent_blank"]
        self.assertIsNone(result["residual"]["median"])
        self.assertEqual(result["raw_no_blank"]["median"], 2.0)
        provenance["blank_matches"]["TFA_5"] = {
            p: {"blank_condition": "CeARS fixture", "formulation_ref": "fabricated",
                "lot_ref": "fabricated", "timing_ref": "fabricated", "preparation_ref": "fabricated"}
            for p in ("Exp3", "Exp5")
        }
        result = describe(manifest, spectra, provenance)["matched_reagent_blank"]
        self.assertEqual(result["supported_pairs"], 1)
        self.assertEqual(result["raw_on_supported_pairs"]["median"], 2.0)
        self.assertEqual(result["residual"]["median"], 1.0)
