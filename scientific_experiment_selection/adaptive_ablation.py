"""The three synthetic-only selection controls approved in D-025."""
from types import MappingProxyType

from .adaptive_selection import (
    RawFullProbability, WIDTH, difficulty_score, predict_spectrum, source_prototypes,
)
from .logistic import LogisticAdapter
from .selection import CoverageSelector, SyntheticScenario, _run_selection

ZERO_SHIFT = (0.0,) * WIDTH


def is_tfa(design):
    return dict(design.settings).get('analyte') == 'TFA'


class TFAFirstCoverage:
    name = 'tfa-first-coverage'
    seed = None

    def choose(self, available, history, budget):
        tfa = [design.group_id for design in available if is_tfa(design)]
        if tfa:
            return min(tfa)
        return CoverageSelector().choose(available, history, budget)


def rank_difficulty(designs, prototypes, probability):
    """Use V1's nominal-class score with zero shift and its exact tie rule."""
    spectra = tuple(predict_spectrum(prototypes, design, ZERO_SHIFT) for design in designs)
    probabilities = probability.positive_probabilities(spectra)
    ranked = sorted(
        (-difficulty_score(p, int(is_tfa(design))), design.group_id)
        for design, p in zip(designs, probabilities, strict=True)
    )
    return tuple(group_id for _, group_id in ranked)


class FrozenSourceDifficulty:
    name = 'frozen-source-difficulty'
    seed = None

    def choose(self, available, ranks):
        return min((design.group_id for design in available), key=ranks.__getitem__)


class UpdatedLRZeroShift:
    name = 'updated-lr-zero-shift'
    seed = None

    def choose(self, available, prototypes, probability):
        return rank_difficulty(available, prototypes, probability)[0]


def run_difficulty_control(scenario, selector, budget, model):
    """Run a difficulty ablation with only the decision-time data it needs."""
    if type(scenario) is not SyntheticScenario:
        raise ValueError('Only a validated synthetic scenario is supported')
    if not isinstance(model, LogisticAdapter) or model.arm != 'A':
        raise ValueError('Difficulty controls require synthetic Raw/Full Logistic Regression')

    prototypes = MappingProxyType(source_prototypes(scenario.initial))
    for design in scenario.designs:
        predict_spectrum(prototypes, design, ZERO_SHIFT)

    if isinstance(selector, FrozenSourceDifficulty):
        ranks = None

        def choose(available, history, state, training):
            nonlocal ranks
            if ranks is None:
                # The first choice always follows the source-only fit.
                ordered = rank_difficulty(scenario.designs, prototypes, RawFullProbability.from_model(model))
                ranks = MappingProxyType({group_id: rank for rank, group_id in enumerate(ordered)})
            return selector.choose(available, ranks)

        information = ('prospective_designs', 'remaining_budget', 'frozen_source_ranking')
    elif isinstance(selector, UpdatedLRZeroShift):
        def choose(available, history, state, training):
            return selector.choose(available, prototypes, RawFullProbability.from_model(model))

        information = ('prospective_designs', 'remaining_budget',
                       'source_prototypes', 'hypothetical_spectrum_probability')
    else:
        raise ValueError('Unknown difficulty control')

    return _run_selection(scenario, selector, budget, model, 'condition_balanced', choose, information)
