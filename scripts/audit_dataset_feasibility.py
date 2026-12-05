"""Aggregate Issue #50 metadata for Exp3–Exp7. Run as a module from the repo root."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, DecimalException
from hashlib import sha256
from itertools import chain
import json
from pathlib import Path
from posixpath import normpath
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from scientific_experiment_selection.nes_protocol import ACQUISITION, CONDITIONS, HOLDOUT, SPECIES
from scientific_experiment_selection.raw_label_join import EXCLUSIONS

ALLOWED = ("Exp3", "Exp4", "Exp5", "Exp6", "Exp7")
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


class AuditError(Exception):
    """A metadata check failed. Messages contain no source values."""


def require(condition, message):
    if not condition:
        raise AuditError(message)


def worksheet_members(book, allowed):
    """Read package routing only and reject aliases before opening worksheets."""
    workbook = ET.fromstring(book.read("xl/workbook.xml"))
    sheets = workbook.find(NS + "sheets")
    relationships = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
    routes = defaultdict(list)
    for relation in relationships:
        routes[relation.get("Id")].append(relation)
    members = {}
    for sheet in sheets:
        name = sheet.get("name")
        if name not in allowed:
            continue
        matches = routes[sheet.get(REL + "id")]
        require(name not in members and len(matches) == 1, "Ambiguous selected worksheet name or relationship.")
        relation = matches[0]
        member = normpath((Path("xl") / relation.get("Target")).as_posix()).lstrip("/")
        require(relation.get("TargetMode") != "External"
                and re.fullmatch(r"xl/worksheets/sheet[0-9]+\.xml", member),
                "A selected worksheet is outside the workbook package.")
        members[name] = member
    require(set(members) == set(allowed) and len(set(members.values())) == len(allowed),
            "The selected worksheets do not have distinct worksheet members.")
    for sheet in sheets:
        if sheet.get("name") not in allowed:
            for relation in routes[sheet.get(REL + "id")]:
                target = relation.get("Target")
                require(target is None or normpath((Path("xl") / target).as_posix()).lstrip("/")
                        not in members.values(),
                        "A selected worksheet member is aliased by an out-of-scope worksheet.")
    return members


def read_sheets(source):
    with ZipFile(source) as book:
        members = worksheet_members(book, ALLOWED)
        for experiment in ALLOWED:
            sheet = ET.fromstring(book.read(members[experiment]))
            rows = []
            for row in sheet.find(NS + "sheetData").findall(NS + "row"):
                values = {}
                for cell in row.findall(NS + "c"):
                    col = re.fullmatch(r"([A-Z]+)[0-9]+", cell.get("r")).group(1)
                    value = cell.findtext(NS + "v")
                    require(cell.get("t") != "s",
                            "A selected cell needs the workbook-wide shared-string table.")
                    if cell.get("t") == "inlineStr":
                        value = "".join(t.text or "" for t in cell.iter(NS + "t"))
                    if value is not None and value != "":
                        values[col] = value
                if values:
                    rows.append(values)
            header_index = next(i for i, row in enumerate(rows)
                                if {"experiment_id", "well", "sample_type"} <= set(row.values()))
            header, *records = rows[header_index:]
            yield experiment, [{header[col]: val for col, val in row.items()} for row in records]


def category(row):
    sample_type = row["sample_type"].lower().replace("_", " ")
    if "mixture" in sample_type.split():
        return "mixture"
    return {
        "individual": "individual",
        "blank": "blank",
        "qc": "qc",
        "unused": "unused",
    }.get(sample_type, "unclassified")


def composition(row):
    return tuple(
        Decimal(row[species + "_ppm"]) if species + "_ppm" in row else None
        for species in SPECIES
    )


def blank_type(row):
    code = row["condition_code"].lower()
    if re.search(r"ce.?ars", code):
        return "nominal Ce–ARS"
    if re.search(r"water|^di(?:_|$)", code):
        return "nominal water"
    return "other or unknown"


def historical_metadata(path):
    # Select on the line's experiment prefix before parsing a CSV record.
    prefixes = tuple(exp + "," for exp in ALLOWED)
    with path.open(newline="") as source:
        header = next(source)
        lines = (line for line in source if line.startswith(prefixes))
        selected = csv.DictReader(chain((header,), lines))
        rows = {}
        for row in selected:
            key = (row["experiment_id"], row["well"])
            require(None not in row and key not in rows, "Historical metadata structure differs.")
            rows[key] = row
    require(len(rows) == 480, "Historical metadata does not cover 480 allowlisted locations.")
    return rows


def mixture_summary(groups):
    vectors = []
    for rows in groups.values():
        variants = {composition(row) for row in rows}
        require(len(variants) == 1, "A mixture condition has conflicting master vectors.")
        vectors.append(variants.pop())

    complete = [vector for vector in vectors if None not in vector]
    supports = [
        tuple(species for species, value in zip(SPECIES, vector) if value is not None and value > 0)
        for vector in vectors
    ]
    rows = [row for members in groups.values() for row in members]
    totals = Counter()
    incomplete = 0
    missing_cells = 0
    explicit_zeros = 0
    complete_use = 0
    for members in groups.values():
        claim = {Decimal(row["total_pfas_ppm"]) for row in members}
        require(len(claim) == 1, "A mixture condition has conflicting reported totals.")
        totals[str(claim.pop())] += 1
    for row in rows:
        vector = composition(row)
        missing_cells += vector.count(None)
        explicit_zeros += vector.count(Decimal(0))
        if None in vector:
            incomplete += 1
        else:
            require(sum(vector) == Decimal(row["total_pfas_ppm"]), "A complete mixture vector disagrees with its reported total.")
            complete_use += row["use_in_model"].lower() == "yes"
    return {
        "groups_by_positive_component_count": Counter(map(len, supports)),
        "distinct_positive_sets": len(set(supports)),
        "complete_wells": len(rows) - incomplete,
        "complete_wells_with_source_model_use": complete_use,
        "complete_groups": len(complete),
        "explicit_zero_cells": explicit_zeros,
        "missing_cells": missing_cells,
        "groups_by_reported_total_ppm": totals,
        "species": {
            species: {
                "positive_groups": sum(species in support for support in supports),
                "positive_ppm": [str(value) for value in sorted({
                    vector[i] for vector in vectors if vector[i] is not None and vector[i] > 0
                })],
            }
            for i, species in enumerate(SPECIES)
        },
        "single_component_groups": Counter(
            f"{support[0]} {next(value for value in vector if value is not None and value > 0)} ppm"
            for support, vector in zip(supports, vectors) if len(support) == 1 and None not in vector
        ),
    }


def summarize(experiment, rows, prior):
    groups = defaultdict(lambda: defaultdict(list))
    overview = defaultdict(Counter)
    blanks = defaultdict(Counter)
    historical_warnings = Counter()
    seen = set()
    for row in rows:
        well = row["well"]
        require(row["experiment_id"] == experiment and re.fullmatch(r"[A-H](?:[1-9]|1[0-2])", well)
                and well not in seen, "A selected sheet has inconsistent experiment or coordinates.")
        seen.add(well)
        historical = prior[(experiment, well)]
        present = row["spectrum_present"].lower()
        require(present in {"yes", "no"} and (present == "yes") == (int(historical["numeric_points"]) > 0)
                and row.get("condition_code", "") == historical["condition_claim"],
                "Master and October reconciliation disagree on condition or recorded presence.")
        kind = category(row)
        code = row.get("condition_code", "")
        qc = row["qc_status"].lower()
        use = row["use_in_model"].lower()
        require(qc in {"include", "review", "exclude", "unused"} and use in {"yes", "no"},
                "An unrecognized source status needs review.")
        overview[kind]["wells"] += 1
        overview[kind][qc] += 1
        overview[kind]["source_model_use"] += use == "yes"
        require((kind == "unused") == (present == "no"), "Unused category and recorded presence differ.")
        if present == "yes":
            require(bool(code), "A recorded measurement has no nominal condition code.")
            require(re.fullmatch(r"[1-9][0-9]*", row.get("technical_replicate", "")),
                    "A recorded measurement has a malformed technical replicate index.")
            groups[kind][code].append(row)
        if kind == "blank":
            blanks[blank_type(row)][qc] += 1
        review_class = historical["draft_mapping_review_status"].upper()
        if review_class in {"CONFLICT", "QC_CONFLICT", "QC_REVIEW"}:
            historical_warnings[review_class] += 1
        values = composition(row)
        require(all(value is None or value.is_finite() and value >= 0 for value in values),
                "A component claim is invalid.")
    require(len(seen) == 96, "A selected sheet does not have 96 distinct locations.")

    for kind in overview:
        overview[kind]["groups"] = len(groups[kind])
        overview[kind]["groups_with_source_model_use"] = sum(
            any(row["use_in_model"].lower() == "yes" for row in members)
            for members in groups[kind].values()
        )
        overview[kind]["groups_with_repeated_replicate_index"] = sum(
            len({row.get("technical_replicate") for row in members}) != len(members)
            for members in groups[kind].values()
        )

    singles = {}
    for code, members in groups["individual"].items():
        require(code in CONDITIONS, "An individual condition lies outside historical coverage.")
        species, level = code.split("_")
        counter = Counter(nominal_wells=len(members))
        for row in members:
            vector = composition(row)
            require(vector[SPECIES.index(species)] == Decimal(level)
                    and all(v is None or v == 0 for p, v in zip(SPECIES, vector) if p != species),
                    "An individual claim disagrees with its nominal code.")
            qc = row["qc_status"].lower()
            counter[f"source_{qc}"] += 1
            excluded = (experiment, row["well"]) in EXCLUSIONS
            require(qc != "exclude" or excluded, "An individual exclusion differs from the historical pilot.")
            counter["historical_primary"] += not excluded
        if experiment == "Exp3":
            role = "source"
        elif code in HOLDOUT:
            role = "fixed evaluation"
        else:
            require(code in ACQUISITION, "The historical split does not cover a condition.")
            role = "acquisition"
        singles[code] = dict(counter, historical_pilot_role=role)
    return {
        "overview": overview,
        "historical_warnings": historical_warnings,
        "single_analyte": singles,
        "mixture": mixture_summary(groups["mixture"]),
        "blanks": blanks,
        "all6_qc_wells": sum(
            len(members) for code, members in groups["qc"].items()
            if code.lower() == "all6_qc"
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--master", required=True, type=Path, help="Local copy of the registered label master")
    parser.add_argument("--reconciliation", required=True, type=Path, help="October per-well metadata CSV")
    parser.add_argument("--fingerprint", action="store_true",
                        help="Add a local-only SHA-256 of the decoded allowlisted label records")
    args = parser.parse_args()
    try:
        prior = historical_metadata(args.reconciliation)
        selected = dict(read_sheets(args.master))
        result = {exp: summarize(exp, rows, prior) for exp, rows in selected.items()}
        for exp, nominal, primary in (("Exp3", 72, 70), ("Exp5", 54, 53)):
            singles = result[exp]["single_analyte"]
            require(set(singles) == set(CONDITIONS)
                    and sum(item["nominal_wells"] for item in singles.values()) == nominal
                    and sum(item["historical_primary"] for item in singles.values()) == primary,
                    "The historical individual-analyte pool disagrees with its approved counts.")
        require(not any(result[exp]["single_analyte"] for exp in ("Exp4", "Exp6", "Exp7")),
                "The master has an unexpected individual-analyte role.")
        require(result["Exp3"]["single_analyte"]["PFHxA_10"].get("source_review") == 2
                and result["Exp5"]["single_analyte"]["TFA_20"].get("source_exclude") == 1,
                "Historical individual-analyte exceptions differ.")
        evaluator = [item for item in result["Exp5"]["single_analyte"].values()
                     if item["historical_pilot_role"] == "fixed evaluation"]
        require(len(evaluator) == 6 and sum(item["historical_primary"] for item in evaluator) == 18,
                "The historical fixed evaluation count differs.")
        if args.fingerprint:
            encoded = json.dumps(selected, sort_keys=True, separators=(",", ":")).encode("utf-8")
            result["allowlisted_metadata_sha256"] = sha256(encoded).hexdigest()
    except AuditError as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, ValueError, DecimalException, KeyError, TypeError, AttributeError,
            StopIteration, ET.ParseError, BadZipFile):
        print("Could not read the allowlisted metadata using the registered source schema.", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
