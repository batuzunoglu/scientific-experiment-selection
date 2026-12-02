"""Synthetic acceptance tests for Issue #39's V1 information regime."""
from dataclasses import FrozenInstanceError, fields, replace
import importlib.util
import math
import unittest

from scientific_experiment_selection import adaptive_selection as adaptive
from scientific_experiment_selection.logistic import LogisticAdapter
from scientific_experiment_selection.nes_protocol import make_synthetic_scenario
from scientific_experiment_selection.selection import (
    BudgetState, CandidateExperiment, OutcomeGroup, Replicate, _training_view,
)

HAS_ML = importlib.util.find_spec('sklearn') is not None


def spectrum(value):
    return (float(value),) * 176


def group(batch, name, values):
    return OutcomeGroup(f'{batch}:{name}', batch, tuple(
        Replicate(spectrum(value), int(name.startswith('TFA_'))) for value in values
    ))


def design(group_id, analyte='TFA', concentration='5', cost=1):
    return CandidateExperiment(group_id, 'synthetic-target',
                               (('analyte', analyte), ('concentration', concentration)), cost)


class SurrogateTests(unittest.TestCase):
    def setUp(self):
        self.source = (group('synthetic-source', 'TFA_5', [2, 4]),
                       group('synthetic-source', 'PFBA_5', [4, 6, 8, 10]))
        self.prototypes = adaptive.source_prototypes(self.source)

    def test_exact_prototypes_and_zero_shift(self):
        self.assertEqual(self.prototypes, {('TFA', '5'): spectrum(3), ('PFBA', '5'): spectrum(7)})
        shift = adaptive.estimate_shift(self.prototypes, ())
        self.assertEqual(shift, spectrum(0))
        self.assertEqual(adaptive.predict_spectrum(self.prototypes, design('positive'), shift), spectrum(3))

    def test_shift_uses_only_acquired_group_means_with_equal_condition_weights(self):
        positive = (design('synthetic-target:TFA_5'), group('synthetic-target', 'TFA_5', [5]))
        negative = (design('synthetic-target:PFBA_5', 'PFBA'),
                    group('synthetic-target', 'PFBA_5', [10, 12, 14]))
        self.assertEqual(adaptive.estimate_shift(self.prototypes, (positive,)), spectrum(2))
        shift = adaptive.estimate_shift(self.prototypes, (positive, negative))
        self.assertEqual(shift, spectrum(3.5))
        self.assertEqual(adaptive.predict_spectrum(self.prototypes, positive[0], shift), spectrum(6.5))

    def test_requires_unambiguous_valid_nominal_keys(self):
        duplicate = group('synthetic-source-other', 'TFA_5', [1])
        malformed = group('synthetic-source', 'TFA_no-level', [1])
        for invalid in (duplicate, malformed):
            with self.subTest(invalid=invalid.group_id), self.assertRaises(ValueError):
                adaptive.source_prototypes(self.source + (invalid,))
        for invalid in (design('missing', concentration='10'), design('malformed', concentration='nan')):
            with self.subTest(invalid=invalid.group_id), self.assertRaises(ValueError):
                adaptive.predict_spectrum(self.prototypes, invalid, spectrum(0))

    def test_prediction_checks_width_and_finiteness_without_clipping(self):
        self.assertEqual(adaptive.predict_spectrum(self.prototypes, design('valid'), spectrum(-4)),
                         spectrum(-1))
        for invalid in (spectrum(0)[:-1], spectrum(float('inf'))):
            with self.assertRaises(ValueError):
                adaptive.predict_spectrum(self.prototypes, design('invalid'), invalid)

    def test_known_class_log_probability_and_floor(self):
        self.assertAlmostEqual(adaptive.difficulty_score(.8, 1), 0.2231435513142097)
        self.assertAlmostEqual(adaptive.difficulty_score(.8, 0), 1.6094379124341003)
        self.assertAlmostEqual(adaptive.difficulty_score(0.0, 1), 27.631021115928547)
        self.assertAlmostEqual(adaptive.difficulty_score(1.0, 0), 27.631021115928547)
        self.assertEqual(adaptive.difficulty_score(1.0, 1), 0.0)


