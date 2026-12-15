"""Audit archived counts, residuals, posteriors, metrics and contrasts from saved data."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
from statistics import NormalDist, fmean, stdev

import numpy as np

from . import calibration_benchmark as bench
from . import synthetic_calibration as sim


AUDIT_ATOL = 1e-11


def require(condition, label):
    if not condition:
        raise ValueError(label)


def near(actual, expected, label):
    if actual in (None, "") or expected is None:
        require(actual in (None, "") and expected is None, label)
    else:
        require(abs(float(actual) - expected) <= AUDIT_ATOL, label)


def load_csv(path, fields):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        require(tuple(reader.fieldnames or ()) == fields, f"CSV header mismatch: {path.name}")
        yield from reader


def batch_posterior(history):
    design = np.array([(1.0, x) for x, _ in history]).reshape(-1, 2)
    residuals = np.array([d for _, d in history])
    precision = np.diag([0.25, 1.0]) + design.T @ design / sim.NOISE_VARIANCE
    cov = np.linalg.solve(precision, np.eye(2))
    mean = np.linalg.solve(precision, design.T @ residuals / sim.NOISE_VARIANCE)
    return mean, cov


def validate_manifest(row):
    z = row["latent_standard_normals"]
    common, a, b, q, noise_sd = sim.REGIMES[row["regime"]]
    coefficients = np.array([
        common * z[0] + a * np.array(z[1:7]), b * np.array(z[7:13]),
        q * np.array(z[13:19]),
    ])
    np.testing.assert_allclose(coefficients, [row["intercepts"], row["slopes"], row["quadratics"]],
                               rtol=0, atol=AUDIT_ATOL)
    require(row["preparation_noise_sd"] == noise_sd, "Noise SD mismatch")
    for role, designs in (("candidate", sim.CANDIDATES), ("evaluator", sim.TARGETS)):
        expect = [float(np.dot([1.0, d.x, d.x ** 2], coefficients[:, d.species])) + noise_sd * e
                  for d, e in zip(designs, row[f"{role}_standard_normals"], strict=True)]
        np.testing.assert_allclose(expect, row[f"{role}_residuals"], rtol=0, atol=AUDIT_ATOL)


def table_key(row):
    return tuple(str(row[k]) for k in bench.KEY)


def grouped(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[table_key(row)].append(row)
    return groups


def audit_trajectory(record, actions, checkpoints, manifest):
    require([int(r["budget"]) for r in actions] == list(range(1, 13)), "Action slots")
    require([int(r["budget"]) for r in checkpoints] == list(range(13)), "Checkpoint slots")
    candidates = {d.group_id: d for d in sim.CANDIDATES}
    residual = dict(zip(candidates, manifest["candidate_residuals"], strict=True))
    truth = np.array([
        manifest["intercepts"][d.species] + manifest["slopes"][d.species] * d.x
        + manifest["quadratics"][d.species] * d.x ** 2 for d in sim.TARGETS
    ])
    noise_sd = manifest["preparation_noise_sd"]
    history = [[] for _ in sim.PRIOR]
    estimators = [batch_posterior(h) for h in history]
    order, scores, endpoint_errors = [], [], []
    tie_count = multi_count = 0
    last_complete_action = 0
    for k, check in enumerate(checkpoints):
        if k and actions[k - 1]["status"] == "complete":
            action = actions[k - 1]
            require(last_complete_action == k - 1, "Noncontiguous action history")
            last_complete_action = k
            identifier = action["candidate_id"]
            require(identifier in candidates and identifier not in order, "Repeated/invalid action")
            design = candidates[identifier]
            require(action["cost"] == "1" and int(action["level"]) == design.level
                    and action["species"] == bench.SPECIES[design.species], "Action metadata")
            eligible = action["eligible_ids"].split("|")
            require(eligible == sorted(set(eligible)) and identifier in eligible and
                    all(d in candidates and d not in order for d in eligible), "Eligible roster")
            require(int(action["eligible_count"]) == len(eligible), "Eligible count")
            multi_count += len(eligible) > 1
            tie_count += len(eligible) > 1 and bool(action["policy_score"])
            near(action["observed_residual"], residual[identifier], "One-shot residual")
            h = np.array([1.0, design.x])
            _, covariance = estimators[design.species]
            variance = float(h @ covariance @ h)
            near(action["candidate_latent_variance"], variance, "Candidate variance")
            history[design.species].append((design.x, residual[identifier]))
            new = batch_posterior(history[design.species])
            direct_reduction = sum(
                np.array([1., x]) @ (covariance - new[1]) @ np.array([1., x])
                for x in sim.TARGET_X
            ) / sim.GRID_SIZE
            near(action["integrated_variance_reduction"], direct_reduction, "Bayesian utility")
            posterior = json.loads(action["posterior"])
            for field, value in zip(posterior, (*new[0], new[1][0, 0], new[1][0, 1], new[1][1, 1]),
                                    strict=True):
                near(posterior[field], float(value), "Sequential vs batch posterior")
            estimators[design.species] = new
            order.append(identifier)
        if check["status"] != "complete":
            scores.append({})
            continue
        require(last_complete_action == k, "Score without acquired state")
        evaluator = zip(sim.TARGETS, manifest["evaluator_residuals"], strict=True)
        errs, latents, centers = [], [], []
        for d, observed in evaluator:
            h = np.array([1.0, d.x])
            mean, covariance = estimators[d.species]
            centers.append(float(h @ mean))
            errs.append(centers[-1] - observed)
            latents.append(float(h @ covariance @ h))
        predictive = np.array(latents) + sim.NOISE_VARIANCE
        widths = NormalDist().inv_cdf(.975) * np.sqrt(predictive)
        normal = NormalDist()
        offsets = np.array(centers) - truth
        expected_coverage = fmean(
            normal.cdf((mu + w) / noise_sd) - normal.cdf((mu - w) / noise_sd)
            for mu, w in zip(offsets, widths, strict=True)
        )
        metrics = {
            "mae": fmean(abs(e) for e in errs), "rmse": fmean(e * e for e in errs) ** .5,
            "bias": fmean(errs), "coverage_95": fmean(abs(e) <= w for e, w in zip(errs, widths)),
            "working_expected_coverage_95": .95,
            "generating_expected_coverage_95": expected_coverage,
            "mean_interval_width": 2 * fmean(widths),
            "latent_variance": fmean(latents), "predictive_variance": fmean(predictive),
            "species_covered": sum(bool(h) for h in history),
        }
        for m in ("mae", "rmse"):
            baseline = scores[0].get(m) if k else metrics[m]
            previous = scores[-1].get(m) if k else None
            for label, value in (("baseline", baseline), ("previous", previous)):
                metrics[f"{m}_worse_{label}"] = (
                    int(metrics[m] - value > sim.TOLERANCE) if value is not None else None
                )
        for name, value in metrics.items():
            near(check[name], value, f"{name} at budget {k}")
        scores.append(metrics)
        if k in (0, 12):
            endpoint_errors.append(errs)
    require(record["action_order"] == "|".join(order)
            and int(record["completed_actions"]) == len(order)
            and int(record["valid_checkpoints"]) == sum(bool(s) for s in scores)
            and int(record["multichoice_actions"]) == multi_count
            and int(record["score_tie_actions"]) == tie_count, "Trajectory count/order mismatch")
    for window, budgets in bench.WINDOWS.items():
        for metric in bench.METRICS:
            values = [scores[b].get(metric) for b in budgets]
            value = fmean(values) if all(x is not None for x in values) else None
            near(record[f"{window}_{metric}"], value, f"Trajectory window {metric}")
    return order, endpoint_errors


def audit_paired(output, trajectory_rows, checkpoint_rows, summary):
    # Rebuild order/seed aggregation from typed CSV values independently of the exporter.
    by_key = defaultdict(dict)
    for row in checkpoint_rows:
        by_key[row["regime"], row["seed"], row["policy"], row["budget"]][row["tie_seed"]] = row
    for row in trajectory_rows:
        for window in bench.WINDOWS:
            by_key[row["regime"], row["seed"], row["policy"], window][row["tie_seed"]] = {
                m: row[f"{window}_{m}"] for m in bench.METRICS
            }

    def mean_slots(values):
        return fmean(values) if all(v is not None for v in values) else None

    def within(regime, seed, policy, window, metric):
        rows = by_key[regime, str(seed), policy, window]
        require(set(rows) == {str(t) for t in sim.TIE_SEEDS}, "Tie seed slots")
        return mean_slots([float(r[metric]) if r[metric] else None for r in rows.values()])

    def paired(regime, seed, left, right, window, metric):
        a, b = (within(regime, seed, p, window, metric) for p in (left, right))
        return a - b if a is not None and b is not None else None

    def value_by_seed(regime, seed, func, *args):
        if regime == "pooled":
            return mean_slots([func(r, seed, *args) for r in sim.REGIMES])
        return func(regime, seed, *args)

    pair_rows = list(load_csv(output / "paired_seed_differences.csv", bench.PAIR_FIELDS))
    pair_index = {
        (p["regime"], int(p["seed"]), p["left"], p["right"], p["window"], p["metric"]): p
        for p in pair_rows
    }
    require(len(pair_rows) == len(pair_index), "Duplicate paired seed rows")

    def check_stats(item, values):
        valid = [v for v in values if v is not None]
        n = len(valid)
        require(item["n"] == n and item["planned"] == len(values), "Paired denominator")
        near(item["mean"], fmean(valid) if n else None, "Aggregate mean")
        sd = stdev(valid) if n > 1 else None
        near(item["sd"], sd, "Sample SD")
        near(item["mcse"], sd / n ** .5 if sd is not None else None, "MCSE")

    for p in summary["paired"]:
        args = p["left"], p["right"], p["window"], p["metric"]
        values = [value_by_seed(p["regime"], seed, paired, *args) for seed in sim.BENCHMARK_SEEDS]
        check_stats(p, values)
        if p["window"] in bench.WINDOWS or p["metric"] in ("mae", "rmse"):
            for seed, value in zip(sim.BENCHMARK_SEEDS, values, strict=True):
                row = pair_index.pop((p["regime"], seed, *args))
                near(row["difference"], value, "Saved paired seed contrast")
                require(row["status"] == ("undefined" if value is None else "defined"),
                        "Paired seed status")
    require(not pair_index, "Unmatched paired rows")
    for p in summary["curves_and_windows"]:
        values = [value_by_seed(p["regime"], seed, within, p["policy"], p["window"], p["metric"])
                  for seed in sim.BENCHMARK_SEEDS]
        check_stats(p, values)
    return len(pair_rows)


def audit(output):
    execution = json.loads((output / "execution.json").read_text())
    for name, digest in execution["artifact_sha256"].items():
        require(bench.sha256(output / name) == digest, f"Artifact hash mismatch: {name}")
    summary = json.loads((output / "summary.json").read_text())
    failures = json.loads((output / "failures.json").read_text())
    scenarios = json.loads((output / "scenarios.json").read_text())
    progress = [json.loads(s) for s in (output / "scenario_progress.jsonl").read_text().splitlines()]
    require(scenarios == progress, "Manifest/progress disagreement")
    manifest = {(r["regime"], str(r["seed"])): r for r in scenarios}
    expected = {(r, str(s)) for r in sim.REGIMES for s in sim.BENCHMARK_SEEDS}
    require(set(manifest) == expected and len(scenarios) == len(expected), "Scenario roster")
    for row in scenarios:
        validate_manifest(row)
    for seed in sim.BENCHMARK_SEEDS:
        for field in ("latent_standard_normals", "candidate_standard_normals", "evaluator_standard_normals"):
            first = manifest[next(iter(sim.REGIMES)), str(seed)][field]
            require(all(manifest[r, str(seed)][field] == first for r in sim.REGIMES), "Pairing")

    action_rows = list(load_csv(output / "actions.csv", bench.ACTION_FIELDS))
    checkpoint_rows = list(load_csv(output / "checkpoints.csv", bench.CHECKPOINT_FIELDS))
    trajectory_rows = list(load_csv(output / "trajectories.csv", bench.TRAJECTORY_FIELDS))
    actions, checkpoints = grouped(action_rows), grouped(checkpoint_rows)
    counts = summary["counts"]
    require((len(expected), len(trajectory_rows), len(action_rows), len(checkpoint_rows), len(failures))
            == (counts["scenarios"], counts["trajectories"], counts["action_slots"],
                counts["checkpoint_slots"], counts["failures"]), "Summary counts")
    expected_keys = {(r, s, p, str(t)) for r, s in expected for p in sim.POLICIES for t in sim.TIE_SEEDS}
    require(set(actions) == set(checkpoints) == {table_key(r) for r in trajectory_rows}
            == expected_keys and len(trajectory_rows) == len(expected_keys), "Trajectory roster")

    first_pass, common_endpoints = {}, {}
    for row in trajectory_rows:
        key = table_key(row)
        order, endpoints = audit_trajectory(row, actions[key], checkpoints[key], manifest[key[:2]])
        if row["status"] != "complete":
            continue
        require(len(order) == 12 and len(endpoints) == 2, "Incomplete complete trajectory")
        if key[2] == "balanced":
            first_pass[key[:2] + key[3:]] = order[:6]
        if key[2] == "residual_priority":
            require(order[:6] == first_pass.get(key[:2] + key[3:], order[:6]),
                    "Matched first-pass order")
        expected_pair = common_endpoints.setdefault(key[:2], endpoints)
        np.testing.assert_allclose(endpoints, expected_pair, rtol=0, atol=sim.TOLERANCE)
    n_pairs = audit_paired(output, trajectory_rows, checkpoint_rows, summary)
    return {"status": "passed", "trajectories": len(trajectory_rows),
            "action_slots": len(action_rows), "checkpoint_slots": len(checkpoint_rows),
            "paired_seed_rows": n_pairs, "recorded_benchmark_failures": len(failures),
            "audit_numeric_absolute_tolerance": AUDIT_ATOL}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args()
    print(bench.json_text(audit(args.results)), end="")


if __name__ == "__main__":
    main()
