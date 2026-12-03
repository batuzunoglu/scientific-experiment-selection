"""Render Issue #45 figures using only the exported descriptive statistics."""
import argparse
import json
from pathlib import Path

from .ablation_benchmark import METRICS, POLICIES, fingerprint, protocol
from .multi_scenario_plots import PDF_METADATA, _regime_title, _style_figure

STYLES = {
    'random': ('Random mean', '#426477', '-', 's'),
    'coverage': ('Coverage', '#087E75', '--', '^'),
    'adaptive-v1': ('Adaptive V1', '#BA4A16', ':', 'o'),
    'tfa-first-coverage': ('TFA-first + Coverage', '#963D79', '-.', 'D'),
    'frozen-source-difficulty': ('Frozen Source Difficulty', '#6E5016', '--', 'v'),
    'updated-lr-zero-shift': ('Updated LR / Zero Shift', '#3657AA', '-', 'P'),
}
PAIR_TITLES = (
    'TFA-first + Coverage\nminus Coverage',
    'Updated LR / Zero Shift\nminus Frozen Source Difficulty',
    'Adaptive V1\nminus Updated LR / Zero Shift',
    'Adaptive V1\nminus TFA-first + Coverage',
)
PANELS = (*zip(METRICS, ('Balanced accuracy', 'TFA sensitivity', 'Specificity'), strict=True),
          ('cumulative_tfa', 'Cumulative TFA acquisitions'))


def contrasts_figure(report, regimes):
    from matplotlib.lines import Line2D

    figure = _style_figure((14, 8))
    axes = figure.subplots(1, 4, sharex=True, sharey=True)
    windows = (('early', -.15, 'o', '#2B6484'), ('full', .15, 's', '#B54B28'))
    for i, (axis, title) in enumerate(zip(axes, PAIR_TITLES, strict=True), 1):
        axis.axvline(0, color='#657581', linewidth=.85)
        for window, offset, marker, color in windows:
            for row, regime in enumerate(regimes):
                stats = report['regimes'][regime]['contrasts'][str(i)]['windows'][window]['balanced_accuracy']
                if stats['n']:
                    axis.errorbar(100 * stats['mean'], row + offset, xerr=100 * (stats['sd'] or 0),
                                  fmt=marker, color=color, markersize=4.5, capsize=2, linewidth=1)
        axis.set_title(title, fontsize=10, loc='left', pad=10)
        axis.grid(axis='y', alpha=.18)
        axis.spines[['top', 'right', 'left']].set_visible(False)
        axis.tick_params(axis='both', which='both', labelsize=9, length=0)
    axes[0].set_yticks(range(len(regimes)), [_regime_title(name) for name in regimes])
    axes[0].set_ylim(len(regimes) - .5, -.5)
    figure.suptitle('Primary policy contrasts on the exposed synthetic grid', fontsize=16, y=.976)
    figure.supxlabel('Paired balanced accuracy difference in percentage points (seed mean ± sample SD)', fontsize=11)
    figure.get_layout_engine().set(rect=(0, 0, 1, .90), w_pad=.1)
    figure.legend(
        [Line2D([], [], marker=marker, linestyle='none', color=color) for _, _, marker, color in windows],
        ['Early budgets 0–3', 'Full budgets 0–12'], loc='upper center', bbox_to_anchor=(.5, .934),
        ncol=2, frameon=False, fontsize=10,
    )
    return figure


def regime_figure(regime, summary, budgets):
    from matplotlib.lines import Line2D

    figure = _style_figure((10.5, 7.2))
    axes = figure.subplots(2, 2, sharex=True)
    for axis, (metric, title) in zip(axes.flat, PANELS, strict=True):
        axis.set_title(title, loc='left', fontsize=11, fontweight='medium')
        axis.set_xlim(-.2, 12.2)
        axis.set_xticks((0, 2, 4, 6, 8, 10, 12))
        upper = 2 if metric == 'cumulative_tfa' else 1
        axis.set_ylim(-.05, upper + .05)
        axis.set_yticks((0, 1, 2) if upper == 2 else (0, .25, .5, .75, 1))
        axis.grid(axis='y', alpha=.2)
        axis.spines[['top', 'right']].set_visible(False)
        for i, policy in enumerate(POLICIES):
            _, color, line, marker = STYLES[policy]
            stats = summary['policies'][policy]
            points = stats[metric] if metric == 'cumulative_tfa' else [p[metric] for p in stats['curve']]
            axis.plot(budgets, [p['mean'] for p in points], color=color, linestyle=line, marker=marker,
                      linewidth=1.6, markersize=4.7, markerfacecolor='white', markevery=(i, 6))
    handles = [
        Line2D([], [], label=label, color=color, linestyle=line, marker=marker,
               markerfacecolor='white', markersize=4.7)
        for label, color, line, marker in (STYLES[policy] for policy in POLICIES)
    ]
    figure.suptitle(f'{_regime_title(regime)} · synthetic policy trajectories', fontsize=16, y=.973)
    figure.legend(handles=handles, loc='upper center', bbox_to_anchor=(.5, .927), ncol=3,
                  frameon=False, fontsize=9.5)
    figure.get_layout_engine().set(rect=(0, 0, 1, .851), w_pad=.1, hspace=.07)
    figure.supxlabel('Whole preparations acquired (unit proxy cost) · seed means; equal curves overlap', fontsize=10)
    return figure


def plot_results(results, output):
    from matplotlib.backends.backend_pdf import PdfPages

    report = json.loads((results / 'summary.json').read_text(encoding='utf-8'))
    if report['protocol_sha256'] != fingerprint(protocol()) or fingerprint(report['protocol']) != report['protocol_sha256']:
        raise ValueError('Report does not match the frozen ablation protocol')
    settings = report['protocol']['issue_41_protocol']
    regimes = settings['generator']['regimes']
    output.mkdir(parents=True, exist_ok=True)
    contrasts_figure(report, regimes).savefig(output / 'primary-paired-contrasts.pdf', metadata=PDF_METADATA)
    with PdfPages(output / 'metrics-and-tfa-by-regime.pdf', metadata=PDF_METADATA) as pdf:
        for regime in regimes:
            pdf.savefig(regime_figure(regime, report['regimes'][regime], settings['budgets']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, required=True, help='Directory containing the ablation summary JSON')
    parser.add_argument('--output-dir', type=Path, required=True, help='Directory for the two vector PDF figures')
    args = parser.parse_args()
    plot_results(args.results, args.output_dir)


if __name__ == '__main__':
    main()
