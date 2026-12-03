import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scientific_experiment_selection.ablation_benchmark import (
    BUDGETS, CONTRASTS, REFERENCE, RUN_NAMES, acquisition_diagnostics, compare_checkpoint,
    TABLE_FIELDS, load_reference, protocol, record_scenario, run_scenario, summarize_curves,
    window_means, write_report,
)
from scientific_experiment_selection.multi_scenario_generator import make_scenario
from scientific_experiment_selection.selection import Action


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
        record_scenario(('control', 101), scenario, runs, checkpoints, roles['control', 101], tables)
        rows = [dict(zip(TABLE_FIELDS['checkpoints'], row, strict=True)) for row in tables['checkpoints']]
        self.assertEqual(len(rows), 8 * 13)
        missing = [row for row in rows if row['status'] == 'unavailable']
        self.assertEqual(len(missing), 2 * 13)
        self.assertTrue(all(row['balanced_accuracy'] is None for row in missing))
        pairs = [dict(zip(TABLE_FIELDS['paired_windows'], row, strict=True)) for row in tables['paired_windows']]
        self.assertEqual([pair['contrast'] for pair in pairs if pair['status'] == 'undefined'], [2, 3, 5])
        self.assertTrue(all(row[-1] for row in tables['reproduction']))

    def test_report_protects_historical_destination(self):
        with self.assertRaisesRegex(ValueError, 'historical'):
            write_report({}, REFERENCE)
        with self.assertRaisesRegex(ValueError, 'historical'):
            write_report({}, REFERENCE / 'subfolder')
