"""Run the fixed synthetic V1 benchmark and emit every acquisition and checkpoint."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import platform
from statistics import fmean

from .adaptive_selection import PrototypeShiftSelector, run_adaptive_selection
from .logistic import LogisticAdapter, MODEL_CONFIG, dependency_versions
from .nes_protocol import make_synthetic_scenario
from .selection import CoverageSelector, RandomSelector, run_selection

BUDGET = 12
SEEDS = (7, 11, 19)


def benchmark():
    """Compare five fresh trajectories on one immutable fixture and cost schedule."""
    scenario = make_synthetic_scenario()
    fixture_bytes = json.dumps(asdict(scenario), sort_keys=True, separators=(',', ':')).encode()
    policies = {f'random-{seed}': RandomSelector(seed) for seed in SEEDS}
    policies.update(coverage=CoverageSelector())
    adaptive = PrototypeShiftSelector()
    policies[adaptive.name] = adaptive

    runs = {}
    averaged_ba = {}
    for name, policy in policies.items():
        model = LogisticAdapter('A')
        if name == adaptive.name:
            result = run_adaptive_selection(scenario, policy, BUDGET, model)
        else:
            result = run_selection(scenario, policy, BUDGET, model, evaluation='condition_balanced')
        refits = []
        for record in model.fit_trace:
            trace = asdict(record)
            del trace['scaler_mean']
            refits.append(trace)
        runs[name] = {'trajectory': asdict(result), 'refits': refits}
        averaged_ba[name] = fmean(point.balanced_accuracy for point in result.curve)

    return {
        'data_kind': 'fabricated-synthetic-only',
        'fixture': 'scientific_experiment_selection.nes_protocol.make_synthetic_scenario',
        'fixture_sha256': sha256(fixture_bytes).hexdigest(),
        'representation': 'A',
        'feature_width': 176,
        'model_config': dict(MODEL_CONFIG),
        'python': platform.python_version(),
        'dependencies': dependency_versions(),
        'random_seeds': SEEDS,
        'groups': {
            'source': len(scenario.initial),
            'acquisition': len(scenario.designs),
            'evaluation_positive': sum(g.replicates[0].label for g in scenario.holdout),
            'evaluation_negative': sum(1 - g.replicates[0].label for g in scenario.holdout),
        },
        'budget_mean_balanced_accuracy': averaged_ba,
        'runs': runs,
    }


def plot_curves(report, output):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    figure = Figure(figsize=(9, 6), layout='constrained')
    FigureCanvasAgg(figure)
    axes = figure.subplots(3, 1, sharex=True, sharey=True)
    styles = {
        'random-7': ('Random · seed 7', '#31688e', 'o', 5),
        'random-11': ('Random · seed 11', '#26828e', '^', 4),
        'random-19': ('Random · seed 19', '#35b779', 's', 3),
        'coverage': ('DoE / Coverage', '#7b4f9d', 'D', 2),
        'adaptive-v1': ('Adaptive Selection V1', '#b24024', 'x', 1),
    }
    for ax, (field, title) in zip(axes, (
        ('balanced_accuracy', 'Balanced accuracy'),
        ('sensitivity', 'TFA sensitivity'),
        ('specificity', 'Specificity'),
    ), strict=True):
        for name, (label, color, marker, offset) in styles.items():
            curve = report['runs'][name]['trajectory']['curve']
            ax.plot([p['spent'] for p in curve], [p[field] for p in curve],
                    label=label, color=color, marker=marker, markersize=4, linewidth=1.25,
                    markevery=(offset - 1, 5))
        ax.set_ylabel(title)
        ax.set_ylim(-.04, 1.06)
        ax.set_yticks((0, .5, 1))
        ax.grid(axis='y', alpha=.25)
        ax.spines[['top', 'right']].set_visible(False)
    axes[0].legend(loc='lower center', ncol=3, frameon=False, fontsize=8)
    axes[-1].set_xticks(range(BUDGET + 1))
    axes[-1].set_xlabel('Cumulative budget (proxy condition units)')
    figure.suptitle('Synthetic Raw/Full benchmark · one positive evaluation condition\n'
                    'Identical scores overlap', fontsize=13)
    figure.savefig(output, dpi=200)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plot', type=Path, help='Optional output path for the performance-versus-budget figure')
    args = parser.parse_args()
    report = benchmark()
    if args.plot is not None:
        plot_curves(report, args.plot)
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
