"""End-to-end checks using invented workbooks, manifests and approval proofs."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scientific_experiment_selection.nes_protocol import ACQUISITION, CONDITIONS, SPECIES
from scientific_experiment_selection.raw_label_join import EXCLUSIONS
from scientific_experiment_selection.raw_spectra import WELLS, _column
from scripts import stage_b_qc_guard as guard
from test_audit_dataset_feasibility import cell, package, worksheet


def encode(document):
    return json.dumps(document, sort_keys=True).encode()


def digest(payload):
    return sha256(payload).hexdigest()


def fixture_manifest():
    designs = {
        "Exp3": [("source individual", "individual_crossday", "individual_dataset", c, 2 if i == 0 else 4)
                 for i, c in enumerate(CONDITIONS)]
                + [("Ce–ARS blank", "blank", "blank", "CeARS fixture", 6),
                   ("water blank", "blank", "blank", "water fixture", 3)],
        "Exp4": [("mixture development", "mixture_training", "mixture_train", f"M{i:02d}", 3)
                 for i in range(1, 25) if i != 23]
                + [("Ce–ARS blank", "blank", "blank", "CeARS fixture", 4)],
        "Exp5": [("acquisition individual", "individual_crossday", "individual_dataset", c, 2 if i == 0 else 3)
                 for i, c in enumerate(ACQUISITION)]
                + [("mixture replacement", "mixture_training_replacement", "mixture_train", "M23", 3),
                   ("Ce–ARS blank", "blank", "blank", "CeARS fixture", 6)],
        "Exp7": [("complete mixture development", "mixture_model_extension", "mixture_development_extension", "N98", 3),
                 ("Ce–ARS blank", "qc_only", "qc", "CeARS fixture", 6)],
    }
    manifest = {}
    for experiment, plan in designs.items():
        coordinates = ((well, _column(index)) for index, well in enumerate(WELLS, 3)
                       if (experiment, well) not in EXCLUSIONS)
        records = []
        for role, original, partition, condition, count in plan:
            for replica in range(count):
                well, col = next(coordinates)
                review = ((experiment == "Exp4" and condition == "M01" and replica > 0)
                          or (experiment in {"Exp5", "Exp7"} and "blank" in role and replica == 0))
                records.append({"well": well, "column": col, "role": role, "original_role": original,
                                "original_partition": partition, "condition": condition,
                                "source_model_use": "No" if "blank" in role else "Yes",
                                "qc": "review" if review else "include"})
        manifest[experiment] = {"archive_file": f"fixtures/{experiment} Plt{experiment[3:]}.xlsx", "worksheet": "Sheet1",
                                "records": records}
    return manifest


def fixture_provenance():
    return {"archive_revision": "a" * 40, "reconciliation_revision": "b" * 40,
            "reconciliation_sha256": "c" * 64,
            "exp4_single_component": {f"{s}_10": f"M{i:02d}" for i, s in enumerate(SPECIES, 1)},
            "blank_matches": {}}


def workbook(records, *, alias=None, problem=None):
    stream = BytesIO()
    first = records[0]["column"]
    excluded = next(_column(i) for i in range(3, 99) if all(r["column"] != _column(i) for r in records))
    headers = []
    for record in records:
        col = record["column"]
        if col == first and problem == "shared header":
            headers.append(f'<c r="{col}1" t="s"><v>masked-header</v></c>')
        elif col == first and problem == "wrong header":
            headers.append(cell(col + "1", "wrong-fixture"))
        else:
            headers.append(cell(col + "1", record["well"]))
    rows = ['<row r="1">' + "".join(headers) + "</row>"]
    for row in range(2, 178):
        wave = 350 + 2 * (row - 2) + (problem == "wrong grid" and row == 2)
        cells = [f'<c r="A{row}"><v>{wave}</v></c>']
        for record in records:
            col = record["column"]
            if col == first and row == 2 and problem == "missing cell":
                continue
            value = "nan" if col == first and row == 2 and problem == "nonfinite" else "1.25"
            entry = f'<c r="{col}{row}"><v>{value}</v></c>'
            cells.append(entry)
            if col == first and row == 2 and problem == "duplicate cell":
                cells.append(entry)
        cells.append(f'<c r="{excluded}{row}" t="s"><v>excluded-sentinel</v></c>')
        rows.append(f'<row r="{row}">' + "".join(cells) + "</row>")
    package(stream, {"Sheet1": worksheet("".join(rows))}, locked_alias=alias)
    return stream.getvalue()


class GuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name) / "approved-fixture"
        (cls.root / "fixtures").mkdir(parents=True)
        cls.candidate = fixture_manifest()
        for entry in cls.candidate.values():
            payload = workbook(entry["records"])
            (cls.root / entry["archive_file"]).write_bytes(payload)
            entry["historical_sha256"] = digest(payload)
        cls.provenance = encode(fixture_provenance())

    def setUp(self):
        self.manifest = deepcopy(self.candidate)
        self.snapshot = encode(self.manifest)

    def approval(self, manifest=None, provenance=None, root=None):
        return guard.StageBApproval(str(root or self.root), digest(manifest or self.snapshot),
                                    digest(provenance or self.provenance), guard.ACCESS_MODEL)

    def run_guard(self, *, current=None, approval=None, provenance=None, root=None, verifier=None):
        approval = approval or self.approval()
        approved_message = approval.signing_bytes()
        return guard.run_stage_b(
            root or self.root, current or self.snapshot, provenance or self.provenance,
            approval=approval, proof=b"invented-proof",
            verify_approval=verifier or (lambda msg, proof: msg == approved_message and proof == b"invented-proof"),
        )

    def test_accepts_exact_scope_and_emits_only_aggregate_diagnostics(self):
        aggregate = self.run_guard()
        self.assertEqual(aggregate["integrity"]["selected_records"], 205)
        pairs = aggregate["contrasts"]["exp3_exp5_acquisition"]
        self.assertEqual((pairs["expected_pairs"], pairs["full"]["valid_pairs"], pairs["full"]["distance"]["median"]),
                         (12, 12, 0.0))
        blank = aggregate["matched_reagent_blank"]
        self.assertEqual((blank["expected_pairs"], blank["supported_pairs"], blank["residual"]["median"]), (12, 0, None))
        output = encode(aggregate)
        for private in (b"approved-fixture", b"excluded-sentinel", b"historical_sha256", b"TFA_5"):
            self.assertNotIn(private, output)

    def test_no_approval_or_verifier_defaults_to_deny_without_io(self):
        with patch.object(guard, "_archive_bytes", side_effect=AssertionError("unexpected open")):
            with self.assertRaisesRegex(guard.AuditError, "approval"):
                guard.run_stage_b(self.root, self.snapshot, self.provenance)
            with self.assertRaisesRegex(guard.AuditError, "approval"):
                self.run_guard(verifier=lambda *_: False)

    def test_manifest_substitution_and_provenance_or_root_changes_are_rejected_before_io(self):
        plate = self.manifest["Exp7"]["records"]
        available = next((well, _column(i)) for i, well in enumerate(WELLS, 3)
                         if not any(row["well"] == well for row in plate))
        plate[0]["well"], plate[0]["column"] = available
        with patch.object(guard, "_archive_bytes", side_effect=AssertionError("unexpected open")):
            for kwargs in ({"current": encode(self.manifest)}, {"provenance": b"{}"}, {"root": self.root.parent}):
                with self.subTest(change=list(kwargs)), self.assertRaises(guard.AuditError):
                    self.run_guard(**kwargs)

    def test_trusted_approval_still_cannot_enable_protected_scope_or_traversal(self):
        for plate, field, value in (("Exp5", "condition", "TFA_10"), ("Exp7", "role", "external_test"),
                                    ("Exp7", "column", "ZZ"), ("Exp7", "archive_file", "../outside.xlsx"),
                                    ("Exp7", "worksheet", "Exp8"), ("Exp7", "experiment", "Exp8")):
            altered = deepcopy(self.manifest)
            if field == "experiment":
                altered[value] = altered.pop(plate)
            elif field in {"archive_file", "worksheet"}:
                altered[plate][field] = value
            else:
                altered[plate]["records"][0][field] = value
            raw = encode(altered)
            with self.subTest(field=field), patch.object(guard, "_archive_bytes", side_effect=AssertionError("unexpected open")):
                with self.assertRaises(guard.AuditError):
                    self.run_guard(current=raw, approval=self.approval(manifest=raw))

    def test_duplicate_json_cannot_be_approved(self):
        raw = b'{"Exp3":null,' + self.snapshot[1:]
        with patch.object(guard, "_archive_bytes", side_effect=AssertionError("unexpected open")):
            with self.assertRaisesRegex(guard.AuditError, "duplicate"):
                self.run_guard(current=raw, approval=self.approval(manifest=raw))

    def test_wrong_file_digest_fails_before_any_numeric_decoder(self):
        entry = self.manifest["Exp7"]
        entry["historical_sha256"] = "0" * 64
        raw = encode(self.manifest)
        with patch.object(guard, "decode_selected_wells", side_effect=AssertionError("unexpected decode")):
            with self.assertRaisesRegex(guard.AuditError, "digest"):
                self.run_guard(current=raw, approval=self.approval(manifest=raw))

    def test_refuses_symlink_root_directory_and_leaf(self):
        with TemporaryDirectory() as tmp:
            box = Path(tmp)
            for mode in ("root", "directory", "file"):
                root = box / mode
                if mode == "root":
                    root.symlink_to(self.root, target_is_directory=True)
                else:
                    root.mkdir()
                    if mode == "directory":
                        (root / "fixtures").symlink_to(self.root / "fixtures", target_is_directory=True)
                    else:
                        (root / "fixtures").mkdir()
                        for entry in self.manifest.values():
                            name = entry["archive_file"]
                            (root / name).symlink_to(self.root / name)
                with self.subTest(mode=mode), self.assertRaises(guard.AuditError) as error:
                    self.run_guard(root=root, approval=self.approval(root=root))
                self.assertNotIn(str(root), str(error.exception))

    def test_malformed_selected_workbooks_fail_with_redacted_errors(self):
        entry = self.manifest["Exp3"]
        path = self.root / entry["archive_file"]
        original = path.read_bytes()
        self.addCleanup(path.write_bytes, original)
        for problem in ("alias", "shared header", "wrong header", "duplicate cell", "missing cell", "nonfinite", "wrong grid"):
            payload = workbook(entry["records"], problem=problem,
                               alias="worksheets/sheet1.xml" if problem == "alias" else None)
            path.write_bytes(payload)
            entry["historical_sha256"] = digest(payload)
            raw = encode(self.manifest)
            with self.subTest(problem=problem), self.assertRaises(guard.AuditError) as error:
                self.run_guard(current=raw, approval=self.approval(manifest=raw))
            for private in ("masked-header", "wrong-fixture", str(path)):
                self.assertNotIn(private, str(error.exception))

    def test_approval_proof_cannot_be_reused_with_a_new_claim(self):
        verified = self.approval().signing_bytes()
        changed = self.approval(provenance=b"{}")
        with patch.object(guard, "_archive_bytes", side_effect=AssertionError("unexpected open")):
            with self.assertRaisesRegex(guard.AuditError, "approval"):
                self.run_guard(approval=changed, provenance=b"{}",
                               verifier=lambda msg, proof: msg == verified and proof == b"invented-proof")

    def test_blank_evidence_cannot_omit_preparation_provenance(self):
        provenance = fixture_provenance()
        provenance["blank_matches"]["TFA_5"] = {
            p: {"blank_condition": "CeARS fixture", "formulation_ref": "invented",
                "timing_ref": "invented", "lot_ref": "invented"} for p in ("Exp3", "Exp5")
        }
        altered = encode(provenance)
        with patch.object(guard, "_archive_bytes", side_effect=AssertionError("unexpected open")):
            with self.assertRaisesRegex(guard.AuditError, "preparation"):
                self.run_guard(provenance=altered, approval=self.approval(provenance=altered))

    def test_final_workbook_grid_is_verified_before_decoding_any_selected_well(self):
        entry = self.manifest["Exp7"]
        path = self.root / entry["archive_file"]
        original = path.read_bytes()
        self.addCleanup(path.write_bytes, original)
        payload = workbook(entry["records"], problem="wrong grid")
        path.write_bytes(payload)
        entry["historical_sha256"] = digest(payload)
        raw = encode(self.manifest)
        with patch.object(guard, "decode_selected_wells", side_effect=AssertionError("premature well decode")):
            with self.assertRaisesRegex(guard.AuditError, "grid"):
                self.run_guard(current=raw, approval=self.approval(manifest=raw))
