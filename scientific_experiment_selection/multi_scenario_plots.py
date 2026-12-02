"""Render Issue #41 figures from exported aggregates without fitting models."""
import argparse
import csv
import json
from pathlib import Path

from .multi_scenario_benchmark import METRICS, POLICIES, RANDOM_RUNS

POLICY_STYLES = {
    'random': ('Random mean', '#426477', '-', None),
    'coverage': ('Coverage', '#087E75', '--', '^'),
    'adaptive-v1': ('Adaptive V1', '#BA4A16', ':', 'o'),
    'random-7': ('Random 7', '#36526A', '-', 's'),
    'random-11': ('Random 11', '#627D9D', '--', 'v'),
    'random-19': ('Random 19', '#7D6CA8', '-.', 'd'),
}
METRIC_LABELS = ('Balanced accuracy', 'TFA sensitivity', 'Specificity')
WINDOWS = (('early_mean_ba', 'Budgets 0–3'), ('budget_mean_ba', 'Budgets 0–12'))
PDF_METADATA = {'CreationDate': None, 'ModDate': None}
TICKS = (0, 3, 6, 9, 12)


def _style_figure(figsize):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    figure = Figure(figsize=figsize, layout='constrained', facecolor='white')
    FigureCanvasAgg(figure)
    return figure


def _score_axis(axis):
    axis.set_xlim(-.25, 12.25)
    axis.set_ylim(-.035, 1.035)
    axis.set_xticks(TICKS)
    axis.set_yticks((0, .5, 1))
    axis.grid(axis='y', alpha=.19)
    axis.spines[['top', 'right']].set_visible(False)
    axis.tick_params(labelsize=8)


def _curve(axis, name, budgets, values, index):
    label, color, line, marker = POLICY_STYLES[name]
    axis.plot(budgets, values, color=color, linestyle=line, marker=marker, linewidth=1.45,
              markersize=3.6, markerfacecolor='white', markevery=(index, 5), label=label)


def _heading(figure, title, names):
    from matplotlib.lines import Line2D

    handles = []
    for name in names:
        label, color, line, marker = POLICY_STYLES[name]
        handles.append(Line2D([], [], label=label, color=color, linestyle=line, marker=marker,
                              markerfacecolor='white', markersize=4, linewidth=1.45))
    figure.get_layout_engine().set(rect=(0, 0, 1, .90))
    figure.text(.5, .986, title, ha='center', va='top', fontsize=15)
    figure.legend(handles=handles, loc='upper center', bbox_to_anchor=(.5, .945),
                  ncol=len(handles), frameon=False, fontsize=9)


def _regime_title(regime):
    return regime.replace('-moderate', ' · moderate').replace('-strong', ' · strong').replace(
        '-mild', ' · mild').capitalize()


def overview(report):
    regimes = report['protocol']['generator']['regimes']
    budgets = report['protocol']['budgets']
    figure = _style_figure((12, 10))
    axes = list(figure.subplots(5, 4, sharex=True, sharey=True).flat)
    for axis, regime in zip(axes, regimes):
        _score_axis(axis)
        for index, policy in enumerate(POLICIES):
            curve = report['regimes'][regime]['policies'][policy]['curve']
            _curve(axis, policy, budgets, [point['balanced_accuracy']['mean'] for point in curve], index)
        axis.set_title(_regime_title(regime), loc='left', fontsize=10, fontweight='medium')
        axis.tick_params(labelbottom=True)
    for axis in axes[len(regimes):]:
        axis.remove()
    _heading(figure, 'Balanced accuracy across 19 synthetic batch-shift regimes', POLICIES)
    figure.supxlabel('Whole preparations acquired (unit proxy cost)', fontsize=11)
    figure.supylabel('Mean balanced accuracy across scenario seeds', fontsize=11)
    return figure


