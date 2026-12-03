import unittest
from dataclasses import replace
from importlib.util import find_spec
from unittest.mock import patch

from scientific_experiment_selection.adaptive_ablation import (
    FrozenSourceDifficulty, TFAFirstCoverage, UpdatedLRZeroShift, rank_difficulty,
    run_difficulty_control,
)
from scientific_experiment_selection.adaptive_selection import (
    PrototypeShiftSelector, RawFullProbability, run_adaptive_selection,
)
from scientific_experiment_selection.logistic import LogisticAdapter
from scientific_experiment_selection.multi_scenario_generator import make_scenario
from scientific_experiment_selection.selection import (
    BudgetState, CandidateExperiment, CoverageSelector, Replicate, run_selection,
)


def design(analyte, concentration, cost=1):
    return CandidateExperiment(
        f'synthetic-target:{analyte}_{concentration}', 'synthetic-target',
        (('analyte', analyte), ('concentration', str(concentration))), cost,
    )


class Probabilities:
    def __init__(self, probabilities):
        self.probabilities = probabilities
        self.seen = []

    def positive_probabilities(self, spectra):
        self.seen.extend(spectra)
        return self.probabilities


class SelectionTests(unittest.TestCase):
    def test_tfa_lexical_priority_and_continuation_with_full_history(self):
        tfa_5, tfa_20 = design('TFA', 5), design('TFA', 20)
        pfba_5, pfna_10 = design('PFBA', 5), design('PFNA', 10)
        selector = TFAFirstCoverage()
        self.assertEqual(selector.choose((pfba_5, tfa_5, tfa_20), (), BudgetState(3)), tfa_20.group_id)
        self.assertEqual(selector.choose((pfba_5, tfa_5), (tfa_20,), BudgetState(3, 1)), tfa_5.group_id)
        history = (tfa_20, tfa_5)
        self.assertEqual(selector.choose((pfba_5, pfna_10), history, BudgetState(3, 2)), pfna_10.group_id)
        self.assertEqual(
            selector.choose((pfba_5, pfna_10), history, BudgetState(3, 2)),
            CoverageSelector().choose((pfba_5, pfna_10), history, BudgetState(3, 2)),
        )

    def test_known_class_difficulty_floor_and_lexical_ties(self):
        tfa, pfba, pfna = design('TFA', 5), design('PFBA', 5), design('PFNA', 10)
        prototypes = {('TFA', '5'): (1.0,) * 176, ('PFBA', '5'): (2.0,) * 176, ('PFNA', '10'): (3.0,) * 176}
        probability = Probabilities((1., 0., 1.))
        self.assertEqual(
            rank_difficulty((pfna, tfa, pfba), prototypes, probability),
            (pfba.group_id, pfna.group_id, tfa.group_id),
        )
        self.assertEqual(probability.seen, [prototypes[key] for key in (('PFNA', '10'), ('TFA', '5'), ('PFBA', '5'))])

        probability = Probabilities((1., .25, .5))
        self.assertEqual(rank_difficulty((pfna, tfa, pfba), prototypes, probability),
                         (pfna.group_id, tfa.group_id, pfba.group_id))

    def test_frozen_ranking_only_selects_from_affordable_remaining_designs(self):
        tfa, pfba, pfna = design('TFA', 5, 2), design('PFBA', 5), design('PFNA', 10)
        ranks = {tfa.group_id: 0, pfba.group_id: 1, pfna.group_id: 2}
        selector = FrozenSourceDifficulty()
        self.assertEqual(selector.choose((pfna, pfba), ranks), pfba.group_id)
        self.assertEqual(selector.choose((pfna,), ranks), pfna.group_id)

    def test_updated_ranking_uses_current_probability_on_unshifted_prototypes(self):
        tfa, pfba = design('TFA', 5), design('PFBA', 5)
        prototypes = {('TFA', '5'): (1.,) * 176, ('PFBA', '5'): (2.,) * 176}
        selector = UpdatedLRZeroShift()
        first, second = Probabilities((.25, .25)), Probabilities((.75, .75))
        self.assertEqual(selector.choose((tfa, pfba), prototypes, first), tfa.group_id)
        self.assertEqual(selector.choose((tfa, pfba), prototypes, second), pfba.group_id)
        self.assertEqual(first.seen, second.seen)
        self.assertEqual(second.seen, list(prototypes.values()))


@unittest.skipUnless(find_spec('sklearn'), 'install optional requirements/logistic.txt')
class RunnerTests(unittest.TestCase):
    def test_rank_fits_are_observed_only_and_snapshot_use_matches_control(self):
        scenario = make_scenario('control', 101)
        frozen, updated = FrozenSourceDifficulty(), UpdatedLRZeroShift()
        first_actions = []
        for selector, expected_snapshots in ((frozen, 1), (updated, 3)):
            model = LogisticAdapter('A')
            with patch.object(RawFullProbability, 'from_model', wraps=RawFullProbability.from_model) as snapshot:
                result = run_difficulty_control(scenario, selector, 3, model)
            self.assertEqual(snapshot.call_count, expected_snapshots)
            first_actions.append(result.actions[0].group_id)
            self.assertEqual([p.spent for p in result.curve], [0, 1, 2, 3])
            self.assertEqual([f.sample_count for f in model.fit_trace], [54, 57, 60, 63])
            for k, fit in enumerate(model.fit_trace):
                self.assertEqual(fit.group_ids, tuple(g.group_id for g in scenario.initial)
                                 + tuple(a.group_id for a in result.actions[:k]))
        original = run_adaptive_selection(scenario, PrototypeShiftSelector(), 1, LogisticAdapter('A'))
        self.assertEqual(first_actions, [original.actions[0].group_id] * 2)

    def test_tfa_first_charges_whole_conditions_once(self):
        scenario = make_scenario('control', 101)
        result = run_selection(scenario, TFAFirstCoverage(), 3, LogisticAdapter('A'),
                               evaluation='condition_balanced')
        self.assertEqual([a.group_id for a in result.actions[:2]],
                         ['synthetic-target:TFA_20', 'synthetic-target:TFA_5'])
        self.assertEqual([(a.cost, a.spent) for a in result.actions], [(1, 1), (1, 2), (1, 3)])

    def test_changed_hidden_spectra_and_evaluator_cannot_change_next_action(self):
        scenario = make_scenario('control', 101)

        def perturb(group, flip_label=False):
            return replace(group, replicates=tuple(
                Replicate(tuple(value + 100 for value in r.spectrum), r.label ^ flip_label)
                for r in group.replicates
            ))

        for selector in (TFAFirstCoverage(), FrozenSourceDifficulty(), UpdatedLRZeroShift()):
            with self.subTest(policy=selector.name):
                run = run_difficulty_control
                if isinstance(selector, TFAFirstCoverage):
                    def run(case, policy, budget, model):
                        return run_selection(case, policy, budget, model, evaluation='condition_balanced')

                original = run(scenario, selector, 2, LogisticAdapter('A'))
                visible = original.actions[0].group_id
                altered = replace(
                    scenario,
                    outcomes=tuple(g if g.group_id == visible else perturb(g) for g in scenario.outcomes),
                    holdout=tuple(perturb(g, flip_label=True) for g in scenario.holdout),
                )
                result = run(altered, selector, 2, LogisticAdapter('A'))
                self.assertNotEqual(result.curve[0].balanced_accuracy, original.curve[0].balanced_accuracy)
                self.assertEqual(result.actions, original.actions)
