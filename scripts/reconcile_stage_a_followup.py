"""Stage A metadata reconciliation and local-only proposal output. No raw access."""
import argparse
from collections import Counter
import csv
from decimal import Decimal, DecimalException
from hashlib import sha256
from itertools import combinations
import json
import os
from math import comb
from pathlib import Path
import re
import sys
from zipfile import BadZipFile, ZipFile

from scientific_experiment_selection.nes_protocol import SPECIES
from scientific_experiment_selection.raw_label_join import EXCLUSIONS
from scripts.audit_dataset_feasibility import (
    AuditError, ET, NS, historical_metadata, require, worksheet_members,
)
from scripts.stage_b_qc_scope import (
    historical_vector, proposed_manifest, registered_path, verify_frozen_manifest,
)

PLAN_FILENAME = "PFCA_Mixture_Plate_Plan_RQ5_RQ8.xlsx"
EXP5_FILENAME = "exp5_well_metadata.csv"


def archive_digests(archive):
    """Read checksum records only. In particular do not hash raw exports."""
    with (archive / "SHA256SUMS").open() as handle:
        entries = [line.rstrip("\n").split(maxsplit=1) for line in handle if line.strip()]
    return {path: checksum for checksum, path in entries}


def check_metadata_source(source, expected):
    require(re.fullmatch(r"[0-9a-f]{64}", expected)
            and sha256(source.read_bytes()).hexdigest() == expected,
            "An authorized metadata source differs from its archive checksum.")


def exp7_plan(path):
    """Read the one Exp7 planning sheet. Numeric component cells are literal plan values."""
    with ZipFile(path) as book:
        sheet = ET.fromstring(book.read(worksheet_members(book, ("Plate Plan",))["Plate Plan"]))
    rows = {}
    for row in sheet.find(NS + "sheetData"):
        i = int(row.get("r"))
        if i not in range(5, 12) and i not in range(17, 42):
            continue
        values = {}
        for cell in row.findall(NS + "c"):
            col = re.fullmatch(r"([A-Z]+)[0-9]+", cell.get("r")).group(1)
            require(cell.find(NS + "f") is None and cell.get("t") != "s",
                    "A selected plan cell is not directly recorded.")
            value = cell.findtext(NS + "v")
            if cell.get("t") == "inlineStr":
                value = "".join(t.text or "" for t in cell.iter(NS + "t"))
            values[col] = value
        rows[i] = values
    require(rows[5]["A"] == "Row" and rows[17]["A"] == "ID"
            and tuple(rows[17][col] for col in "CDEFGH") == SPECIES
            and rows[17]["I"] == "Total", "Exp7 plan headings differ from the audited schema.")
    recipes = {}
    for i in range(18, 42):
        row = rows[i]
        code = row["A"]
        require(re.fullmatch(r"N[0-9]{2}", code) and code not in recipes, "Invalid Exp7 plan recipe ID.")
        values = tuple(Decimal(row[col]) for col in "CDEFGH")
        total = Decimal(row["I"])
        require(all(v.is_finite() and v >= 0 for v in values) and sum(values) == total,
                "A planned recipe's component values and total disagree.")
        recipes[code] = (i, values, total)
    layout = {}
    for i, letter in enumerate("ABCDEF", 6):
        require(rows[i]["A"] == letter, "Exp7 plan plate row differs from the audited schema.")
        for j, col in enumerate("BCDEFGHIJKLM", 1):
            codes = re.findall(r"\bN[0-9]{2}\b", rows[i][col] or "")
            require(len(codes) == 1 and codes[0] in recipes, "A planned mixture position is ambiguous.")
            layout[f"{letter}{j}"] = codes[0]
    require(Counter(layout.values()) == dict.fromkeys(recipes, 3),
            "The Exp7 plan no longer contains 24 triplicate mixture groups.")
    return layout, recipes


def reconcile_exp7(prior, plan):
    layout, recipes = plan
    counts = Counter(explicit_zero=0, recorded_plan_disagreement=0)
    missing_groups = set()
    proposed = []
    for (experiment, well), row in prior.items():
        if experiment != "Exp7" or row["master_role"] != "mixture_model_extension":
            continue
        code = row["condition_claim"]
        require(well in layout and layout[well] == code, "Exp7 planned and historical placement differs.")
        recipe_row, planned, total = recipes[code]
        original = historical_vector(row)
        counts["mixture_wells"] += 1
        counts["recorded_execution_notes"] += bool(row["reported_as_executed"])
        counts["wells_with_missing_fields"] += None in original
        counts["recorded_positive_sum_equals_plan_total"] += sum(v for v in original if v is not None) == total
        for species, existing, value in zip(SPECIES, original, planned):
            if existing is not None:
                counts["explicit_zero" if existing == 0 else "recorded_positive"] += 1
                counts["recorded_plan_disagreement"] += existing != value
                continue
            missing_groups.add(code)
            counts["missing_cells"] += 1
            counts["plan_zero_for_missing"] += value == 0
            proposed.append({
                "well": well, "condition": code, "component": species, "source_value": None,
                "proposed_plan_value_ppm": str(value), "recipe_row": recipe_row,
                "execution_confirmed": False, "disposition": "plan-only, pending review",
                "historical_role": row["master_role"], "historical_partition": row["master_partition"],
                "historical_qc": row["historical_qc_status"],
                "nominal_group": f"Exp7:{code}", "preparation_independence": "unknown",
            })
    counts["groups_with_missing_fields"] = len(missing_groups)
    require(counts["mixture_wells"] == len(layout), "Exp7 historical mixture coverage differs from plan.")
    return counts, proposed