def paired_overview(report):
    regimes = report['protocol']['generator']['regimes']
    figure = _style_figure((11, 8))
    axes = figure.subplots(1, len(WINDOWS), sharex=True, sharey=True)
    colors = {'random': '#426477', 'coverage': '#087E75'}
    for axis, (field, title) in zip(axes, WINDOWS, strict=True):
        axis.axvline(0, color='#68757E', linewidth=.9)
        for idx, (comparator, offset) in enumerate((('random', -.11), ('coverage', .11))):
            values = [report['regimes'][regime]['adaptive_minus'][comparator][field] for regime in regimes]
            present = [(row + offset, value) for row, value in enumerate(values) if value['n']]
            if present:
                positions, scores = zip(*present, strict=True)
                axis.errorbar([s['mean'] for s in scores], positions, xerr=[s['sd'] or 0 for s in scores],
                              fmt=('o', 's')[idx], color=colors[comparator], markersize=4, capsize=2,
                              label=('vs Random mean', 'vs Coverage')[idx])
        axis.grid(axis='y', alpha=.15)
        axis.spines[['top', 'right', 'left']].set_visible(False)
        axis.set_title(title, loc='left', fontsize=11, fontweight='medium')
        axis.tick_params(axis='both', which='both', labelsize=9, length=0)
    axes[0].set_yticks(range(len(regimes)), [_regime_title(r) for r in regimes])
    axes[0].set_ylim(len(regimes) - .5, -.5)
    axes[-1].legend(loc='best', fontsize=9, frameon=False)
    figure.suptitle('Paired change in mean balanced accuracy with Adaptive V1', fontsize=15)
    figure.supxlabel('Adaptive V1 minus comparator · mean ± sample SD across scenario seeds', fontsize=10)
    return figure


def detail(regime, seeds, checkpoints):
    names = (*RANDOM_RUNS, 'coverage', 'adaptive-v1')
    figure = _style_figure((12.5, 7))
    axes = figure.subplots(len(METRICS), len(seeds), sharex=True, sharey=True)
    for col, seed in enumerate(seeds):
        axes[0, col].set_title(f'Scenario seed {seed}', fontsize=10, fontweight='medium')
        for row, (metric, label) in enumerate(zip(METRICS, METRIC_LABELS, strict=True)):
            axis = axes[row, col]
            _score_axis(axis)
            if col == 0:
                axis.set_ylabel(label, fontsize=10)
            for index, name in enumerate(names):
                points = checkpoints.get((regime, seed, name), ())
                _curve(axis, name, [int(p['budget']) for p in points],
                       [float(p[metric]) for p in points], index)
    _heading(figure, f'{_regime_title(regime)} · synthetic policy trajectories', names)
    figure.supxlabel('Whole preparations acquired (unit proxy cost) · identical scores overlap', fontsize=10)
    return figure


def plot_results(results, output):
    from matplotlib.backends.backend_pdf import PdfPages

    report = json.loads((results / 'summary.json').read_text(encoding='utf-8'))
    checkpoints = {}
    with (results / 'checkpoints.csv').open(encoding='utf-8', newline='') as source:
        for point in csv.DictReader(source):
            key = (point['regime'], int(point['scenario_seed']), point['policy'])
            checkpoints.setdefault(key, []).append(point)
    for points in checkpoints.values():
        points.sort(key=lambda point: int(point['budget']))

    output.mkdir(parents=True, exist_ok=True)
    for name, figure in [('balanced-accuracy-by-regime', overview(report)),
                         ('paired-balanced-accuracy', paired_overview(report))]:
        figure.savefig(output / f'{name}.png', dpi=300)
        figure.savefig(output / f'{name}.pdf', metadata=PDF_METADATA)
    generator = report['protocol']['generator']
    with PdfPages(output / 'individual-policy-curves.pdf', metadata=PDF_METADATA) as pdf:
        for regime in generator['regimes']:
            pdf.savefig(detail(regime, generator['scenario_seeds'], checkpoints))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, required=True, help='Directory containing benchmark CSV and JSON')
    parser.add_argument('--output-dir', type=Path, required=True, help='Directory to write PNG and PDF figures')
    args = parser.parse_args()
    plot_results(args.results, args.output_dir)


if __name__ == '__main__':
    main()
