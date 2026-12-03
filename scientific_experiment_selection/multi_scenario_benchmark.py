"""Run Issue #41 with frozen policies and write synthetic aggregate evidence."""
import argparse
import csv
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path
import platform
from statistics import fmean, mean, stdev
import sys

from .adaptive_selection import PrototypeShiftSelector, run_adaptive_selection
from .logistic import FitRecord, LogisticAdapter, MODEL_CONFIG, dependency_versions
from .multi_scenario_generator import REGIMES, SCENARIO_SEEDS, batch_transform, make_scenario, manifest
from .selection import CoverageSelector, RandomSelector, RunResult, run_selection
from .spectral import GRID

BUDGET = 12
EARLY_BUDGETS = (0, 1, 2, 3)
RANDOM_SEEDS = (7, 11, 19)
RANDOM_RUNS = tuple(f'random-{seed}' for seed in RANDOM_SEEDS)
POLICIES = ('random', 'coverage', 'adaptive-v1')
METRICS = ('balanced_accuracy', 'sensitivity', 'specificity')


@dataclass(frozen=True)
class Trajectory:
    result: RunResult | None
    fits: tuple[FitRecord, ...]
    error: str | None = None


def protocol():
    return {
        'generator': manifest(),
        'representation': 'A / Raw/Full',
        'feature_width': len(GRID),
        'model_config': dict(MODEL_CONFIG),
        'random_policy_seeds': RANDOM_SEEDS,
        'budgets': tuple(range(BUDGET + 1)),
        'early_budgets': EARLY_BUDGETS,
        'metrics': METRICS,
        'dispersion': 'sample SD across scenario seeds, no inferential uncertainty',
        'random_comparator': 'mean of all three complete random trajectories within each scenario',
        'failed_pair': 'undefined if Adaptive V1 or any constituent comparator trajectory is missing',
    }


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def run_scenario(scenario, budget=BUDGET):
    """Run fresh policy and model instances against exactly the same realization."""
    selectors = {name: RandomSelector(seed) for name, seed in zip(RANDOM_RUNS, RANDOM_SEEDS, strict=True)}
    selectors.update(coverage=CoverageSelector())
    adaptive = PrototypeShiftSelector()
    selectors[adaptive.name] = adaptive
    runs = {}
    for name, selector in selectors.items():
        model = LogisticAdapter('A')
        try:
            if name == adaptive.name:
                result = run_adaptive_selection(scenario, selector, budget, model)
            else:
                result = run_selection(scenario, selector, budget, model, evaluation='condition_balanced')
        except Exception as exc:
            # Preserve the failing slot and continue the predeclared matrix.
            runs[name] = Trajectory(None, model.fit_trace, f'{type(exc).__name__}: {exc}')
        else:
            expected = list(range(budget + 1))
            if [point.spent for point in result.curve] != expected or len(model.fit_trace) != len(expected):
                runs[name] = Trajectory(result, model.fit_trace, 'Incomplete matched-budget trajectory')
            else:
                runs[name] = Trajectory(result, model.fit_trace)
    return runs


def curve_summary(curve):
    return {
        'curve': curve,
        'budget_mean_ba': fmean(point['balanced_accuracy'] for point in curve),
        'early_mean_ba': fmean(curve[k]['balanced_accuracy'] for k in EARLY_BUDGETS if k < len(curve)),
    }


def scenario_policies(runs):
    scores = {}
    for label, members in zip(POLICIES, (RANDOM_RUNS, ('coverage',), ('adaptive-v1',)), strict=True):
        if any(runs[name].error for name in members):
            continue
        curves = (runs[name].result.curve for name in members)
        scores[label] = curve_summary([
            {metric: mean(getattr(point, metric) for point in points) for metric in METRICS}
            for points in zip(*curves, strict=True)
        ])
    return scores


def paired_differences(runs):
    scores = scenario_policies(runs)
    if 'adaptive-v1' not in scores:
        return {}
    adaptive = scores['adaptive-v1']['curve']
    return {
        comparator: curve_summary([
            {metric: a[metric] - b[metric] for metric in METRICS}
            for a, b in zip(adaptive, scores[comparator]['curve'], strict=True)
        ])
        for comparator in ('random', 'coverage') if comparator in scores
    }


def describe(values):
    return {
        'n': len(values),
        'mean': fmean(values) if values else None,
        'sd': stdev(values) if len(values) > 1 else None,
    }


def summarize(series):
    """Take a descriptive summary over scenario seeds for one regime/estimand."""
    return {
        'budget_mean_ba': describe([score['budget_mean_ba'] for score in series]),
        'early_mean_ba': describe([score['early_mean_ba'] for score in series]),
        'curve': [
            {metric: describe([score['curve'][k][metric] for score in series]) for metric in METRICS}
            for k in range(BUDGET + 1)
        ],
    }


