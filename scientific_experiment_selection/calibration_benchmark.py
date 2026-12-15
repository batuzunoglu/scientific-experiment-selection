"""Execute the locked Issue #13 matrix or print its pre-evaluation protocol."""
import argparse
from collections import defaultdict
import csv
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import platform
import statistics
import sys
from time import perf_counter

import numpy as np

from . import synthetic_calibration as sim
from .nes_protocol import ACQUISITION, LEVELS, SPECIES


WINDOWS = {
    "primary_1_11": tuple(range(1, 12)),
    "early_1_6": tuple(range(1, 7)),
    "late_7_11": tuple(range(7, 12)),
    "source_0": (0,),
    "full_12": (12,),
}
CONTRASTS = (
    ("uncertainty", "uniform"), ("uncertainty", "balanced"),
    ("bayesian_design", "uniform"), ("bayesian_design", "balanced"),
    ("bayesian_design", "uncertainty"), ("residual_priority", "balanced"),
)
METRICS = (
    "mae", "rmse", "bias", "coverage_95", "working_expected_coverage_95",
    "generating_expected_coverage_95",
    "mean_interval_width", "latent_variance", "predictive_variance",
    "mae_worse_baseline", "mae_worse_previous", "rmse_worse_baseline",
    "rmse_worse_previous", "species_covered",
)
KEY = ("regime", "seed", "policy", "tie_seed")
ACTION_FIELDS = KEY + (
    "budget", "status", "candidate_id", "level", "species", "cost",
    "eligible_ids", "eligible_count", "policy_score", "candidate_latent_variance",
    "integrated_variance_reduction", "observed_residual", "posterior", "error",
)
CHECKPOINT_FIELDS = KEY + ("budget", "status") + METRICS + ("error",)
TRAJECTORY_FIELDS = KEY + (
    "status", "completed_actions", "valid_checkpoints", "invalid_actions",
    "multichoice_actions", "score_tie_actions", "action_order", "error",
) + tuple(f"{window}_{metric}" for window in WINDOWS for metric in METRICS)
PAIR_FIELDS = ("regime", "seed", "left", "right", "window", "metric", "difference", "status")
CODE_FILES = (
    "scientific_experiment_selection/synthetic_calibration.py",
    "scientific_experiment_selection/calibration_benchmark.py",
    "scientific_experiment_selection/calibration_audit.py",
    "scientific_experiment_selection/calibration_plots.py",
    "scientific_experiment_selection/nes_protocol.py",
    "scientific_experiment_selection/selection.py",
    "tests/test_synthetic_calibration.py",
)


def protocol():
    return {
        "study": "Issue 13 synthetic known-identity calibration",
        "evidence": "simulated residual space, no spectra or fitted source model",
        "species": SPECIES, "levels_ppm": LEVELS,
        "candidate_draw_order": ACQUISITION,
        "candidate_designs": [asdict(d) for d in sim.CANDIDATES],
        "evaluator_draw_order": [asdict(d) for d in sim.TARGETS],
        "target_grid": "six species by three levels, equal weights 1/18",
        "x": "(c-10)/10", "source_prediction": "p=c-d",
        "synthetic_residual": "d=a_s+b_s*x+q_s*x^2+epsilon",
        "regime_parameter_order": ["common_intercept_sd", "species_intercept_sd",
                                   "slope_sd", "quadratic_sd", "noise_sd"],
        "regimes": sim.REGIMES,
        "role_entropy": "[20261214, seed, role] (tie/order adds tie_seed after role 3)",
        "roles": {"0": "standard normal common, six intercepts, six slopes, six quadratics",
                  "1": "candidate standard normals", "2": "evaluator standard normals",
                  "3": "uniform over sorted eligible candidate IDs via Generator.integers"},
        "rng": "NumPy Generator(PCG64(SeedSequence)); default SeedSequence pool",
        "scenario_seeds": list(sim.BENCHMARK_SEEDS), "tie_seeds": sim.TIE_SEEDS,
        "cost": "one proxy unit per candidate, without replacement",
        "budgets": list(range(len(ACQUISITION) + 1)),
        "prior_means": [0, 0], "prior_covariance": [[4, 0], [0, 1]],
        "likelihood_variance": sim.NOISE_VARIANCE,
        "policies": dict(zip(sim.POLICIES, (
            "uniform remaining",
            "uniform minimum-count species candidates",
            "minimum-count species, highest remaining level per eligible species",
            "balanced through k=6, then maximum first acquired absolute residual",
            "maximum latent candidate variance",
            "maximum reduction of integrated latent prediction variance",
        ), strict=True)),
        "absolute_tie_tolerance": sim.TOLERANCE,
        "endpoint_prediction_absolute_tolerance_ppm": sim.TOLERANCE,
        "metrics": METRICS, "windows": WINDOWS, "contrasts": CONTRASTS,
        "score": "predicted minus nominal error; equal weight per independent generated preparation",
        "working_interval": {"probability": 0.95, "z": sim.Z95,
                             "variance": "latent plus fixed likelihood variance",
                             "generating_expected_coverage": "score-only Gaussian probability "
                             "using true simulated latent shift and preparation noise"},
        "reporting": {
            "deterioration": "positive MAE or RMSE increase > 1e-12 ppm; previous undefined at k=0",
            "relative_deterioration": "mean of binary indicators within each budget and window",
            "pooled": "mean of three orderings within regime/seed, then eight regimes within seed",
            "monte_carlo": "sample SD and SD/sqrt(n) of complete seed means only",
            "failed": "retain all slots, mark missing comparisons undefined; no imputation",
        },
        "planned": {"scenarios": 160, "trajectories": 2880, "actions": 34560, "checkpoints": 37440},
    }


