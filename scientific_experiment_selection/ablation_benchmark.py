"""Execute the frozen Issue #45 synthetic ablation and verify Issue #41 reproduction."""
import argparse
import csv
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import platform
from statistics import fmean, mean
import sys

from .adaptive_ablation import FrozenSourceDifficulty, TFAFirstCoverage, UpdatedLRZeroShift, is_tfa, run_difficulty_control
from .logistic import LogisticAdapter, dependency_versions
from .multi_scenario_benchmark import (
    BUDGET, EARLY_BUDGETS, METRICS, RANDOM_RUNS, Trajectory, _write_csv, describe, fingerprint,
    protocol as original_protocol, run_scenario as run_original,
)
from .multi_scenario_generator import REGIMES, SCENARIO_SEEDS, batch_transform, make_scenario
from .selection import run_selection

BUDGETS = tuple(range(BUDGET + 1))
WINDOWS = {'early': EARLY_BUDGETS, 'full': BUDGETS}
ORIGINAL_RUNS = (*RANDOM_RUNS, 'coverage', 'adaptive-v1')
CONTROLS = (TFAFirstCoverage, FrozenSourceDifficulty, UpdatedLRZeroShift)
RUN_NAMES = (*ORIGINAL_RUNS, *(selector.name for selector in CONTROLS))
POLICIES = ('random', *RUN_NAMES[len(RANDOM_RUNS):])
CONTRASTS = (
    ('tfa-first-coverage', 'coverage'),
    ('updated-lr-zero-shift', 'frozen-source-difficulty'),
    ('adaptive-v1', 'updated-lr-zero-shift'),
    ('adaptive-v1', 'tfa-first-coverage'),
    ('adaptive-v1', 'frozen-source-difficulty'),
    ('adaptive-v1', 'random'),
    ('adaptive-v1', 'coverage'),
)
TIE_TOLERANCE = 1e-12
REFERENCE = Path(__file__).resolve().parents[1] / 'docs/results/multi_scenario'
REFERENCE_SHA256 = {
    'checkpoints.csv': 'aea24b1876f8282562adb4306d3737aeba954f21cbd5b872816c6523dc8de710',
    'summary.json': '39eb2c4ef670b4e01ad57ca6d226e5ebb5f5d87eeee226c91a05e2fe2e3ba2ea',
}
GENERATOR_SHA256 = '895e2d0fe9a6f2819a232e7e766e4077c297896c9329ae1d05087eae54edc858'
ROLE_KEYS = ('source_sha256', 'acquisition_sha256', 'evaluation_sha256')
REPRODUCTION_FIELDS = ('acquisition_id', 'cost', *METRICS)
WINDOW_FIELDS = tuple(f'{window}_{metric}' for window in WINDOWS for metric in METRICS)


def protocol():
    n = len(REGIMES) * len(SCENARIO_SEEDS)
    return {
        'issue': 45,
        'decision': 'D-025',
        'scope': 'exploratory fabricated-synthetic-only, exposed Issue #41 grid',
        'issue_41_protocol': original_protocol(),
        'generator_source_sha256': GENERATOR_SHA256,
        'reference': {'merge_commit': '179316be', 'sha256': REFERENCE_SHA256,
                      'exact_checkpoint_fields': REPRODUCTION_FIELDS, 'role_fingerprints': ROLE_KEYS},
        'policy_trajectories': RUN_NAMES,
        'controls': {
            'tfa-first-coverage': 'lexical least affordable nominal TFA, then Coverage with full history',
            'frozen-source-difficulty': 'fixed descending source-only zero-shift difficulty rank, lexical ties',
            'updated-lr-zero-shift': 'current fitted LR/scaler difficulty at the source prototype, lexical ties',
        },
        'score': '-ln(max(probability of nominal class, 1e-12))',
        'contrasts': [{'left': left, 'right': right, 'primary': i < 4}
                      for i, (left, right) in enumerate(CONTRASTS)],
        'window_budgets': WINDOWS,
        'window_reduction': 'arithmetic mean of matched checkpoints for each metric',
        'grid_reduction': 'equally weighted valid scenarios',
        'failed_pair': 'undefined if any constituent trajectory is incomplete',
        'ba_tie_tolerance': TIE_TOLERANCE,
        'ceiling': 'balanced accuracy exactly 1',
        'diagnostics': ('first different acquisition at positive budget for complete ordered pairs',
                        'cumulative nominal TFA acquisitions at all available checkpoints',
                        'zero sensitivity and zero specificity flags'),
        'planned': {'scenarios': n, 'trajectories': n * len(RUN_NAMES),
                    'checkpoints': n * len(RUN_NAMES) * len(BUDGETS)},
    }


