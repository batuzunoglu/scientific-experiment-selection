"""Acceptance tests for the frozen Issue #41 benchmark."""
from dataclasses import replace
import importlib.util
from pathlib import Path
from statistics import fmean, stdev
import unittest
from unittest.mock import patch

from scientific_experiment_selection import multi_scenario_benchmark as bench
from scientific_experiment_selection import multi_scenario_generator as gen
from scientific_experiment_selection.nes_protocol import ACQUISITION, CONDITIONS
from scientific_experiment_selection.selection import Replicate

HAS_ML = importlib.util.find_spec('sklearn') is not None


@unittest.skipUnless(HAS_ML, 'install optional requirements/logistic.txt')
class GeneratorTests(unittest.TestCase):
    def test_all_regimes_and_exact_signed_magnitudes(self):
        levels = ('mild', 'moderate', 'strong')
        families = ('baseline', 'intensity', 'wavelength', 'noise', 'analyte-dependent', 'combined')
        expected = ('control',) + tuple(f'{family}-{level}' for family in families for level in levels)
        self.assertEqual(gen.REGIMES, expected)
        self.assertEqual(gen.SCENARIO_SEEDS, (101, 102, 103, 104, 105))
        names = ('offset', 'tilt', 'gain', 'displacement', 'extra_noise', 'tfa_shift')
        columns = ((.02, .08, .16), (.01, .04, .08), (.10, .30, .60),
                   (2, 6, 12), (.005, .020, .050), (.20, .60, 1.20))
        active = ({0, 1}, {2}, {3}, {4}, {5}, set(range(6)))
        all_signs = []
        for seed in gen.SCENARIO_SEEDS:
            self.assertEqual(gen.batch_transform('control', seed), gen.BatchTransform())
            combined = gen.batch_transform('combined-strong', seed)
            signs = tuple(1 if getattr(combined, k) > 0 else -1 for k in names[:4]) + (1, 1)
            all_signs.append(signs)
            for family, enabled in zip(families, active, strict=True):
                for index, level in enumerate(levels):
                    transform = gen.batch_transform(f'{family}-{level}', seed)
                    values = tuple(getattr(transform, k) for k in names)
                    self.assertEqual(values, tuple(sign * magnitudes[index] if j in enabled else 0
                                                  for j, (sign, magnitudes)
                                                  in enumerate(zip(signs, columns, strict=True))))
        for signs in zip(*all_signs, strict=True):
            self.assertIn(1, signs)
        self.assertTrue(all(-1 in component for component in list(zip(*all_signs))[:4]))
        for regime, seed in [('unknown', 101), ('control', 106), ('control', 101.0)]:
            with self.assertRaises(ValueError):
                gen.batch_transform(regime, seed)

    def test_formula_against_scalar_reference(self):
        from math import exp, hypot
        from numpy import full
        from scientific_experiment_selection.spectral import GRID

        transform = gen.BatchTransform(.16, -.08, .60, -12, .050, 1.20)
        for analyte, amplitude, second, direction in [('TFA', .70, .22, 1.20), ('PFNA', .20, .62, 0)]:
            rows = gen.render_spectra(f'{analyte}_20', transform, .8, -.5, full((3, 176), -12.0))
            for index, wavelength in enumerate(GRID):
                reference = (
                    .12 + .0005 * 20 + .00002 * 20 * (wavelength - 350)
                    + .16 - .08 * (wavelength - 525) / 175 + .005 * .8
                    + exp(.02 * -.5 + .60) * (
                        amplitude * exp(-direction) * exp(-((wavelength - 420 + 12) / 28) ** 2)
                        + second * exp(direction) * exp(-((wavelength - 518 + 12) / 34) ** 2)
                    ) - 12 * hypot(.003, .050)
                )
                for row in rows:
                    self.assertAlmostEqual(row[index], reference, places=14)
            self.assertLess(rows[0][0], 0)

    def test_rng_keys_and_draw_order(self):
        import numpy as np

        for seed in gen.SCENARIO_SEEDS:
            signs = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, 0])))
            self.assertEqual(gen.batch_signs(seed), tuple(2 * int(s) - 1 for s in signs.integers(0, 2, 4)))
        for role, role_key in [('source', 1), ('acquisition', 2), ('evaluation', 3)]:
            for preparation in (0, 1):
                seed = np.random.SeedSequence([101, role_key, CONDITIONS.index('TFA_5'), preparation])
                rng = np.random.Generator(np.random.PCG64(seed))
                expected = rng.standard_normal(2)
                noise = rng.standard_normal((3, 176))
                u, v, z = gen.standard_draws(101, role, 'TFA_5', preparation)
                np.testing.assert_array_equal((u, v), expected)
                np.testing.assert_array_equal(z, noise)

    def test_role_sizes_labels_matching_and_rng_pairing(self):
        import numpy as np
        from scientific_experiment_selection.adaptive_selection import source_prototypes

        control = gen.make_scenario('control', 101)
        combined = gen.make_scenario('combined-strong', 101)
        shifted = gen.make_scenario('baseline-strong', 101)
        self.assertEqual(control, gen.make_scenario('control', 101))
        self.assertNotEqual(control.initial, gen.make_scenario('control', 102).initial)
        self.assertEqual(control.initial, combined.initial)
        self.assertEqual(control.designs, combined.designs)
        self.assertEqual(tuple(g.group_id.split(':')[1] for g in control.initial), CONDITIONS)
        self.assertEqual(tuple(d.group_id.split(':')[1] for d in control.designs), ACQUISITION)
        self.assertEqual(len(source_prototypes(control.initial)), 18)
        self.assertEqual([len(control.initial), len(control.outcomes), len(control.holdout)], [18, 12, 36])
        self.assertEqual(sum(g.replicates[0].label for g in control.holdout), 6)
        self.assertEqual({g.batch for g in control.outcomes + control.holdout}, {'synthetic-target'})
        self.assertEqual({g.batch for g in control.initial}, {'synthetic-source'})
        for design in control.designs:
            self.assertEqual(design.cost, 1)
            self.assertEqual(dict(design.settings), dict(zip(('analyte', 'concentration'),
                                                             design.group_id.split(':')[1].split('_'))))
        groups = control.initial + control.outcomes + control.holdout
        self.assertEqual(len({g.group_id for g in groups}), 66)
        for group in groups:
            self.assertEqual(len(group.replicates), 3)
            self.assertEqual({len(r.spectrum) for r in group.replicates}, {176})
        shared_condition = [g for g in groups if 'TFA_5' in g.group_id]
        self.assertEqual(len({g.replicates for g in shared_condition}), 4)
        for condition in CONDITIONS:
            evaluated = [g for g in control.holdout if g.group_id.split(':')[2] == condition]
            self.assertEqual(len(evaluated), 2)
            self.assertEqual({g.replicates[0].label for g in evaluated}, {int(condition.startswith('TFA_'))})

        batch = gen.batch_transform('baseline-strong', 101)
        expected = batch.offset + batch.tilt * (np.arange(350, 701, 2) - 525) / 175
        for before, after in zip(control.outcomes + control.holdout, shifted.outcomes + shifted.holdout,
                                 strict=True):
            for first, second in zip(before.replicates, after.replicates, strict=True):
                np.testing.assert_allclose(np.array(second.spectrum) - first.spectrum, expected,
                                           atol=1e-14, rtol=0)