def benchmark():
    dependencies = dependency_versions()
    settings = protocol()
    report = {
        'data_kind': 'fabricated-synthetic-only',
        'protocol': settings,
        'protocol_sha256': fingerprint(settings),
        'python': platform.python_version(),
        'dependencies': dependencies,
        'counts': {},
        'regimes': {},
        'scenarios': [],
    }
    for regime in REGIMES:
        scores, pairs = [], []
        for seed in SCENARIO_SEEDS:
            scenario = make_scenario(regime, seed)
            runs = run_scenario(scenario)
            scores.append(scenario_policies(runs))
            pairs.append(paired_differences(runs))
            report['scenarios'].append({
                'regime': regime,
                'seed': seed,
                'transform': asdict(batch_transform(regime, seed)),
                'source_sha256': fingerprint([asdict(g) for g in scenario.initial]),
                'acquisition_sha256': fingerprint([asdict(g) for g in scenario.outcomes]),
                'evaluation_sha256': fingerprint([asdict(g) for g in scenario.holdout]),
                'runs': runs,
                'paired': pairs[-1],
            })
            print(f'{regime} / {seed}: {sum(r.error is None for r in runs.values())}/5 complete',
                  file=sys.stderr, flush=True)
        report['regimes'][regime] = {
            'policies': {p: summarize([row[p] for row in scores if p in row]) for p in POLICIES},
            'adaptive_minus': {p: summarize([row[p] for row in pairs if p in row]) for p in POLICIES[:2]},
        }
    runs = [run for scenario in report['scenarios'] for run in scenario['runs'].values()]
    report['counts'] = {
        'scenarios': len(report['scenarios']),
        'trajectories_planned': len(REGIMES) * len(SCENARIO_SEEDS) * (len(RANDOM_RUNS) + 2),
        'trajectories_complete': sum(run.error is None for run in runs),
        'trajectories_failed': sum(run.error is not None for run in runs),
        'checkpoints_planned': len(REGIMES) * len(SCENARIO_SEEDS) * (len(RANDOM_RUNS) + 2) * (BUDGET + 1),
        'checkpoints_reported': sum(len(run.result.curve) for run in runs if run.result is not None),
        'successful_fits': sum(len(run.fits) for run in runs),
    }
    return report


def _write_csv(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as output:
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(fields)
        writer.writerows(rows)


def write_report(report, directory):
    directory.mkdir(parents=True, exist_ok=True)
    checkpoints, trajectories, comparisons = [], [], []
    provenance = {key: val for key, val in report.items() if key != 'scenarios'}
    provenance['scenarios'] = []
    for scenario in report['scenarios']:
        key = (scenario['regime'], scenario['seed'])
        provenance['scenarios'].append({k: v for k, v in scenario.items() if k not in ('runs', 'paired')})
        for policy, run in scenario['runs'].items():
            result = run.result
            curve = () if result is None else result.curve
            complete = run.error is None
            trajectories.append((
                *key, policy, 'complete' if complete else 'failed', run.error, len(run.fits), len(curve),
                result.stop_reason if result else None,
                fmean(point.balanced_accuracy for point in curve) if complete else None,
                fmean(curve[k].balanced_accuracy for k in EARLY_BUDGETS if k < len(curve)) if complete else None,
            ))
            for k, (point, fit) in enumerate(zip(curve, run.fits)):
                action = result.actions[k - 1] if k else None
                checkpoints.append((
                    *key, policy, point.spent, action.group_id if action else None,
                    action.cost if action else 0, fit.sample_count, fit.n_iter, fit.converged,
                    *(getattr(point, metric) for metric in METRICS),
                ))
        for baseline, comparison in scenario['paired'].items():
            for budget, point in enumerate(comparison['curve']):
                comparisons.append((
                    *key, baseline, budget, *(point[m] for m in METRICS),
                    comparison['budget_mean_ba'], comparison['early_mean_ba'],
                ))

    prefix = ('regime', 'scenario_seed')
    _write_csv(directory / 'checkpoints.csv',
               (*prefix, 'policy', 'budget', 'acquisition_id', 'cost', 'training_wells', 'fit_iterations',
                'fit_converged', *METRICS), checkpoints)
    _write_csv(directory / 'trajectories.csv',
               (*prefix, 'policy', 'status', 'error', 'successful_fits', 'checkpoints_reported', 'stop_reason',
                'budget_mean_ba', 'early_mean_ba'), trajectories)
    _write_csv(directory / 'paired_differences.csv',
               (*prefix, 'comparator', 'budget', *METRICS, 'budget_mean_ba', 'early_mean_ba'), comparisons)
    (directory / 'summary.json').write_text(
        json.dumps(provenance, indent=2, allow_nan=False) + '\n', encoding='utf-8',
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--protocol', action='store_true', help='Print the frozen protocol without fitting')
    mode.add_argument('--output-dir', type=Path, help='Fit the complete matrix and write result files here')
    args = parser.parse_args()
    if args.protocol:
        print(json.dumps(protocol(), indent=2, allow_nan=False))
        return 0

    report = benchmark()
    write_report(report, args.output_dir)
    print(json.dumps(report['counts'], indent=2))
    return int(report['counts']['trajectories_failed'] != 0)


if __name__ == '__main__':
    raise SystemExit(main())
