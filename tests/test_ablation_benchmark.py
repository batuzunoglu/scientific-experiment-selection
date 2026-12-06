import unittest
import csv
from dataclasses import replace
from importlib.util import find_spec
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scientific_experiment_selection.ablation_benchmark import (
    BUDGETS, CONTRASTS, REFERENCE, RUN_NAMES, acquisition_diagnostics, compare_checkpoint,
    TABLE_FIELDS, load_reference, protocol, record_scenario, run_scenario, summarize_curves,
    window_means, write_report,
)
from scientific_experiment_selection.multi_scenario_generator import REGIMES, SCENARIO_SEEDS, make_scenario
from scientific_experiment_selection.selection import Action


def reproduction_failure_details(actual_roles, expected_roles, rows):
    return {
        'role_fingerprints': {
            role: {'expected': expected, 'actual': actual_roles[role]}
            for role, expected in expected_roles.items() if actual_roles[role] != expected
        },
        'failed_trajectories': [dict(zip(TABLE_FIELDS['reproduction'], row, strict=True))
                                for row in rows if not row[-1]],
    }


class AnalysisTests(unittest.TestCase):
    def test_fixed_matrix_and_primary_pairs(self):
        settings = protocol()
        self.assertEqual(len(RUN_NAMES), 8)
        self.assertEqual(BUDGETS, tuple(range(13)))
        self.assertEqual(settings['planned'], {'scenarios': 95, 'trajectories': 760, 'checkpoints': 9880})
        self.assertEqual(CONTRASTS[:4], (
            ('tfa-first-coverage', 'coverage'),
            ('updated-lr-zero-shift', 'frozen-source-difficulty'),
            ('adaptive-v1', 'updated-lr-zero-shift'),
            ('adaptive-v1', 'tfa-first-coverage'),
        ))

    def test_asymmetric_early_and_full_means_and_ties(self):
        curve = [(1e-13, 0., 0.)] * 4 + [(-.1, -.2, 0.)] * 9
        means = window_means(curve)
        self.assertAlmostEqual(means['early']['balanced_accuracy'], 1e-13)
        self.assertAlmostEqual(means['full']['sensitivity'], -1.8 / 13)
        result = summarize_curves([curve, [(0., 0., 0.)] * 13], paired=True)
        self.assertEqual(result['windows']['early']['ba_win_tie_loss'], [0, 2, 0])
        self.assertEqual(result['windows']['full']['ba_win_tie_loss'], [0, 1, 1])
        self.assertEqual(result['curve'][4]['specificity']['n'], 2)
        self.assertAlmostEqual(result['curve'][4]['balanced_accuracy']['sd'], .1 / 2 ** .5)
        self.assertIsNone(summarize_curves([])['curve'][0]['balanced_accuracy']['mean'])

    def test_order_divergence_and_tfa_counts(self):
        first = (Action('a', 1, 1), Action('b', 1, 2), Action('c', 1, 3))
        second = (first[0], replace(first[2], spent=2), replace(first[1], spent=3))
        counts, divergence = acquisition_diagnostics(first, second, {'a', 'c'})
        self.assertEqual(counts, ([0, 1, 1, 2], [0, 1, 2, 2]))
        self.assertEqual(divergence, 2)
        self.assertIsNone(acquisition_diagnostics(first, first, {'a'})[1])

    def test_pinned_reference_and_action_and_metric_mismatches(self):
        checkpoints, roles = load_reference(REFERENCE)
        self.assertEqual(len(checkpoints), 6175)
        self.assertEqual(len(roles), 95)
        row = checkpoints['control', 101, 'random-7', 1]
        self.assertEqual(compare_checkpoint(row, row), '')
        self.assertEqual(compare_checkpoint({**row, 'acquisition_id': 'other', 'sensitivity': 0.}, row),
                         'acquisition_id,sensitivity')
        self.assertEqual(compare_checkpoint(None, row), 'checkpoint_unavailable')

    def test_reproduction_diagnostic_distinguishes_role_digests_from_checkpoint_fields(self):
        expected = {'source_sha256': 'expected', 'evaluation_sha256': 'same'}
        actual = {'source_sha256': 'observed', 'evaluation_sha256': 'same'}
        matched = ('control', 101, 'random-7', True, 13, '', True)
        divergent = ('control', 101, 'adaptive-v1', False, 12, '2:acquisition_id', False)
        detail = reproduction_failure_details(actual, expected, [matched, divergent])
        self.assertEqual(detail, {
            'role_fingerprints': {'source_sha256': {'expected': 'expected', 'actual': 'observed'}},
            'failed_trajectories': [dict(zip(TABLE_FIELDS['reproduction'], divergent, strict=True))],
        })

    @unittest.skipUnless(find_spec('sklearn'), 'install optional requirements/logistic.txt')
    def test_run_continues_and_records_failing_policy(self):
        scenario = make_scenario('control', 101)
        with patch('scientific_experiment_selection.ablation_benchmark.run_difficulty_control',
                   side_effect=RuntimeError('injected')):
            runs = run_scenario(scenario)
        self.assertEqual(tuple(runs), RUN_NAMES)
        self.assertEqual(runs['updated-lr-zero-shift'].error, 'RuntimeError: injected')
        self.assertIsNone(runs['updated-lr-zero-shift'].result)
        self.assertIsNone(runs['tfa-first-coverage'].error)
        self.assertIsNone(runs['adaptive-v1'].error)
        checkpoints, roles = load_reference(REFERENCE)
        tables = {name: [] for name in TABLE_FIELDS}
        expected_roles = roles['control', 101]
        summary, _, _, _ = record_scenario(('control', 101), scenario, runs, checkpoints, expected_roles, tables)
        rows = [dict(zip(TABLE_FIELDS['checkpoints'], row, strict=True)) for row in tables['checkpoints']]
        self.assertEqual(len(rows), 8 * 13)
        missing = [row for row in rows if row['status'] == 'unavailable']
        self.assertEqual(len(missing), 2 * 13)
        self.assertTrue(all(row['balanced_accuracy'] is None for row in missing))
        pairs = [dict(zip(TABLE_FIELDS['paired_windows'], row, strict=True)) for row in tables['paired_windows']]
        self.assertEqual([pair['contrast'] for pair in pairs if pair['status'] == 'undefined'], [2, 3, 5])
        reproduction = tables['reproduction']
        self.assertTrue(all(row[-1] for row in reproduction), json.dumps(
            reproduction_failure_details(summary, expected_roles, reproduction), sort_keys=True,
        ))

    def test_report_protects_historical_destination(self):
        with self.assertRaisesRegex(ValueError, 'historical'):
            write_report({}, REFERENCE)
        with self.assertRaisesRegex(ValueError, 'historical'):
            write_report({}, REFERENCE / 'subfolder')


