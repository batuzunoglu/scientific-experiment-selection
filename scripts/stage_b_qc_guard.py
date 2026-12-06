"""Review-only Stage B boundary. No CLI, configured verifier, or real approval."""
from collections import Counter, defaultdict
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import PurePosixPath
import re
from stat import S_ISREG
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile

from scientific_experiment_selection.nes_protocol import ACQUISITION, CONDITIONS, SPECIES
from scientific_experiment_selection.raw_label_join import EXCLUSIONS
from scientific_experiment_selection.raw_spectra import WELLS, _column
from scripts.audit_dataset_feasibility import AuditError, require
from scripts.stage_b_qc_diagnostics import REAGENT, describe
from scripts.stage_b_qc_scope import (
    EXPECTED, decode_selected_wells, proposed_role, selected_payloads, verify_selected_grid,
)

ACCESS_MODEL = "whole-workbook-bytes+structural-xml+selected-well-decoding"
GROUP_COUNTS = {
    "source individual": 18, "mixture development": 23, "acquisition individual": 12,
    "mixture replacement": 1, "complete mixture development": 1, REAGENT: 1, "water blank": 1,
}
REVIEW_COUNTS = Counter({("Exp4", "mixture development"): 2, ("Exp5", REAGENT): 1, ("Exp7", REAGENT): 1})
PARTITIONS = {
    "source individual": "individual_dataset", "acquisition individual": "individual_dataset",
    "mixture development": "mixture_train", "mixture replacement": "mixture_train",
    "complete mixture development": "mixture_development_extension",
    REAGENT: "blank", "water blank": "blank",
}
RECORD_FIELDS = {"well", "column", "role", "original_role", "original_partition",
                 "condition", "source_model_use", "qc"}
EVIDENCE_FIELDS = {"blank_condition", "formulation_ref", "lot_ref", "timing_ref", "preparation_ref"}
WELL_COLUMNS = {well: _column(i) for i, well in enumerate(WELLS, 3)}


