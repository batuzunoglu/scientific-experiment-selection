"""Proposal helpers for Stage B. No command in this module opens a raw file."""
from collections import Counter
from decimal import Decimal
import json
import math
from pathlib import PurePosixPath
import re

from scientific_experiment_selection.nes_protocol import ACQUISITION, SPECIES
from scientific_experiment_selection.raw_spectra import WELLS, _column
from scientific_experiment_selection.spectral import GRID
from scripts.audit_dataset_feasibility import AuditError, ET, NS, require, worksheet_members

EXPECTED = {
    "Exp3": {"source individual": 70, "Ce–ARS blank": 6, "water blank": 3},
    "Exp4": {"mixture development": 69, "Ce–ARS blank": 4},
    "Exp5": {"acquisition individual": 35, "mixture replacement": 3, "Ce–ARS blank": 6},
    "Exp7": {"complete mixture development": 3, "Ce–ARS blank": 6},
}


def registered_path(digests, filename):
    """Resolve a known source filename using the local archive checksum index."""
    matches = [path for path in map(PurePosixPath, digests) if path.name == filename]
    require(len(matches) == 1 and not matches[0].is_absolute() and ".." not in matches[0].parts,
            "A registered source path is missing, ambiguous or outside the archive.")
    return str(matches[0])


def historical_vector(row):
    values = json.loads(row["master_composition_ppm"])
    return tuple(Decimal(str(values[s])) if values.get(s) not in (None, "") else None for s in SPECIES)


def proposed_role(row, exclusions):
    experiment, well = row["experiment_id"], row["well"]
    origin = row["master_role"]
    condition = row["condition_claim"]
    status = row["historical_qc_status"]
    if status not in {"include", "review"} or (experiment, well) in exclusions:
        return None
    if experiment in {"Exp3", "Exp5"} and origin == "individual_crossday":
        if experiment == "Exp3":
            return "source individual"
        if condition in ACQUISITION:
            return "acquisition individual"
    if experiment == "Exp4" and origin == "mixture_training" and row["master_use_in_model"] == "Yes":
        return "mixture development"
    if experiment == "Exp5" and origin == "mixture_training_replacement" and condition == "M23":
        return "mixture replacement"
    if experiment == "Exp7" and origin == "mixture_model_extension":
        vector = historical_vector(row)
        if all(value is not None and value > 0 for value in vector):
            return "complete mixture development"
    if origin == "blank" or (experiment == "Exp7" and origin == "qc_only"):
        if re.search(r"ce.?ars", condition, re.IGNORECASE):
            return "Ce–ARS blank"
        if experiment == "Exp3" and status == "include" and re.search(r"water|^di(?:_|$)", condition, re.IGNORECASE):
            return "water blank"
    return None


def proposed_manifest(prior, exclusions, digests):
    """Freeze the exact proposals from the pinned October metadata, without raw reads."""
    manifest = {}
    for experiment, expected in EXPECTED.items():
        records = []
        raw_sources = set()
        for well in WELLS:
            row = prior[(experiment, well)]
            require(row["experiment_id"] == experiment and row["well"] == well,
                    "Historical routing key and record disagree.")
            role = proposed_role(row, exclusions)
            if role is None:
                continue
            col = _column(WELLS.index(well) + 3)
            require(row["numeric_points"] == row["nonempty_points"] == "176"
                    and row["raw_header_cell"] == f"{col}1"
                    and row["raw_value_range"] == f"{col}2:{col}177",
                    "A selected record disagrees with the documented export coordinates.")
            file = row["raw_file"]
            digest = row["sha256"]
            require(file == f"{experiment} Plt{experiment[3:]}.xlsx"
                    and re.fullmatch(r"[0-9a-f]{64}", digest), "Invalid historical raw-source reference.")
            raw_sources.add((file, digest))
            records.append({"well": well, "column": col, "role": role,
                            "original_role": row["master_role"], "original_partition": row["master_partition"],
                            "condition": row["condition_claim"], "qc": row["historical_qc_status"],
                            "source_model_use": row["master_use_in_model"]})
        require(Counter(record["role"] for record in records) == expected and len(raw_sources) == 1,
                "The selected records differ from the proposed Stage B scope.")
        file, digest = raw_sources.pop()
        archive_file = registered_path(digests, file)
        require(digests[archive_file] == digest,
                "Historical and controlled-archive raw digest records disagree.")
        manifest[experiment] = {"archive_file": archive_file,
                                "historical_sha256": digest, "worksheet": "Sheet1", "records": records}
    return manifest


def verify_frozen_manifest(frozen, regenerated):
    require(frozen == regenerated, "Frozen Stage B file and well membership changed.")


def read_selected_workbook(book, wells):
    """Synthetic-tested decoder proposal. Caller is responsible for separate access approval."""
    require(bool(wells) and set(wells) <= set(WELLS), "Invalid proposed well membership.")
    columns = {_column(i): well for i, well in enumerate(WELLS, 3) if well in wells}
    member = worksheet_members(book, ("Sheet1",))["Sheet1"]
    root = ET.fromstring(book.read(member))
    selected = {}
    for entry in root.iter(NS + "c"):
        ref = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)", entry.get("r", ""))
        if not ref or ref[1] not in columns.keys() | {"A"}:
            continue
        column, row_text = ref.groups()
        row = int(row_text)
        if column == "A" and row == 1:
            continue
        require(row <= 177 and (column, row) not in selected, "Selected cell is duplicate or out of range.")
        selected[column, row] = entry

    headers = [selected.get((col, 1)) for col in columns]
    require(all(header is not None for header in headers), "A selected well header is missing.")
    header_strings = {}
    ids = {int(header.findtext(NS + "v")) for header in headers if header.get("t") == "s"}
    if ids:
        with book.open("xl/sharedStrings.xml") as stream:
            for index, (_, item) in enumerate(filter(lambda event: event[1].tag == NS + "si",
                                                     ET.iterparse(stream, events=("end",)))):
                if index in ids:
                    header_strings[index] = "".join(t.text or "" for t in item.iter(NS + "t"))
                item.clear()
                if header_strings.keys() == ids:
                    break
        require(header_strings.keys() == ids, "Selected well headers reference missing shared strings.")
    for header, well in zip(headers, columns.values()):
        require(header.find(NS + "f") is None, "A selected well header contains a formula.")
        label = header.findtext(NS + "v")
        if header.get("t") == "s":
            label = header_strings[int(label)]
        elif header.get("t") == "inlineStr":
            label = "".join(t.text or "" for t in header.iter(NS + "t"))
        require(label == well, "A selected well header differs from historical routing.")

    def numeric_vector(column):
        vector = []
        for row in range(2, 178):
            entry = selected.get((column, row))
            require(entry is not None and entry.get("t") in (None, "n") and entry.find(NS + "f") is None,
                    "Missing or nonnumeric selected cell.")
            try:
                value = float(entry.findtext(NS + "v"))
            except (TypeError, ValueError):
                raise AuditError("A selected cell is not numeric.") from None
            require(math.isfinite(value), "A selected value is not finite.")
            vector.append(value)
        return tuple(vector)

    require(numeric_vector("A") == GRID, "The selected wavelength grid differs from the protocol.")
    return {well: numeric_vector(col) for col, well in columns.items()}