def json_text(data):
    return json.dumps(data, indent=2, allow_nan=False) + "\n"


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, data):
    path.write_text(json_text(data), encoding="utf-8")


def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def load_freeze(path):
    manifest = json.loads(path.read_text(encoding="utf-8"))
    root = Path(__file__).resolve().parent.parent
    if dict(manifest["code_hashes"]) != {p: sha256(root / p) for p in CODE_FILES}:
        raise ValueError("Source differs from the tested freeze")
    spec = path.with_name("protocol.json")
    if (sha256(spec) != manifest["protocol_sha256"]
            or spec.read_text(encoding="utf-8") != json_text(protocol())):
        raise ValueError("Frozen protocol does not match executable protocol")
    if platform.python_version() != manifest["python"] or np.__version__ != manifest["numpy"]:
        raise ValueError("Runtime differs from the tested freeze")
    return manifest


def worse(value, reference):
    return int(value - reference > sim.TOLERANCE)


def trajectory(scenario, key):
    """Record acquisition and independently score each available immutable state."""
    rng = sim.rng_for(key["seed"], 3, key["tie_seed"])
    oracle = sim.make_oracle(scenario)
    states = [sim.initial_state()]
    actions, checkpoints, failures = [], [], []
    invalid = 0
    error = ""
    for k in range(1, len(ACQUISITION) + 1):
        row = {**key, "budget": k, "status": "unavailable"}
        if not error:
            phase = "select"
            try:
                state = states[-1]
                decision = sim.select(key["policy"], state, rng)
                design = decision.design
                if design not in state.remaining or design not in decision.eligible:
                    invalid += 1
                    raise ValueError("Policy requested an invalid action")
                post = state.posteriors[design.species]
                row.update(candidate_id=design.group_id, level=design.level,
                           species=SPECIES[design.species], cost=design.cost,
                           eligible_ids="|".join(d.group_id for d in decision.eligible),
                           eligible_count=len(decision.eligible), policy_score=decision.score,
                           candidate_latent_variance=post.variance(design.x),
                           integrated_variance_reduction=post.utility(design.x))
                phase = "acquire"
                observed = oracle.reveal(design.group_id)
                row["observed_residual"] = observed.residual
                state = sim.apply_observation(state, observed)
                states.append(state)
                row.update(status="complete", posterior=json.dumps(
                    asdict(state.posteriors[design.species]), separators=(",", ":")))
            except (ValueError, ArithmeticError, IndexError, RuntimeError) as exc:
                error = f"{type(exc).__name__}: {exc}"
                row.update(status="failed", error=error)
                failures.append({**key, "budget": k, "stage": phase, "error": error})
        actions.append(row)

    for k in range(len(ACQUISITION) + 1):
        row = {**key, "budget": k, "status": "unavailable"}
        if k < len(states):
            try:
                metrics = sim.score(states[k].posteriors, scenario)
                metrics["species_covered"] = len({o.design.species for o in states[k].acquired})
                for name in ("mae", "rmse"):
                    baseline = checkpoints[0].get(name) if k else metrics[name]
                    previous = checkpoints[k - 1].get(name) if k else None
                    metrics[f"{name}_worse_baseline"] = (
                        worse(metrics[name], baseline) if baseline is not None else None
                    )
                    metrics[f"{name}_worse_previous"] = (
                        worse(metrics[name], previous) if previous is not None else None
                    )
                row.update(metrics, status="complete")
            except (ValueError, ArithmeticError, IndexError, RuntimeError) as exc:
                error = f"{type(exc).__name__}: {exc}"
                row.update(status="failed", error=error)
                failures.append({**key, "budget": k, "stage": "score", "error": error})
        checkpoints.append(row)

    acquired = [a for a in actions if a["status"] == "complete"]
    result = {
        **key, "status": "incomplete" if failures else "complete",
        "completed_actions": len(acquired),
        "valid_checkpoints": sum(c["status"] == "complete" for c in checkpoints),
        "invalid_actions": invalid,
        "multichoice_actions": sum(a["eligible_count"] > 1 for a in acquired),
        "score_tie_actions": sum(a["eligible_count"] > 1 and a["policy_score"] is not None
                                 for a in acquired),
        "action_order": "|".join(a["candidate_id"] for a in acquired),
        "error": error,
    }
    for name, window in WINDOWS.items():
        for metric in METRICS:
            result[f"{name}_{metric}"] = complete_mean(
                [checkpoints[k].get(metric) for k in window]
            )
    return actions, checkpoints, result, failures, states