@dataclass(frozen=True)
class StageBApproval:
    """Exact claim to be authenticated by a separately trusted researcher verifier."""
    archive_root: str
    manifest_sha256: str
    provenance_sha256: str
    access_model: str

    def signing_bytes(self):
        claim = {"purpose": "scientific-experiment-selection/issue-53/stage-b-qc/v1", **asdict(self)}
        return json.dumps(claim, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


def _hexdigest(value, length=64):
    return isinstance(value, str) and re.fullmatch(rf"[0-9a-f]{{{length}}}", value) is not None


def _verified_root(root, manifest_bytes, provenance_bytes, approval, proof, verify_approval):
    require(isinstance(approval, StageBApproval) and callable(verify_approval)
            and isinstance(proof, bytes) and bool(proof), "Explicit verified Stage B approval is required.")
    claimed_root = str(root)
    directory = PurePosixPath(claimed_root)
    require(directory.root == "/" and len(directory.parts) > 1 and ".." not in directory.parts
            and str(directory) == claimed_root and claimed_root == approval.archive_root
            and approval.access_model == ACCESS_MODEL, "The archive root or access model lacks approval.")
    try:
        verified = verify_approval(approval.signing_bytes(), proof)
    except Exception:
        raise AuditError("Stage B approval verification failed.") from None
    require(verified is True, "Stage B approval verification failed.")
    for payload, digest in ((manifest_bytes, approval.manifest_sha256),
                            (provenance_bytes, approval.provenance_sha256)):
        require(isinstance(payload, bytes) and _hexdigest(digest) and sha256(payload).hexdigest() == digest,
                "Frozen manifest or source provenance digest differs from approval.")
    return directory


def _json_object(payload):
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Approved JSON contains a duplicate field.")
            result[key] = value
        return result

    document = json.loads(payload.decode("utf-8"), object_pairs_hook=unique_pairs)
    require(isinstance(document, dict), "Approved input must be a JSON object.")
    return document


def _approved_role(experiment, record):
    role, condition = record["role"], record["condition"]
    partition = "qc" if experiment == "Exp7" and role == REAGENT else PARTITIONS[role]
    require(record["original_partition"] == partition
            and record["source_model_use"] == ("No" if role in {REAGENT, "water blank"} else "Yes"),
            "A proposed record conflicts with its original partition or use flag.")
    # The complete Exp7 recipe selection was established by Stage A and pinned
    # by the exact manifest. The execution wrapper never reads recipe metadata.
    if role == "complete mixture development":
        return record["original_role"] == "mixture_model_extension" and re.fullmatch(r"N[0-9]{2}", condition)
    if role == "source individual" and condition not in CONDITIONS:
        return False
    if role == "mixture development" and condition == "M23":
        return False
    return role == proposed_role({
        "experiment_id": experiment, "well": record["well"], "master_role": record["original_role"],
        "condition_claim": condition, "historical_qc_status": record["qc"],
        "master_use_in_model": record["source_model_use"],
    }, EXCLUSIONS)


def _validate_manifest(manifest):
    require(set(manifest) == EXPECTED.keys(), "Manifest contains an unapproved experiment or missing plate.")
    groups = defaultdict(Counter)
    review_counts = Counter()
    paths = set()
    for experiment, entry in manifest.items():
        require(isinstance(entry, dict) and set(entry) == {"archive_file", "historical_sha256", "worksheet", "records"}
                and isinstance(entry["archive_file"], str) and entry["worksheet"] == "Sheet1"
                and _hexdigest(entry["historical_sha256"]) and isinstance(entry["records"], list),
                "Malformed or unapproved manifest file registration.")
        path = PurePosixPath(entry["archive_file"])
        require(not path.is_absolute() and ".." not in path.parts and str(path) == entry["archive_file"]
                and path.name == f"{experiment} Plt{experiment[3:]}.xlsx" and path not in paths,
                "Manifest has an unsafe, duplicated or unapproved archive path.")
        paths.add(path)
        seen = set()
        counts = Counter()
        for record in entry["records"]:
            require(isinstance(record, dict) and set(record) == RECORD_FIELDS
                    and all(isinstance(value, str) and value.strip() for value in record.values()),
                    "Malformed selected manifest record.")
            well, role = record["well"], record["role"]
            require(well in WELL_COLUMNS and well not in seen and record["column"] == WELL_COLUMNS[well]
                    and (experiment, well) not in EXCLUSIONS and role in EXPECTED[experiment]
                    and record["qc"] in {"include", "review"} and _approved_role(experiment, record),
                    "A selected record has a duplicate, excluded or unapproved well, column or role.")
            seen.add(well)
            counts[role] += 1
            groups[experiment, role][record["condition"]] += 1
            if record["qc"] == "review":
                review_counts[experiment, role] += 1
        require(counts == EXPECTED[experiment], "Manifest differs from frozen record counts.")

    require(all(len(conditions) == GROUP_COUNTS[role] for (_, role), conditions in groups.items())
            and set(groups["Exp3", "source individual"]) == set(CONDITIONS)
            and set(groups["Exp5", "acquisition individual"]) == set(ACQUISITION)
            and review_counts == REVIEW_COUNTS, "Manifest differs from frozen group or review counts.")
    return groups


def _validate_provenance(provenance, groups):
    require(set(provenance) == {"archive_revision", "reconciliation_revision", "reconciliation_sha256",
                                "exp4_single_component", "blank_matches"}
            and _hexdigest(provenance["archive_revision"], 40)
            and _hexdigest(provenance["reconciliation_revision"], 40)
            and _hexdigest(provenance["reconciliation_sha256"]),
            "Malformed pinned archive or reconciliation provenance.")
    nominal = provenance["exp4_single_component"]
    require(isinstance(nominal, dict) and set(nominal) == {f"{s}_10" for s in SPECIES}
            and all(isinstance(c, str) and c in groups["Exp4", "mixture development"] for c in nominal.values())
            and len(set(nominal.values())) == 6, "Nominal comparison provenance is missing or inconsistent.")
    blank_matches = provenance["blank_matches"]
    require(isinstance(blank_matches, dict) and set(blank_matches) <= set(ACQUISITION),
            "Reagent-blank evidence refers to an unapproved comparison.")
    for refs in blank_matches.values():
        require(isinstance(refs, dict) and set(refs) == {"Exp3", "Exp5"}, "Reagent-blank evidence needs both plates.")
        for experiment, entry in refs.items():
            require(isinstance(entry, dict) and set(entry) == EVIDENCE_FIELDS
                    and all(isinstance(value, str) and value.strip() for value in entry.values())
                    and entry["blank_condition"] in groups[experiment, REAGENT],
                    "Reagent-blank evidence needs pinned formulation, lot, timing and preparation references.")


def _directories(fd, parts, stack):
    for part in parts:
        fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
        stack.callback(os.close, fd)
    return fd


def _archive_bytes(root, manifest):
    require(os.open in os.supports_dir_fd and all(hasattr(os, f) for f in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK")),
            "The platform cannot enforce descriptor-relative no-symlink access.")
    result = {}
    with ExitStack() as stack:
        fs_root = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
        stack.callback(os.close, fs_root)
        root_fd = _directories(fs_root, root.parts[1:], stack)
        for experiment, entry in manifest.items():
            relative = PurePosixPath(entry["archive_file"])
            with ExitStack() as file_stack:
                directory = _directories(root_fd, relative.parts[:-1], file_stack)
                fd = os.open(relative.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
                file_stack.callback(os.close, fd)
                require(S_ISREG(os.fstat(fd).st_mode), "An approved archive entry is not a regular file.")
                with os.fdopen(fd, "rb", closefd=False) as handle:
                    payload = handle.read()
                require(sha256(payload).hexdigest() == entry["historical_sha256"],
                        "An approved workbook differs from its pinned digest.")
                result[experiment] = payload
    return result


def run_stage_b(root, manifest_bytes, provenance_bytes, *, approval=None, proof=b"", verify_approval=None):
    """Bind verified inputs before archive I/O. Return aggregate diagnostics only."""
    try:
        approved_root = _verified_root(root, manifest_bytes, provenance_bytes, approval, proof, verify_approval)
        manifest, provenance = _json_object(manifest_bytes), _json_object(provenance_bytes)
        groups = _validate_manifest(manifest)
        _validate_provenance(provenance, groups)
        snapshots = _archive_bytes(approved_root, manifest)
        payloads = {}
        for experiment, payload in snapshots.items():
            entry = manifest[experiment]
            wells = {record["well"] for record in entry["records"]}
            with ZipFile(BytesIO(payload)) as book:
                payloads[experiment] = selected_payloads(book, wells)
        for grid, _ in payloads.values():
            verify_selected_grid(grid)
        spectra = {experiment: decode_selected_wells(wells) for experiment, (_, wells) in payloads.items()}
        return {"integrity": {"selected_records": sum(map(len, spectra.values())), "workbooks": len(spectra)},
                **describe(manifest, spectra, provenance)}
    except AuditError:
        raise
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError, RuntimeError, BadZipFile, ParseError):
        raise AuditError("Stage B input or archive integrity check failed.") from None