def load_reference(directory):
    for name, expected in REFERENCE_SHA256.items():
        if sha256((directory / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Issue #41 reference checksum mismatch: {name}')
    report = json.loads((directory / 'summary.json').read_text(encoding='utf-8'))
    roles = {(r['regime'], r['seed']): {key: r[key] for key in ROLE_KEYS} for r in report['scenarios']}
    with (directory / 'checkpoints.csv').open(encoding='utf-8', newline='') as stream:
        checkpoints = {
            (row['regime'], int(row['scenario_seed']), row['policy'], int(row['budget'])): {
                'acquisition_id': row['acquisition_id'], 'cost': int(row['cost']),
                **{metric: float(row[metric]) for metric in METRICS},
            }
            for row in csv.DictReader(stream)
        }
    return checkpoints, roles


def compare_checkpoint(actual, expected):
    if actual is None:
        return 'checkpoint_unavailable'
    return ','.join(field for field in REPRODUCTION_FIELDS if actual[field] != expected[field])


def run_scenario(scenario):
    runs = run_original(scenario)
    for control in CONTROLS:
        selector = control()
        model = LogisticAdapter('A')
        try:
            if isinstance(selector, TFAFirstCoverage):
                result = run_selection(scenario, selector, BUDGET, model, evaluation='condition_balanced')
            else:
                result = run_difficulty_control(scenario, selector, BUDGET, model)
        except Exception as exc:
            # As in Issue #41, checkpoint curves are returned only by the engine on exit.
            runs[selector.name] = Trajectory(None, model.fit_trace, f'{type(exc).__name__}: {exc}')
        else:
            complete = tuple(p.spent for p in result.curve) == BUDGETS and len(model.fit_trace) == len(BUDGETS)
            error = None if complete else 'Incomplete matched-budget trajectory'
            runs[selector.name] = Trajectory(result, model.fit_trace, error)
    return runs


def cumulative_tfa(actions, tfa_ids):
    counts = [0]
    for action in actions:
        counts.append(counts[-1] + (action.group_id in tfa_ids))
    return counts


def acquisition_diagnostics(left, right, tfa_ids):
    counts = cumulative_tfa(left, tfa_ids), cumulative_tfa(right, tfa_ids)
    divergence = next((a.spent for a, b in zip(left, right, strict=True) if a.group_id != b.group_id), None)
    return counts, divergence


def window_means(curve):
    return {name: {metric: fmean(curve[k][i] for k in budgets) for i, metric in enumerate(METRICS)}
            for name, budgets in WINDOWS.items()}


def win_tie_loss(values):
    return [sum(v > TIE_TOLERANCE for v in values),
            sum(abs(v) <= TIE_TOLERANCE for v in values),
            sum(v < -TIE_TOLERANCE for v in values)]


def summarize_curves(curves, *, paired=False):
    def summarize(points):
        summary = {metric: describe([p[i] for p in points]) for i, metric in enumerate(METRICS)}
        if paired:
            summary['ba_win_tie_loss'] = win_tie_loss([p[0] for p in points])
        return summary

    means = [window_means(curve) for curve in curves]
    return {
        'curve': [summarize([curve[k] for curve in curves]) for k in BUDGETS],
        'windows': {name: summarize([tuple(row[name].values()) for row in means]) for name in WINDOWS},
    }


def window_cells(curve):
    if curve is None:
        return (None,) * len(WINDOW_FIELDS)
    return tuple(value for window in window_means(curve).values() for value in window.values())


def record_scenario(key, scenario, runs, historical_checkpoints, historical_roles, tables):
    roles = {key: fingerprint([asdict(group) for group in groups])
             for key, groups in zip(ROLE_KEYS, (scenario.initial, scenario.outcomes, scenario.holdout), strict=True)}
    role_match = roles == historical_roles
    tfa_ids = {d.group_id for d in scenario.designs if is_tfa(d)}
    curves, counts = {}, {}
    for policy, run in runs.items():
        points = {} if run.result is None else {p.spent: p for p in run.result.curve}
        actions = {} if run.result is None else {a.spent: a for a in run.result.actions}
        tfa = cumulative_tfa(actions.values(), tfa_ids)
        if not run.error:
            curves[policy] = [tuple(getattr(points[k], metric) for metric in METRICS) for k in BUDGETS]
            counts[policy] = tfa
        tables['trajectories'].append((
            *key, policy, 'failed' if run.error else 'complete', run.error, len(run.fits), len(points),
            run.result.stop_reason if run.result else None, *window_cells(curves.get(policy)),
        ))
        mismatches = []
        for k in BUDGETS:
            point, action = points.get(k), actions.get(k)
            metrics = tuple(getattr(point, metric, None) for metric in METRICS)
            acquisition = action.group_id if action else ''
            cost = action.cost if action else (0 if point is not None else None)
            fit = run.fits[k] if k < len(run.fits) else None
            tables['checkpoints'].append((
                *key, policy, k, 'scored' if point is not None else 'unavailable', acquisition, cost,
                tfa[k] if point is not None else None,
                fit.sample_count if fit else None, fit.n_iter if fit else None, fit.converged if fit else None,
                *metrics, *(None if point is None else value for value in
                            (metrics[0] == 1., metrics[1] == 0., metrics[2] == 0.)),
            ))
            if policy in ORIGINAL_RUNS:
                actual = None if point is None else dict(zip(REPRODUCTION_FIELDS, (acquisition, cost, *metrics),
                                                            strict=True))
                mismatch = compare_checkpoint(actual, historical_checkpoints[(*key, policy, k)])
                if mismatch:
                    mismatches.append(f'{k}:{mismatch}')
        if policy in ORIGINAL_RUNS:
            tables['reproduction'].append((
                *key, policy, role_match, len(BUDGETS) - len(mismatches), '|'.join(mismatches),
                role_match and not mismatches and not run.error,
            ))

    if all(name in curves for name in RANDOM_RUNS):
        curves['random'] = [tuple(mean(values) for values in zip(*points, strict=True))
                            for points in zip(*(curves[name] for name in RANDOM_RUNS), strict=True)]
        counts['random'] = [mean(values) for values in zip(*(counts[name] for name in RANDOM_RUNS), strict=True)]

    pairs = {}
    for index, (left, right) in enumerate(CONTRASTS):
        defined = left in curves and right in curves
        status = 'defined' if defined else 'undefined'
        order_status = 'undefined'
        first = None
        if defined:
            pairs[left, right] = [tuple(a - b for a, b in zip(l, r, strict=True))
                                  for l, r in zip(curves[left], curves[right], strict=True)]
            if right == 'random':
                order_status = 'random_mean'
            else:
                _, first = acquisition_diagnostics(runs[left].result.actions, runs[right].result.actions, tfa_ids)
                order_status = 'identical' if first is None else 'diverged'
        pair = pairs.get((left, right))
        prefix = (*key, index + 1, left, right, index < 4, status)
        tables['paired_windows'].append((*prefix, order_status, first, *window_cells(pair)))
        for k in BUDGETS:
            tables['paired_differences'].append((
                *prefix, k, *(pair[k] if defined else (None,) * len(METRICS)),
                counts[left][k] if defined else None, counts[right][k] if defined else None,
            ))
    return {'regime': key[0], 'seed': key[1], **roles}, curves, counts, pairs


def summarize_scenarios(entries):
    return {
        'policies': {
            policy: {
                **summarize_curves([curves[policy] for _, curves, _, _ in entries if policy in curves]),
                'cumulative_tfa': [describe([counts[policy][k] for _, _, counts, _ in entries if policy in counts])
                                   for k in BUDGETS],
            } for policy in POLICIES
        },
        'contrasts': {str(i): summarize_curves([p[c] for _, _, _, p in entries if c in p], paired=True)
                      for i, c in enumerate(CONTRASTS, 1)},
    }


KEY_FIELDS = ('regime', 'scenario_seed')
PAIR_FIELDS = (*KEY_FIELDS, 'contrast', 'left', 'right', 'primary', 'status')
TABLE_FIELDS = {
    'trajectories': (*KEY_FIELDS, 'policy', 'status', 'error', 'successful_fits', 'checkpoints_reported',
                     'stop_reason', *WINDOW_FIELDS),
    'checkpoints': (*KEY_FIELDS, 'policy', 'budget', 'status', 'acquisition_id', 'cost', 'cumulative_tfa',
                    'training_wells', 'fit_iterations', 'fit_converged', *METRICS, 'ba_ceiling',
                    'zero_sensitivity', 'zero_specificity'),
    'reproduction': (*KEY_FIELDS, 'policy', 'role_fingerprints_match', 'checkpoints_matched',
                     'checkpoint_mismatches', 'reproduced'),
    'paired_windows': (*PAIR_FIELDS, 'order_status', 'first_divergence_budget', *WINDOW_FIELDS),
    'paired_differences': (*PAIR_FIELDS, 'budget', *METRICS, 'left_cumulative_tfa', 'right_cumulative_tfa'),
}


def benchmark(reference):
    generator = Path(__file__).with_name('multi_scenario_generator.py')
    if sha256(generator.read_bytes()).hexdigest() != GENERATOR_SHA256:
        raise ValueError('Issue #41 generator source does not match the frozen hash')
    historical_checkpoints, historical_roles = load_reference(reference)
    settings = protocol()
    report = {
        'data_kind': 'fabricated-synthetic-only', 'protocol': settings, 'protocol_sha256': fingerprint(settings),
        'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
        'dependencies': dependency_versions(), 'regimes': {},
    }
    tables = {name: [] for name in TABLE_FIELDS}
    entries = []
    all_runs = []
    for regime in REGIMES:
        regime_entries = []
        for seed in SCENARIO_SEEDS:
            scenario = make_scenario(regime, seed)
            runs = run_scenario(scenario)
            all_runs.extend(runs.values())
            entry = record_scenario((regime, seed), scenario, runs, historical_checkpoints,
                                    historical_roles[regime, seed], tables)
            entry[0]['transform'] = asdict(batch_transform(regime, seed))
            regime_entries.append(entry)
            print(f'{regime} / {seed}: {sum(run.error is None for run in runs.values())}/8 complete',
                  file=sys.stderr, flush=True)
        entries.extend(regime_entries)
        report['regimes'][regime] = summarize_scenarios(regime_entries)
    report['grid'] = summarize_scenarios(entries)
    report['scenarios'] = [entry[0] for entry in entries]
    defined_pairs = sum(len(pairs) for _, _, _, pairs in entries)
    report['counts'] = {
        **{f'{name}_planned': value for name, value in settings['planned'].items()},
        'trajectories_complete': sum(run.error is None for run in all_runs),
        'trajectories_failed': sum(run.error is not None for run in all_runs),
        'successful_fits': sum(len(run.fits) for run in all_runs),
        'checkpoints_reported': sum(len(run.result.curve) for run in all_runs if run.result is not None),
        'original_trajectories_reproduced': sum(row[-1] for row in tables['reproduction']),
        'original_trajectories_checked': len(tables['reproduction']),
        'original_checkpoints_matched': sum(row[-3] for row in tables['reproduction']),
        'original_checkpoints_checked': len(historical_checkpoints),
        'original_scenarios_roles_matched': sum(
            historical_roles[entry['regime'], entry['seed']] == {k: entry[k] for k in ROLE_KEYS}
            for entry, _, _, _ in entries
        ),
        'ba_ceiling_checkpoints': sum(row[-3] is True for row in tables['checkpoints']),
        'zero_sensitivity_checkpoints': sum(row[-2] is True for row in tables['checkpoints']),
        'zero_specificity_checkpoints': sum(row[-1] is True for row in tables['checkpoints']),
        'paired_window_status': {'defined': defined_pairs,
                                 'undefined': len(tables['paired_windows']) - defined_pairs},
    }
    return report, tables


def write_report(payload, directory, reference=REFERENCE):
    if any(directory.resolve().is_relative_to(path.resolve()) for path in (REFERENCE, reference)):
        raise ValueError('Ablation outputs require a directory separate from historical Issue #41 evidence')
    report, tables = payload
    directory.mkdir(parents=True, exist_ok=True)
    for name, fields in TABLE_FIELDS.items():
        _write_csv(directory / f'{name}.csv', fields, tables[name])
    (directory / 'summary.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--protocol', action='store_true', help='Print the frozen protocol without fitting')
    mode.add_argument('--output-dir', type=Path, help='Fit and write the complete ablation matrix')
    parser.add_argument('--reference-dir', type=Path, default=REFERENCE, help='Pinned historical Issue #41 evidence')
    args = parser.parse_args()
    if args.protocol:
        print(json.dumps(protocol(), indent=2, allow_nan=False))
        return 0
    if any(args.output_dir.resolve().is_relative_to(path.resolve()) for path in (REFERENCE, args.reference_dir)):
        parser.error('Ablation outputs require a separate directory from historical Issue #41 evidence')
    report, tables = benchmark(args.reference_dir)
    write_report((report, tables), args.output_dir, args.reference_dir)
    counts = report['counts']
    print(json.dumps(counts, indent=2))
    return int(counts['trajectories_failed'] != 0 or
               counts['original_trajectories_reproduced'] != counts['original_trajectories_checked'])


if __name__ == '__main__':
    raise SystemExit(main())