@unittest.skipUnless(HAS_ML, 'install optional requirements/logistic.txt')
class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenario = gen.make_scenario('analyte-dependent-strong', 101)
        cls.runs = bench.run_scenario(cls.scenario)

    def test_all_policies_and_checkpoints_use_matched_whole_group_budgets(self):
        self.assertEqual(tuple(self.runs), ('random-7', 'random-11', 'random-19', 'coverage', 'adaptive-v1'))
        for run in self.runs.values():
            self.assertEqual(run.error, None)
            self.assertEqual([p.spent for p in run.result.curve], list(range(13)))
            self.assertEqual({a.group_id for a in run.result.actions}, {d.group_id for d in self.scenario.designs})
            self.assertEqual([a.cost for a in run.result.actions], [1] * 12)
            source_ids = tuple(g.group_id for g in self.scenario.initial)
            order = tuple(a.group_id for a in run.result.actions)
            for k, (point, fit) in enumerate(zip(run.result.curve, run.fits, strict=True)):
                self.assertEqual(fit.group_ids, source_ids + order[:k])
                self.assertEqual((fit.fit_number, fit.sample_count, fit.feature_width), (k + 1, 54 + 3 * k, 176))
                self.assertTrue(fit.converged)
                self.assertAlmostEqual(point.balanced_accuracy, (point.sensitivity + point.specificity) / 2)

    def test_evaluator_and_still_hidden_outcomes_do_not_change_choices(self):
        def mutate(group, flip_label=False):
            return replace(group, replicates=tuple(
                Replicate(tuple(x + 100 for x in r.spectrum), r.label ^ flip_label) for r in group.replicates
            ))

        for policy in ('random-7', 'coverage', 'adaptive-v1'):
            original = self.runs[policy].result
            for k in (0, 1, 2):
                observed = {a.group_id for a in original.actions[:k]}
                modified = replace(self.scenario,
                                   outcomes=tuple(g if g.group_id in observed else mutate(g)
                                                  for g in self.scenario.outcomes),
                                   holdout=tuple(mutate(g, flip_label=True) for g in self.scenario.holdout))
                actual = bench.run_scenario(modified, budget=k + 1)[policy].result
                self.assertEqual(actual.actions, original.actions[:k + 1])
                self.assertNotEqual(actual.curve[0].sensitivity, original.curve[0].sensitivity)
                self.assertNotEqual(actual.curve[0].specificity, original.curve[0].specificity)

    def test_summary_pairing_and_early_window(self):
        paired = bench.paired_differences(self.runs)
        adaptive = self.runs['adaptive-v1'].result.curve
        coverage = self.runs['coverage'].result.curve
        for k in range(13):
            random_ba = fmean(self.runs[f'random-{seed}'].result.curve[k].balanced_accuracy
                              for seed in (7, 11, 19))
            self.assertAlmostEqual(paired['random']['curve'][k]['balanced_accuracy'],
                                   adaptive[k].balanced_accuracy - random_ba)
            self.assertAlmostEqual(paired['coverage']['curve'][k]['specificity'],
                                   adaptive[k].specificity - coverage[k].specificity)
        for comparison in paired.values():
            self.assertAlmostEqual(comparison['budget_mean_ba'],
                                   fmean(p['balanced_accuracy'] for p in comparison['curve']))
            self.assertAlmostEqual(comparison['early_mean_ba'],
                                   fmean(p['balanced_accuracy'] for p in comparison['curve'][:4]))
        self.assertEqual(bench.describe([.2, .4, .8]),
                         {'n': 3, 'mean': fmean([.2, .4, .8]), 'sd': stdev([.2, .4, .8])})
        self.assertEqual(bench.describe([]), {'n': 0, 'mean': None, 'sd': None})
        self.assertEqual(bench.describe([.2]), {'n': 1, 'mean': .2, 'sd': None})

    def test_failures_are_reported_and_do_not_substitute_random_replicates(self):
        def fail(*args, **kwargs):
            raise RuntimeError('injected fit failure')

        with patch.object(bench, 'run_adaptive_selection', side_effect=fail):
            runs = bench.run_scenario(self.scenario, budget=1)
        self.assertEqual(runs['adaptive-v1'].error, 'RuntimeError: injected fit failure')
        self.assertEqual(len(runs['adaptive-v1'].fits), 0)
        self.assertEqual(len(runs['coverage'].result.curve), 2)
        self.assertEqual(bench.paired_differences(runs), {})
        incomplete = dict(self.runs, **{'random-19': runs['adaptive-v1']})
        self.assertEqual(set(bench.paired_differences(incomplete)), {'coverage'})

    def test_generated_report_preserves_legacy_artifact_digest(self):
        from hashlib import sha256

        root = Path(__file__).resolve().parents[1]
        expected = '61ad59e6fea97da77db66a2f5cf52060469eb8de7a601ceb45aa47eee86211ae'
        self.assertEqual(sha256((root / 'docs/results/adaptive-v1-synthetic.json').read_bytes()).hexdigest(),
                         expected)


class PublishedReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import csv
        import json

        directory = Path(__file__).resolve().parents[1] / 'docs/results/multi_scenario'
        cls.summary = json.loads((directory / 'summary.json').read_text(encoding='utf-8'))
        for name in ('trajectories', 'checkpoints', 'paired_differences'):
            with (directory / f'{name}.csv').open(encoding='utf-8', newline='') as source:
                setattr(cls, name, list(csv.DictReader(source)))

    def test_full_matrix_provenance_and_budget_alignment(self):
        from collections import defaultdict
        from itertools import product

        self.assertEqual(self.summary['protocol_sha256'], bench.fingerprint(bench.protocol()))
        self.assertEqual(self.summary['protocol_sha256'],
                         '9fff7601c57b57497809505b25e233380f492af58dc9e101c2ef63ea760956fe')
        self.assertEqual(self.summary['counts'], {
            'scenarios': 95, 'trajectories_planned': 475, 'trajectories_complete': 475, 'trajectories_failed': 0,
            'checkpoints_planned': 6175, 'checkpoints_reported': 6175, 'successful_fits': 6175,
        })
        scenarios = {(r['regime'], int(r['seed'])): r for r in self.summary['scenarios']}
        self.assertEqual(set(scenarios), set(product(gen.REGIMES, gen.SCENARIO_SEEDS)))
        self.assertEqual(len(scenarios), len(self.summary['scenarios']))
        for seed in gen.SCENARIO_SEEDS:
            self.assertEqual(len({scenarios[r, seed]['source_sha256'] for r in gen.REGIMES}), 1)
        self.assertEqual(len({scenarios['control', s]['source_sha256'] for s in gen.SCENARIO_SEEDS}), 5)
        for role in ('acquisition', 'evaluation'):
            self.assertEqual(len({s[f'{role}_sha256'] for s in scenarios.values()}), 95)

        def trajectory_key(row):
            return row['regime'], int(row['scenario_seed']), row['policy']

        trajectory_rows = {trajectory_key(row): row for row in self.trajectories}
        checkpoints_by_run = defaultdict(list)
        for row in self.checkpoints:
            checkpoints_by_run[trajectory_key(row)].append(row)
        expected = set(product(gen.REGIMES, gen.SCENARIO_SEEDS, (*bench.RANDOM_RUNS, 'coverage', 'adaptive-v1')))
        self.assertEqual(set(trajectory_rows), expected)
        self.assertEqual(set(checkpoints_by_run), expected)
        self.assertEqual(len(self.trajectories), 475)
        self.assertEqual(len(self.checkpoints), 6175)
        baseline_orders = {}
        for key, rows in checkpoints_by_run.items():
            self.assertEqual([int(row['budget']) for row in rows], list(range(13)))
            self.assertEqual([int(row['training_wells']) for row in rows], list(range(54, 91, 3)))
            self.assertEqual([int(row['cost']) for row in rows], [0] + [1] * 12)
            self.assertEqual({row['fit_converged'] for row in rows}, {'True'})
            order = tuple(row['acquisition_id'] for row in rows[1:])
            self.assertEqual(set(order), {f'synthetic-target:{c}' for c in ACQUISITION})
            self.assertEqual(rows[0]['acquisition_id'], '')
            if key[-1] != 'adaptive-v1':
                self.assertEqual(order, baseline_orders.setdefault(key[-1], order))
            series = [float(row['balanced_accuracy']) for row in rows]
            for row in rows:
                self.assertAlmostEqual(float(row['balanced_accuracy']),
                                       (float(row['sensitivity']) + float(row['specificity'])) / 2)
            self.assertEqual(trajectory_rows[key]['status'], 'complete')
            self.assertAlmostEqual(float(trajectory_rows[key]['budget_mean_ba']), fmean(series))
            self.assertAlmostEqual(float(trajectory_rows[key]['early_mean_ba']), fmean(series[:4]))

    def test_published_paired_values_and_regime_summaries(self):
        from collections import defaultdict

        by_checkpoint = {(r['regime'], r['scenario_seed'], r['policy'], r['budget']): r for r in self.checkpoints}
        by_pair = defaultdict(list)
        self.assertEqual(len(self.paired_differences), 2470)
        for row in self.paired_differences:
            regime, seed, baseline, k = (row[f] for f in ('regime', 'scenario_seed', 'comparator', 'budget'))
            adaptive = by_checkpoint[regime, seed, 'adaptive-v1', k]
            comparators = bench.RANDOM_RUNS if baseline == 'random' else ('coverage',)
            for metric in bench.METRICS:
                expected = float(adaptive[metric]) - fmean(
                    float(by_checkpoint[regime, seed, name, k][metric]) for name in comparators
                )
                self.assertAlmostEqual(float(row[metric]), expected)
            by_pair[regime, baseline, int(k)].append(row)
        self.assertEqual(len(by_pair), 19 * 2 * 13)
        for (regime, baseline, k), rows in by_pair.items():
            self.assertEqual({int(r['scenario_seed']) for r in rows}, set(gen.SCENARIO_SEEDS))
            summary = self.summary['regimes'][regime]['adaptive_minus'][baseline]
            for metric in bench.METRICS:
                values = [float(r[metric]) for r in rows]
                self.assertEqual(summary['curve'][k][metric], {'n': 5, 'mean': fmean(values), 'sd': stdev(values)})
            if k == 0:
                for field in ('budget_mean_ba', 'early_mean_ba'):
                    values = [float(r[field]) for r in rows]
                    self.assertEqual(summary[field], {'n': 5, 'mean': fmean(values), 'sd': stdev(values)})