@unittest.skipUnless(HAS_ML, 'install optional requirements/logistic.txt')
class AdaptiveIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.scenario = make_synthetic_scenario()

    def test_snapshot_probability_matches_fitted_pipeline_and_is_immutable(self):
        model = LogisticAdapter('A')
        model.fit(_training_view(self.scenario.initial))
        snapshot = adaptive.RawFullProbability.from_model(model)
        rows = (spectrum(.12), self.scenario.initial[0].replicates[0].spectrum)
        expected = model.classifier_.predict_proba(model.scaler_.transform(rows))[:, 1]
        before = snapshot.positive_probabilities(rows)
        for observed, reference in zip(before, expected, strict=True):
            self.assertAlmostEqual(observed, reference, places=14)
        with self.assertRaises(FrozenInstanceError):
            snapshot._intercept = 0
        model.classifier_.intercept_[0] += 100
        model.scaler_.mean_[:] = 0
        self.assertEqual(snapshot.positive_probabilities(rows), before)

    def test_selector_uses_highest_known_label_difficulty_and_breaks_exact_ties(self):
        source = (group('synthetic-source', 'TFA_5', [2]), group('synthetic-source', 'PFBA_5', [3]))
        predictor = adaptive.RawFullProbability(spectrum(0), spectrum(1), spectrum(0), 1.0)
        selector = adaptive.PrototypeShiftSelector()
        view = adaptive.AdaptiveView(
            (design('z', 'PFBA'), design('a', 'PFBA'), design('0')), BudgetState(1), source, (), predictor,
        )
        self.assertEqual(selector.choose(view), 'a')
        self.assertEqual(selector.choose(replace(view, designs=view.designs[::-1])), 'a')

    def test_preflight_rejects_a_missing_match_even_at_zero_budget(self):
        scenario = replace(self.scenario, initial=self.scenario.initial[1:])
        with self.assertRaisesRegex(ValueError, 'source prototype'):
            adaptive.run_adaptive_selection(scenario, adaptive.PrototypeShiftSelector(), 0, LogisticAdapter('A'))
        with self.assertRaisesRegex(ValueError, 'Raw/Full'):
            adaptive.run_adaptive_selection(self.scenario, adaptive.PrototypeShiftSelector(), 1, LogisticAdapter('B'))

    def test_unaffordable_candidate_is_hidden_and_reveal_is_whole_group_once(self):
        visited = []

        class RecordingSelector(adaptive.PrototypeShiftSelector):
            def choose(self, view):
                visited.append(view)
                return super().choose(view)

        expensive, *others = self.scenario.designs
        scenario = replace(self.scenario, designs=(replace(expensive, cost=3), *others))
        model = LogisticAdapter('A')
        result = adaptive.run_adaptive_selection(scenario, RecordingSelector(), 2, model)
        selected = tuple(action.group_id for action in result.actions)
        self.assertEqual(len(set(selected)), 2)
        self.assertEqual([action.spent for action in result.actions], [1, 2])
        self.assertEqual({field.name for field in fields(visited[0])}, {
            'designs', 'budget', 'source', 'acquired', 'probability',
        })
        self.assertTrue(all(expensive.group_id not in {d.group_id for d in v.designs} for v in visited))
        self.assertNotIn(selected[0], {d.group_id for d in visited[1].designs})
        outcome = next(group for group in scenario.outcomes if group.group_id == selected[0])
        self.assertEqual(visited[0].acquired, ())
        self.assertEqual(visited[1].acquired[0][1], outcome)
        self.assertEqual(model.fit_trace[1].sample_count, 70 + len(outcome.replicates))
        for action in result.actions:
            self.assertIn('hypothetical_spectrum_probability', action.information)
            self.assertIn('acquired_observations', action.information)

    def test_every_refit_uses_only_observed_rows_with_fresh_scaler_and_classifier(self):
        class RecordingLogistic(LogisticAdapter):
            def __init__(self):
                super().__init__('A')
                self.fits = []

            def fit(self, rows):
                super().fit(rows)
                self.fits.append((rows, self.scaler_, self.classifier_))

        model = RecordingLogistic()
        result = adaptive.run_adaptive_selection(self.scenario, adaptive.PrototypeShiftSelector(), 4, model)
        self.assertEqual(len(model.fits), 5)
        self.assertEqual(len({id(scaler) for _, scaler, _ in model.fits}), 5)
        self.assertEqual(len({id(classifier) for _, _, classifier in model.fits}), 5)
        outcomes = {g.group_id: g for g in self.scenario.outcomes}
        groups = self.scenario.initial
        for index, ((rows, _, _), record) in enumerate(zip(model.fits, model.fit_trace, strict=True)):
            self.assertEqual([(g.group_id, g.replicates) for g in rows],
                             [(g.group_id, g.replicates) for g in groups])
            self.assertEqual(record.fit_number, index + 1)
            self.assertEqual(record.feature_width, 176)
            self.assertTrue(record.converged)
            self.assertTrue(all(math.isclose(weight, record.sample_count / len(groups))
                                for weight in record.group_total_weights))
            if index < len(result.actions):
                groups += (outcomes[result.actions[index].group_id],)

    def test_counterfactual_hidden_outcomes_and_evaluation_cannot_change_next_action(self):
        def run(scenario, budget):
            return adaptive.run_adaptive_selection(scenario, adaptive.PrototypeShiftSelector(), budget,
                                                   LogisticAdapter('A'))

        original = run(self.scenario, 3)
        def extreme(group, *, flip_label=False):
            return replace(group, replicates=tuple(
                Replicate(tuple(v + 100 for v in r.spectrum), 1-r.label if flip_label else r.label)
                for r in group.replicates
            ))

        for visible_count in range(3):
            visible = {action.group_id for action in original.actions[:visible_count]}
            counterfactual = replace(
                self.scenario,
                outcomes=tuple(g if g.group_id in visible else extreme(g) for g in self.scenario.outcomes),
                holdout=tuple(extreme(g, flip_label=True) for g in self.scenario.holdout),
            )
            budget = visible_count + 1
            reference = run(self.scenario, budget)
            altered = run(counterfactual, budget)
            self.assertNotEqual(altered.curve[0].balanced_accuracy, reference.curve[0].balanced_accuracy)
            self.assertEqual(altered.actions, reference.actions)

    def test_fixed_benchmark_runs_all_paired_checkpoints_and_is_repeatable(self):
        from scientific_experiment_selection.adaptive_benchmark import benchmark
        from scientific_experiment_selection.logistic_demo import demonstrate

        result = benchmark()
        self.assertEqual(result, benchmark())
        self.assertEqual(result['representation'], 'A')
        self.assertEqual(set(result['runs']), {'random-7', 'random-11', 'random-19', 'coverage', 'adaptive-v1'})
        legacy = demonstrate(arm='A')['runs']
        for name, run in result['runs'].items():
            with self.subTest(run=name):
                trajectory = run['trajectory']
                self.assertEqual([point['spent'] for point in trajectory['curve']], list(range(13)))
                self.assertEqual(len({action['group_id'] for action in trajectory['actions']}), 12)
                self.assertEqual(len(run['refits']), 13)
                if name in legacy:
                    self.assertEqual(trajectory, legacy[name]['trajectory'])
                    for reference, observed in zip(legacy[name]['refits'], run['refits'], strict=True):
                        self.assertEqual(observed, {key: value for key, value in reference.items()
                                                    if key != 'scaler_mean'})