class ExportTests(unittest.TestCase):
    directory = REFERENCE.with_name('adaptive_ablation')

    def read_table(self, name):
        with (self.directory / f'{name}.csv').open(encoding='utf-8', newline='') as stream:
            return list(csv.DictReader(stream))

    def test_every_checkpoint_is_present_and_historical_values_are_exact(self):
        rows = self.read_table('checkpoints')
        history, _ = load_reference(REFERENCE)
        expected = list(product(REGIMES, SCENARIO_SEEDS, RUN_NAMES, BUDGETS))
        actual = [(row['regime'], int(row['scenario_seed']), row['policy'], int(row['budget'])) for row in rows]
        self.assertEqual(actual, expected)
        preceding_tfa = 0
        acquired = set()
        for key, row in zip(actual, rows, strict=True):
            budget = key[-1]
            self.assertEqual(row['status'], 'scored')
            self.assertEqual(int(row['training_wells']), 54 + 3 * budget)
            self.assertEqual(int(row['cost']), int(budget > 0))
            self.assertEqual(row['fit_converged'], 'True')
            if budget == 0:
                acquired.clear()
                preceding_tfa = 0
            else:
                acquired.add(row['acquisition_id'])
                preceding_tfa += row['acquisition_id'].split(':')[-1].startswith('TFA_')
            self.assertEqual(len(acquired), budget)
            self.assertEqual(int(row['cumulative_tfa']), preceding_tfa)
            if key in history:
                published = {k: type(v)(row[k]) for k, v in history[key].items()}
                self.assertEqual(published, history[key])

    def test_every_pair_is_signed_and_uses_the_declared_windows_and_order(self):
        checkpoint_rows = self.read_table('checkpoints')
        points = {(r['regime'], r['scenario_seed'], r['policy'], r['budget']): r for r in checkpoint_rows}
        windows = self.read_table('paired_windows')
        deltas = self.read_table('paired_differences')
        self.assertEqual(len(windows), 95 * 7)
        self.assertEqual(len(deltas), len(windows) * len(BUDGETS))

        for i, pair in enumerate(windows):
            self.assertEqual(pair['status'], 'defined')
            self.assertEqual(pair['primary'], str(int(pair['contrast']) <= 4))
            left, right = CONTRASTS[int(pair['contrast']) - 1]
            scenario = pair['regime'], pair['scenario_seed']
            self.assertEqual((pair['left'], pair['right']), (left, right))
            right_members = RUN_NAMES[:3] if right == 'random' else (right,)
            first = ''
            differences = []
            for k, delta in enumerate(deltas[i * len(BUDGETS):(i + 1) * len(BUDGETS)]):
                step = str(k)
                self.assertEqual((delta['regime'], delta['scenario_seed'], delta['contrast'], delta['budget']),
                                 (*scenario, pair['contrast'], step))
                one = points[(*scenario, left, step)]
                others = [points[(*scenario, policy, step)] for policy in right_members]
                for metric in ('balanced_accuracy', 'sensitivity', 'specificity', 'cumulative_tfa'):
                    lhs = float(one[metric])
                    rhs = sum(float(row[metric]) for row in others) / len(others)
                    if metric == 'cumulative_tfa':
                        self.assertEqual(float(delta['left_cumulative_tfa']), lhs)
                        self.assertAlmostEqual(float(delta['right_cumulative_tfa']), rhs)
                    else:
                        self.assertAlmostEqual(float(delta[metric]), lhs - rhs)
                if k and len(others) == 1 and not first and one['acquisition_id'] != others[0]['acquisition_id']:
                    first = step
                differences.append(delta)
            self.assertEqual(pair['first_divergence_budget'], first)
            for window, count in (('early', 4), ('full', 13)):
                for metric in ('balanced_accuracy', 'sensitivity', 'specificity'):
                    self.assertAlmostEqual(float(pair[f'{window}_{metric}']),
                                           sum(float(d[metric]) for d in differences[:count]) / count)
        report = json.loads((self.directory / 'summary.json').read_text(encoding='utf-8'))
        self.assertEqual(report['counts']['checkpoints_reported'], len(points))
        self.assertEqual(report['counts']['original_trajectories_reproduced'], 475)
        statuses = {status: sum(row['status'] == status for row in windows)
                    for status in ('defined', 'undefined')}
        self.assertEqual(report['counts']['paired_window_status'], statuses)