def qc_evidence(prior, exp5_path):
    result = {}
    claims = ((Decimal("2.5"),) + (Decimal("1.5"),) * 5, (Decimal(5),) + (Decimal(1),) * 5)
    for experiment in ("Exp3", "Exp4", "Exp5", "Exp6"):
        counts = Counter()
        for (plate, _), row in prior.items():
            if plate != experiment or row["master_role"] != "qc":
                continue
            vector = historical_vector(row)
            positive = [s for s, v in zip(SPECIES, vector) if v is not None and v > 0]
            qc = row["historical_qc_status"]
            if row["condition_claim"] == "All6_QC":
                counts[f"All6 {qc}"] += 1
                require(vector == claims[0], "A historical All6 master claim differs.")
                alternate = 0
                for variant in json.loads(row["historical_variants"]):
                    composition = variant["composition_ppm"]
                    arr = tuple(Decimal(str(composition[s])) if composition.get(s) not in ("", None)
                                else None for s in SPECIES)
                    if arr == claims[1]:
                        alternate += 1
                counts["All6 wells with alternate metadata"] += alternate > 0
                counts["alternate lineage entries"] += alternate
            else:
                require(len(positive) == 1 and vector[SPECIES.index(positive[0])] == 10,
                        "An unanticipated single-PFAS QC claim needs review.")
                counts[f"{positive[0]} {qc}"] += 1
                counts["QC-action conflicts"] += row["draft_mapping_review_status"] == "QC_CONFLICT"
        result[experiment] = counts
    with exp5_path.open(newline="") as handle:
        rows = [r for r in csv.DictReader(handle)
                if r["experiment_id"] == "Exp5" and r["condition_code"] == "All6_QC"]
    result["Exp5 reconstructed CSV"] = {
        "claim_b_records": sum(tuple(Decimal(row[s.lower() + "_ppm"]) for s in SPECIES) == claims[1]
                               for row in rows),
        "records": len(rows),
        "reconstructed": sum(row["preparation_status"].lower() == "reconstructed" for row in rows),
    }
    return result


def qc_denominators(manifest, prior):
    aggregates = {}
    vectors = {}
    for experiment, entry in manifest.items():
        group_sizes = Counter((r["role"], r["condition"]) for r in entry["records"])
        include_sizes = Counter((r["role"], r["condition"]) for r in entry["records"] if r["qc"] == "include")
        vectors[experiment] = {historical_vector(prior[(experiment, r["well"])])
                               for r in entry["records"] if "mixture" in r["role"]}
        roles = {}
        for role in sorted({r["role"] for r in entry["records"]}):
            groups = [key for key in group_sizes if key[0] == role]
            roles[role] = {"wells": sum(group_sizes[k] for k in groups), "groups": len(groups),
                           "technical_pairs": sum(comb(group_sizes[k], 2) for k in groups),
                           "include_only_pairs": sum(comb(include_sizes[k], 2) for k in groups)}
        aggregates[experiment] = roles
    overlap = {f"{a}–{b}": len(vectors[a] & vectors[b]) for a, b in combinations(("Exp4", "Exp5", "Exp7"), 2)}
    source = {r["condition"] for r in manifest["Exp3"]["records"] if r["role"] == "source individual"}
    acquisition = {r["condition"] for r in manifest["Exp5"]["records"] if r["role"] == "acquisition individual"}
    cross = {
        "Exp3–Exp5 same individual condition": len(source & acquisition),
        "Exp3–Exp4 10 ppm single component": sum(
            code.endswith("_10") and tuple(Decimal(10) if code == f"{s}_10" else 0 for s in SPECIES)
            in vectors["Exp4"] for code in source
        ),
    }
    return aggregates, overlap, cross


def write_private(path, obj):
    payload = json.dumps(obj, indent=2, sort_keys=True) + "\n"
    # Exclusive owner-only creation keeps private proposals out of shared outputs.
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as handle:
        handle.write(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--reconciliation", type=Path, required=True)
    parser.add_argument("--private-output", type=Path, required=True, help="New owner-only local directory")
    parser.add_argument("--verify-frozen", type=Path, help="Existing private manifest to verify before regenerating")
    args = parser.parse_args()
    try:
        digests = archive_digests(args.archive)
        plan_source = registered_path(digests, PLAN_FILENAME)
        exp5_source = registered_path(digests, EXP5_FILENAME)
        for source in (plan_source, exp5_source):
            check_metadata_source(args.archive / source, digests[source])
        prior = historical_metadata(args.reconciliation)
        counts, proposals = reconcile_exp7(prior, exp7_plan(args.archive / plan_source))
        qc = qc_evidence(prior, args.archive / exp5_source)
        manifest = proposed_manifest(prior, EXCLUSIONS, digests)
        if args.verify_frozen is not None:
            verify_frozen_manifest(json.loads(args.verify_frozen.read_text()), manifest)
        denominators, matches, cross = qc_denominators(manifest, prior)
        args.private_output.mkdir(mode=0o700)
        write_private(args.private_output / "exp7-plan-supported-proposals.json", proposals)
        write_private(args.private_output / "stage-b-proposed-allowlist.json", manifest)
    except AuditError as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, KeyError, TypeError, ValueError, AttributeError, DecimalException,
            BadZipFile, ET.ParseError):
        print("The authorized Stage A metadata or private output did not match the required schema.", file=sys.stderr)
        return 1
    print(json.dumps({"exp7": counts, "qc": qc, "stage_b_denominators": denominators,
                      "exact_mixture_matches": matches, "nominal_individual_matches": cross}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
