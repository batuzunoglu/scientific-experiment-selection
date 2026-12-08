"""Execute the one authorized Exp3 coequal baseline with private inputs and output."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from math import isfinite, sqrt
import os
from pathlib import Path, PurePosixPath
import platform
from statistics import mean
import sys
import warnings
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile

from scripts.audit_exp3_eligibility import PRIMARY_EXCLUSIONS, audit_exp3
from scripts.stage_b_qc_guard import AuditError, WELL_COLUMNS, _archive_bytes, _json_object
from scripts.stage_b_qc_scope import read_selected_workbook
from .logistic import MODEL_CONFIG, dependency_versions
from .logo_plan import generate_logo_plan, split_samples_by_fold, validate_fold_evaluation_readiness
from .nes_protocol import ARMS, LEVELS, SPECIES, feature_rows

WORKBOOK = "raw/Exp3/Exp3 Plt3.xlsx"
SUPERVISED_TASKS = ("identity", "concentration")
APPROVAL = "https://github.com/batuzunoglu/scientific-experiment-selection/issues/21#issuecomment-7533705431"
RIDGE_CONFIG = {"alpha": 1.0, "fit_intercept": True, "solver": "svd"}


def bind_inputs(candidates, registration):
    """Bind the independently audited Phase A roster to the registered source rows."""
    audit = audit_exp3(candidates)
    if audit["new_inconsistencies"]:
        raise ValueError("Original Exp3 eligibility metadata failed the existing audit.")
    if registration["archive_file"] != WORKBOOK or registration["worksheet"] != "Sheet1":
        raise ValueError("Unexpected registered Exp3 source or worksheet.")
    approved = [r for r in registration["records"] if r["role"] == "source individual"]
    by_well = {r["well"]: r for r in approved}
    if len(by_well) != len(approved):
        raise ValueError("Duplicate registered experiment record.")
    result = []
    for row in candidates:
        if (not isinstance(row, dict) or row.get("experiment_id") != "Exp3" or not row["candidate_included"]
                or row["physical_well"] in PRIMARY_EXCLUSIONS):
            continue
        well = row["physical_well"]
        column = WELL_COLUMNS[well]
        evidence = row["source_evidence"]
        expected = {
            "well": well, "column": column, "role": "source individual",
            "original_role": evidence["master_role"], "original_partition": evidence["master_partition"],
            "condition": row["condition_claim"], "source_model_use": evidence["master_use_in_model"],
            "qc": row["qc_status_claim"],
        }
        if (expected != by_well.get(well) or row["source_sha256"] != registration["historical_sha256"]
                or row["source_file"] != PurePosixPath(WORKBOOK).name
                or row["source_sheet"] != registration["worksheet"]
                or row["raw_header_cell"] != f"{column}1"
                or row["raw_value_range"] != f"{column}2:{column}177"):
            raise ValueError("Exact registered Exp3 membership, role or provenance differs.")
        result.append({
            "well": well, "technical_replicate_group": row["technical_replicate_group"],
            "label_claim": row["label_claim"], "concentration_ppm": int(row["concentration_claim_ppm"]),
        })
    if len(result) != 70 or {r["well"] for r in result} != by_well.keys():
        raise ValueError("Unexpected Exp3 eligibility membership.")
    return result


def fold_rows(fold, eligible, task):
    split = split_samples_by_fold(fold, eligible, allow_empty_validation=False)
    validate_fold_evaluation_readiness(split, fold)
    train = split["training"]
    if task == "concentration":
        train = [row for row in train if row["label_claim"] == fold["held_out_pfas"]]
        if len({row["concentration_ppm"] for row in train}) != 2:
            raise ValueError("Expected two distinct training concentration groups for the known analyte.")
    return train, split["validation"]


def condition_weights(rows):
    sizes = Counter(row["technical_replicate_group"] for row in rows)
    return [len(rows) / (len(sizes) * sizes[row["technical_replicate_group"]]) for row in rows]


def fit_predict(task, training, labels, weights, validation):
    import numpy as np
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.linear_model import LogisticRegression, Ridge
    from sklearn.preprocessing import StandardScaler
    from threadpoolctl import threadpool_limits

    if task == "identity" and set(labels) != set(SPECIES):
        raise ValueError("Six training classes required.")
    model = LogisticRegression(**MODEL_CONFIG) if task == "identity" else Ridge(**RIDGE_CONFIG)
    with threadpool_limits(limits=1), warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        scaler = StandardScaler().fit(training, sample_weight=weights)
        model.fit(scaler.transform(training), labels, sample_weight=weights)
        predicted = model.predict(scaler.transform(validation))
    if any(issubclass(item.category, ConvergenceWarning) for item in caught):
        raise RuntimeError("Fitting did not converge.")
    if not all(np.isfinite(x).all() for x in (scaler.mean_, scaler.scale_, model.coef_, model.intercept_)):
        raise ValueError("Nonfinite fitted state.")
    if task == "concentration" and not np.isfinite(predicted).all():
        raise ValueError("Nonfinite prediction.")
    trace = {"scaler_mean": scaler.mean_.tolist(), "scaler_scale": scaler.scale_.tolist(),
             "fitted_parameter_sha256": sha256(model.coef_.tobytes() + np.asarray(model.intercept_).tobytes()).hexdigest()}
    if task == "identity":
        trace["iterations"] = model.n_iter_.tolist()
    return predicted.tolist(), trace


def identity_scores(folds):
    confusion = {s: {p: 0.0 for p in SPECIES} for s in SPECIES}
    conditions = []
    for fold in folds:
        species, predictions = fold["species"], fold["predictions"]
        for p, count in Counter(predictions).items():
            confusion[species][p] += count / len(predictions)
        conditions.append({"species": species, "nominal_ppm": fold["nominal_ppm"],
                           "wells": len(predictions), "accuracy": predictions.count(species) / len(predictions)})
    recall = {s: confusion[s][s] / sum(confusion[s].values()) for s in SPECIES}
    f1 = [2 * confusion[s][s] / (sum(confusion[s].values()) + sum(confusion[t][s] for t in SPECIES))
          for s in SPECIES]
    return {"balanced_accuracy": mean(recall.values()), "macro_f1": mean(f1), "recall": recall,
            "confusion": confusion, "conditions": conditions}


def concentration_scores(folds):
    conditions = []
    for fold in folds:
        level = fold["nominal_ppm"]
        errors = [prediction - level for prediction in fold["predictions"]]
        conditions.append({"species": fold["species"], "nominal_ppm": level, "wells": len(errors),
                           "mae_ppm": mean(map(abs, errors)), "mse_ppm2": mean(e*e for e in errors),
                           "mean_signed_error_ppm": mean(errors),
                           "design": "interpolation" if level == LEVELS[1] else "extrapolation"})

    def rollup(rows):
        return {"conditions": len(rows), "mae_ppm": mean(r["mae_ppm"] for r in rows),
                "rmse_ppm": sqrt(mean(r["mse_ppm2"] for r in rows)),
                "mean_signed_error_ppm": mean(r["mean_signed_error_ppm"] for r in rows)}

    return {**rollup(conditions), "condition_summaries": conditions,
            "by_species": {s: rollup([r for r in conditions if r["species"] == s]) for s in SPECIES},
            "by_nominal_ppm": {
                str(level): {**rollup([r for r in conditions if r["nominal_ppm"] == level]),
                             "design": "interpolation" if level == LEVELS[1] else "extrapolation"}
                for level in LEVELS
            }}


def evaluate(eligible, spectra):
    # The fit loop only proceeds after the exact roster and the full fold plan pass.
    if len(eligible) != 70 or set(spectra) != {r["well"] for r in eligible}:
        raise ValueError("Measured spectra and eligible roster differ.")
    folds = generate_logo_plan()
    splits = {task: [fold_rows(fold, eligible, task) for fold in folds] for task in SUPERVISED_TASKS}
    dummy = []
    for fold, (train, val) in zip(folds, splits["concentration"], strict=True):
        weights = condition_weights(train)
        predicted = sum(r["concentration_ppm"] * w for r, w in zip(train, weights, strict=True)) / sum(weights)
        dummy.append({"species": fold["held_out_pfas"], "nominal_ppm": fold["held_out_concentration_ppm"],
                      "predictions": [predicted] * len(val)})
    public = {"kind": "measured", "experiment": "Exp3", "well_count": len(eligible), "group_count": len(folds),
              "mean_reference": concentration_scores(dummy), "arms": {}}
    details = {"mean_reference_folds": dummy, "arms": {}}
    scorers = {"identity": identity_scores, "concentration": concentration_scores}
    for arm in ARMS:
        features, invalid = {}, []
        for row in eligible:
            well = row["well"]
            try:
                features[well], = feature_rows((spectra[well],), arm)
            except (ValueError, OverflowError) as error:
                invalid.append({"well": well, "error": str(error)})
        public["arms"][arm] = {}
        private = details["arms"][arm] = {"invalid_transforms": invalid, "tasks": {}}
        for task in SUPERVISED_TASKS:
            completed = []
            result = {"planned_fits": len(folds), "completed_fits": 0, "scored_conditions": 0,
                      "scored_wells": 0, "status": "incomplete", "failure": None, "metrics": None}
            public["arms"][arm][task] = result
            private["tasks"][task] = {"folds": completed}
            if invalid:
                result["failure"] = {"kind": "invalid_transform", "wells": len(invalid)}
                continue
            target_name = "label_claim" if task == "identity" else "concentration_ppm"
            for fold, (train, val) in zip(folds, splits[task], strict=True):
                weights = condition_weights(train)
                try:
                    predicted, trace = fit_predict(
                        task, [features[r["well"]] for r in train], [r[target_name] for r in train], weights,
                        [features[r["well"]] for r in val],
                    )
                except (ValueError, RuntimeError, ArithmeticError) as error:
                    result["failure"] = {"kind": "fit_or_prediction_failed", "fold": fold["fold_index"]}
                    private["tasks"][task]["failure"] = str(error)
                    break
                completed.append({
                    "fold": fold["fold_index"], "species": fold["held_out_pfas"],
                    "nominal_ppm": fold["held_out_concentration_ppm"], "predictions": predicted,
                    "validation_wells": [r["well"] for r in val],
                    "training_wells": [r["well"] for r in train], "training_weights": weights,
                    "training_group_counts": dict(Counter(r["technical_replicate_group"] for r in train)),
                    **trace,
                })
            result["completed_fits"] = len(completed)
            if result["failure"] is None:
                result.update(status="complete", metrics=scorers[task](completed),
                              scored_conditions=len(completed), scored_wells=len(eligible))
    return public, details


def digest_checked(path, expected):
    payload = path.read_bytes()
    if sha256(payload).hexdigest() != expected:
        raise ValueError("Pinned input bytes changed.")
    return payload


def json_file(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--candidate-sha256", required=True)
    parser.add_argument("--registration", type=Path, required=True)
    parser.add_argument("--registration-sha256", required=True)
    parser.add_argument("--workbook-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--approved", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    phase = "authorization and metadata"
    try:
        root = PurePosixPath(args.archive)
        if (not args.approved or root.root != "/" or len(root.parts) < 2
                or ".." in root.parts or str(root) != args.archive):
            raise ValueError("Explicit approval and exact canonical archive root required.")
        pins = dependency_versions()
        candidates = json.loads(digest_checked(args.candidate, args.candidate_sha256))
        registration = _json_object(digest_checked(args.registration, args.registration_sha256))["Exp3"]
        if registration["historical_sha256"] != args.workbook_sha256:
            raise ValueError("Registered source differs from independently checked archive index.")
        eligible = bind_inputs(candidates, registration)
        args.output.mkdir(mode=0o700)
        json_file(args.output / "invocation.json", {
            "started_utc": datetime.now(timezone.utc).isoformat(), "argv": sys.argv, "cwd": os.getcwd(),
            "python": sys.version, "platform": platform.platform(), "dependencies": pins,
            "approval": APPROVAL, "logistic": MODEL_CONFIG, "ridge": RIDGE_CONFIG,
            "input_hashes": {"candidate": args.candidate_sha256, "registration": args.registration_sha256,
                             "workbook": args.workbook_sha256},
        })
        phase = "scoped workbook verification and decoding"
        snapshot = _archive_bytes(root, {"Exp3": registration})["Exp3"]
        with ZipFile(BytesIO(snapshot)) as workbook:
            spectra = read_selected_workbook(workbook, {r["well"] for r in eligible})
        phase = "fixed comparison and output"
        summary, details = evaluate(eligible, spectra)
        json_file(args.output / "results-private.json", details)
        json_file(args.output / "aggregate.json", summary)
    except (OSError, AuditError, ValueError, TypeError, KeyError, RuntimeError, OverflowError, BadZipFile, ParseError):
        print(f"Stopped during {phase}. Review protected inputs and run records.", file=sys.stderr)
        return 1
    print("Scoped Exp3 comparison finished. Review all planned arm outcomes in the private output.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