def complete_mean(values):
    if values and all(v is not None for v in values):
        return statistics.fmean(values)
    return None


def describe(values, planned):
    valid = [v for v in values if v is not None]
    n = len(valid)
    sd = statistics.stdev(valid) if n >= 2 else None
    return {
        "n": n, "planned": planned, "mean": complete_mean(valid),
        "sd": sd, "mcse": sd / n ** 0.5 if sd is not None else None,
    }


def summarize(checkpoints, trajectories, regimes, seeds):
    """Average orderings first. The pooled unit is one complete eight-regime seed."""
    slots = defaultdict(list)
    for row in checkpoints:
        slots[row["regime"], row["seed"], row["policy"], str(row["budget"])].append(row)
    for row in trajectories:
        for window in WINDOWS:
            slots[row["regime"], row["seed"], row["policy"], window].append({
                metric: row.get(f"{window}_{metric}") for metric in METRICS
            })
    windows = tuple(str(k) for k in range(len(ACQUISITION) + 1)) + tuple(WINDOWS)
    curves, pairs, paired_summaries = [], [], []

    def paired_aggregate(grid, regime):
        if regime != "pooled":
            return [grid[(regime, seed)] for seed in seeds]
        return [complete_mean([grid[(r, seed)] for r in regimes]) for seed in seeds]

    for window in windows:
        for metric in METRICS:
            means = {}
            for policy in sim.POLICIES:
                grid = {}
                for regime in regimes:
                    for seed in seeds:
                        rows = slots[regime, seed, policy, window]
                        grid[regime, seed] = complete_mean(
                            [row.get(metric) for row in rows]
                        ) if len(rows) == len(sim.TIE_SEEDS) else None
                means[policy] = grid
                for regime in (*regimes, "pooled"):
                    curves.append({"regime": regime, "policy": policy, "window": window,
                                   "metric": metric, **describe(
                                       paired_aggregate(grid, regime), len(seeds))})
            for left, right in CONTRASTS:
                diff = {}
                for regime in regimes:
                    for seed in seeds:
                        a, b = means[left][regime, seed], means[right][regime, seed]
                        diff[regime, seed] = a - b if a is not None and b is not None else None
                for regime in (*regimes, "pooled"):
                    values = paired_aggregate(diff, regime)
                    paired_summaries.append({
                        "regime": regime, "left": left, "right": right, "window": window,
                        "metric": metric, **describe(values, len(seeds)),
                        "negative": sum(v is not None and v < -sim.TOLERANCE for v in values),
                        "tie": sum(v is not None and abs(v) <= sim.TOLERANCE for v in values),
                        "positive": sum(v is not None and v > sim.TOLERANCE for v in values),
                    })
                    if window in WINDOWS or metric in ("mae", "rmse"):
                        for seed, value in zip(seeds, values, strict=True):
                            pairs.append({"regime": regime, "seed": seed, "left": left, "right": right,
                                          "window": window, "metric": metric, "difference": value,
                                          "status": "defined" if value is not None else "undefined"})
    return curves, paired_summaries, pairs


def compare_states(reference, candidate, evaluator):
    # Compare the preparation-wise corrected predictions via their signed errors.
    a = sim.predictive_errors(reference.posteriors, evaluator)[0]
    b = sim.predictive_errors(candidate.posteriors, evaluator)[0]
    return float(np.max(np.abs(a - b)))


