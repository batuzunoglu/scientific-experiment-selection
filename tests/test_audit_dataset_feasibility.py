"""Regression cases using fabricated metadata and ZIP workbook fixtures only."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.sax.saxutils import escape
from zipfile import ZipFile

from scientific_experiment_selection.nes_protocol import CONDITIONS
from scripts import audit_dataset_feasibility as audit

SHEETS = ("Exp3", "Exp4", "Exp5", "Exp6", "Exp7")
WELLS = [f"{letter}{n}" for letter in "ABCDEFGH" for n in range(1, 13)]
FIELDS = ("experiment_id", "well", "sample_type", "spectrum_present", "condition_code",
          "qc_status", "use_in_model", "technical_replicate", "TFA_ppm", "PFHxA_ppm",
          "PFPA_ppm", "PFBA_ppm", "PFOA_ppm", "PFNA_ppm", "total_pfas_ppm")


def cell(address, value):
    return f'<c r="{address}" t="inlineStr"><is><t>{escape(str(value))}</t></is></c>'


def worksheet(body):
    return (
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{body}</sheetData></worksheet>'
    )


def package(path, sheets, *, locked_alias=None):
    """Write genuine routing XML. The protected worksheet and string table are poison."""
    spreadsheet_ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    office_ns = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    package_ns = "http://schemas.openxmlformats.org/package/2006/relationships"
    routing = list(sheets) + ["Exp8"]
    entries = []
    rels = []
    with ZipFile(path, "w") as book:
        for index, name in enumerate(routing, 1):
            target = f"worksheets/sheet{index}.xml"
            entries.append(f'<sheet name="{name}" sheetId="{index}" r:id="r{index}"/>')
            rels.append(
                f'<Relationship Id="r{index}" Type="{office_ns}/worksheet" '
                f'Target="{locked_alias if name == "Exp8" and locked_alias else target}"/>'
            )
            book.writestr("xl/" + target, sheets.get(name, "protected member must stay unread"))
        book.writestr("xl/workbook.xml", f'<workbook xmlns="{spreadsheet_ns}" xmlns:r="{office_ns}">'
                      f'<sheets>{"".join(entries)}</sheets></workbook>')
        book.writestr("xl/_rels/workbook.xml.rels",
                      f'<Relationships xmlns="{package_ns}">{"".join(rels)}</Relationships>')
        book.writestr("xl/sharedStrings.xml", "workbook-wide shared strings must stay unread")


def row_xml(index, values):
    return f'<row r="{index}">' + "".join(
        cell(f"{chr(65 + i)}{index}", value) for i, value in enumerate(values)
        if value is not None
    ) + "</row>"


def records():
    rows = {}
    for plate in SHEETS:
        rows[plate] = {well: dict(experiment_id=plate, well=well, sample_type="unused",
                                 spectrum_present="no", qc_status="unused", use_in_model="no")
                       for well in WELLS}
    for plate, repeats, excluded in (("Exp3", 4, {"D6", "D7"}), ("Exp5", 3, {"B7"})):
        remaining = [well for well in WELLS if well not in excluded]
        for code in CONDITIONS:
            species, level = code.split("_")
            reserved = len(excluded) if code == ("PFHxA_10" if plate == "Exp3" else "TFA_20") else 0
            wells, remaining = remaining[:repeats - reserved], remaining[repeats - reserved:]
            if reserved:
                wells += sorted(excluded)
            for i, well in enumerate(wells, 1):
                qc = ("review" if plate == "Exp3" else "exclude") if well in excluded else "include"
                rows[plate][well].update(
                    sample_type="individual", spectrum_present="yes", condition_code=code,
                    qc_status=qc, use_in_model="no" if qc == "exclude" else "yes",
                    technical_replicate=str(i), **{f"{species}_ppm": level},
                )
    for well, code, tfa, pfpa in (("A1", "M_a", "0", "5"), ("A2", "M_b", None, "5")):
        rows["Exp7"][well].update(sample_type="mixture", spectrum_present="yes",
                                 condition_code=code, qc_status="include", use_in_model="yes",
                                 technical_replicate="1", total_pfas_ppm="5", PFPA_ppm=pfpa,
                                 PFBA_ppm="0", PFHxA_ppm="0", PFOA_ppm="0", PFNA_ppm="0")
        if tfa is not None:
            rows["Exp7"][well]["TFA_ppm"] = tfa
    return rows


class AuditTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.master = self.base / "private-sentinel.xlsx"
        self.prior = self.base / "reconciliation.csv"
        self.rows = records()
        with self.prior.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(("experiment_id", "well", "numeric_points", "condition_claim",
                             "draft_mapping_review_status"))
            for plate, records_by_well in self.rows.items():
                for well, row in records_by_well.items():
                    writer.writerow((plate, well, 176 if row["spectrum_present"] == "yes" else 0,
                                     row.get("condition_code", ""), ""))
            handle.write('Exp8,not,a,valid,metadata,row,"\n')

    def make_master(self, *, override=None, locked_alias=None):
        sheets = {name: worksheet(row_xml(1, FIELDS) + "".join(
            row_xml(i, [row.get(f) for f in FIELDS])
            for i, row in enumerate(rows.values(), 2)
        )) for name, rows in self.rows.items()}
        if override is not None:
            sheets["Exp7"] = override
        package(self.master, sheets, locked_alias=locked_alias)

    def cli(self):
        return subprocess.run(
            [sys.executable, "-m", "scripts.audit_dataset_feasibility",
             "--master", str(self.master), "--reconciliation", str(self.prior)],
            text=True, capture_output=True, check=False,
        )

    def assert_rejected(self, result):
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, "")
        for private in ("private-sentinel", "Traceback", str(self.base)):
            self.assertNotIn(private, result.stderr)

    def test_routes_only_named_sheets(self):
        self.make_master()
        actual_read = ZipFile.read
        allowed = {"xl/workbook.xml", "xl/_rels/workbook.xml.rels",
                   *(f"xl/worksheets/sheet{i}.xml" for i in range(1, 6))}

        def guarded_read(workbook, name, *args, **kwargs):
            self.assertIn(name, allowed)
            return actual_read(workbook, name, *args, **kwargs)

        with patch.object(ZipFile, "read", guarded_read):
            self.assertEqual([(name, len(rows)) for name, rows in audit.read_sheets(self.master)],
                             [(name, 96) for name in SHEETS])

    def test_rejects_alias_to_protected_worksheet(self):
        self.make_master(locked_alias="worksheets/sheet5.xml")
        self.assert_rejected(self.cli())

    def test_refuses_shared_strings(self):
        self.make_master(override=worksheet('<row r="1"><c r="A1" t="s"><v>0</v></c></row>'))
        result = self.cli()
        self.assert_rejected(result)
        self.assertIn("shared-string", result.stderr)

    def test_presence_and_condition_mismatches_fail_closed(self):
        row = self.rows["Exp7"]["A1"]
        for key, value in (("spectrum_present", "no"), ("condition_code", "private-sentinel")):
            with self.subTest(key=key):
                prior = row[key]
                row[key] = value
                self.make_master()
                result = self.cli()
                self.assert_rejected(result)
                self.assertIn("condition or recorded presence", result.stderr)
                row[key] = prior

    def test_required_field_missing_or_malformed_is_redacted(self):
        row = self.rows["Exp7"]["A1"]
        for key, value in (("qc_status", None), ("technical_replicate", "private-sentinel"),
                           ("TFA_ppm", "private-sentinel")):
            with self.subTest(key=key):
                prior = row[key]
                row[key] = value
                self.make_master()
                self.assert_rejected(self.cli())
                row[key] = prior

    def test_deterministic_aggregate_preserves_zeros_missing_roles_and_exclusions(self):
        self.make_master()
        first, second = self.cli(), self.cli()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, second.stdout)
        result = json.loads(first.stdout)
        self.assertEqual(set(result), set(SHEETS))
        mixture = result["Exp7"]["mixture"]
        self.assertEqual((mixture["explicit_zero_cells"], mixture["missing_cells"],
                          mixture["complete_wells"]), (9, 1, 1))
        exp3 = result["Exp3"]["single_analyte"]["PFHxA_10"]
        exp5 = result["Exp5"]["single_analyte"]
        self.assertEqual((exp3["historical_pilot_role"], exp3["historical_primary"]), ("source", 2))
        self.assertEqual((exp5["TFA_20"]["historical_pilot_role"],
                          exp5["TFA_20"]["historical_primary"]), ("acquisition", 2))
        self.assertEqual((exp5["TFA_10"]["historical_pilot_role"],
                          exp5["TFA_10"]["historical_primary"]), ("fixed evaluation", 3))
        self.assertEqual(sum(x["historical_primary"] for x in exp5.values()
                             if x["historical_pilot_role"] == "fixed evaluation"), 18)