def run_matrix(output, freeze):
    started = perf_counter()
    actions, checkpoints, trajectories, failures, scenarios = [], [], [], [], []
    maximum_endpoint_delta = 0.0
    for regime in sim.REGIMES:
        for seed in sim.BENCHMARK_SEEDS:
            scenario, scenario_manifest = sim.generate_scenario(regime, seed)
            scenarios.append(scenario_manifest)
            start_action, start_checkpoint, start_trajectory = len(actions), len(checkpoints), len(trajectories)
            first_pass = {}
            endpoints = None
            for policy in sim.POLICIES:
                for tie_seed in sim.TIE_SEEDS:
                    key = dict(zip(KEY, (regime, seed, policy, tie_seed), strict=True))
                    a, c, t, f, states = trajectory(scenario, key)
                    actions.extend(a)
                    checkpoints.extend(c)
                    trajectories.append(t)
                    failures.extend(f)
                    if f:
                        continue
                    if endpoints is None:
                        endpoints = (states[0], states[-1])
                    delta = max(compare_states(r, s, scenario.evaluator)
                                for r, s in zip(endpoints, (states[0], states[-1]), strict=True))
                    maximum_endpoint_delta = max(delta, maximum_endpoint_delta)
                    if delta > sim.TOLERANCE:
                        failures.append({**key, "stage": "invariant", "error": "Endpoint mismatch"})
                    first = t["action_order"].split("|")[:len(SPECIES)]
                    if policy == "balanced":
                        first_pass[tie_seed] = first
                    if policy == "residual_priority" and first_pass.get(tie_seed, first) != first:
                        failures.append({**key, "stage": "invariant", "error": "First-pass mismatch"})
            # Retain each completed scenario before starting the next one.
            with (output / "scenario_progress.jsonl").open("a", encoding="utf-8") as f:
                f.write(json.dumps(scenario_manifest, allow_nan=False) + "\n")
            for name, rows, fields in (
                ("actions", actions[start_action:], ACTION_FIELDS),
                ("checkpoints", checkpoints[start_checkpoint:], CHECKPOINT_FIELDS),
                ("trajectories", trajectories[start_trajectory:], TRAJECTORY_FIELDS),
            ):
                path = output / f"{name}.csv"
                fresh = not path.exists()
                with path.open("a", encoding="utf-8", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=fields)
                    if fresh:
                        writer.writeheader()
                    writer.writerows(rows)
            write_json(output / "failures.json", failures)

    curves, contrasts, pairs = summarize(checkpoints, trajectories, tuple(sim.REGIMES),
                                          tuple(sim.BENCHMARK_SEEDS))
    write_csv(output / "paired_seed_differences.csv", pairs, PAIR_FIELDS)
    write_json(output / "scenarios.json", scenarios)
    write_json(output / "summary.json", {
        "counts": {
            "scenarios": len(scenarios), "trajectories": len(trajectories),
            "complete_trajectories": sum(t["status"] == "complete" for t in trajectories),
            "action_slots": len(actions), "complete_actions": sum(t["completed_actions"] for t in trajectories),
            "checkpoint_slots": len(checkpoints), "valid_checkpoints": sum(t["valid_checkpoints"] for t in trajectories),
            "invalid_actions": sum(t["invalid_actions"] for t in trajectories),
            "multichoice_actions": sum(t["multichoice_actions"] for t in trajectories),
            "score_tie_actions": sum(t["score_tie_actions"] for t in trajectories),
            "failures": len(failures),
        },
        "maximum_endpoint_prediction_difference_ppm": maximum_endpoint_delta,
        "curves_and_windows": curves, "paired": contrasts,
    })
    write_json(output / "execution.json", {
        "freeze_sha256": sha256(freeze), "argv": sys.argv,
        "python": sys.version, "numpy": np.__version__, "platform": platform.platform(),
        "elapsed_seconds": perf_counter() - started,
        "artifact_sha256": {p.name: sha256(p) for p in sorted(output.iterdir())},
    })
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--protocol", action="store_true")
    group.add_argument("--output-dir", type=Path)
    parser.add_argument("--freeze", type=Path)
    args = parser.parse_args()
    if args.protocol:
        print(json_text(protocol()), end="")
        return 0
    if args.freeze is None:
        parser.error("--freeze is required for execution")
    load_freeze(args.freeze)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    return int(run_matrix(args.output_dir, args.freeze))


if __name__ == "__main__":
    raise SystemExit(main())
