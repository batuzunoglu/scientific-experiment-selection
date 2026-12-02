"""Issue #39's synthetic-only, no-prescreening prototype-shift selector."""
from dataclasses import dataclass
import math
from statistics import fmean

from .logistic import LogisticAdapter
from .nes_protocol import LEVELS, SPECIES, feature_rows
from .selection import (
    DESIGN_INFORMATION, BudgetState, CandidateExperiment, OutcomeGroup, SyntheticScenario, _run_selection,
)
from .spectral import GRID

WIDTH = len(GRID)
PROBABILITY_FLOOR = 1e-12
LEVEL_NAMES = tuple(str(level) for level in LEVELS)
ADAPTIVE_INFORMATION = DESIGN_INFORMATION + (
    'source_observations', 'acquired_observations', 'hypothetical_spectrum_probability',
)


def _nominal_key(analyte, concentration):
    if analyte not in SPECIES or concentration not in LEVEL_NAMES:
        raise ValueError('Malformed V1 nominal analyte or concentration')
    return analyte, concentration


def _design_key(design):
    settings = dict(design.settings)
    if settings.keys() != {'analyte', 'concentration'}:
        raise ValueError('Expected V1 nominal analyte and concentration settings')
    return _nominal_key(settings['analyte'], settings['concentration'])


def _mean_spectrum(spectra):
    return tuple(fmean(channel) for channel in zip(*spectra, strict=True))


def _condition_mean(group):
    rows = feature_rows((replicate.spectrum for replicate in group.replicates), 'A')
    return _mean_spectrum(rows)


def source_prototypes(source):
    """Map a validated nominal key to exactly one Raw/Full source condition mean."""
    prototypes = {}
    for group in source:
        prefix, separator, condition = group.group_id.partition(':')
        analyte, underscore, concentration = condition.partition('_')
        if prefix != group.batch or not separator or not underscore:
            raise ValueError('Malformed V1 source condition identifier')
        key = _nominal_key(analyte, concentration)
        if key in prototypes:
            raise ValueError(f'Ambiguous source prototype for {key}')
        prototypes[key] = _condition_mean(group)
    return prototypes


def _prototype(prototypes, key):
    try:
        return prototypes[key]
    except KeyError as exc:
        raise ValueError(f'Missing source prototype for {key}') from exc


def estimate_shift(prototypes, acquired):
    """Mean target-minus-source residual, with equal weight per acquired group."""
    if not acquired:
        return (0.0,) * WIDTH

    residuals = []
    for design, outcome in acquired:
        source_mean = _prototype(prototypes, _design_key(design))
        target_mean = _condition_mean(outcome)
        residuals.append(tuple(target - source for target, source in
                               zip(target_mean, source_mean, strict=True)))
    return _mean_spectrum(residuals)


def predict_spectrum(prototypes, design, shift):
    """Return a finite 176-channel hypothetical spectrum for scoring."""
    prototype = _prototype(prototypes, _design_key(design))
    prediction = tuple(source + delta for source, delta in zip(prototype, shift, strict=True))
    return feature_rows((prediction,), 'A')[0]


def difficulty_score(positive_probability, nominal_label):
    """Negative log probability assigned to the known nominal class."""
    if not 0.0 <= positive_probability <= 1.0:
        raise ValueError('Expected finite binary class probability')
    if type(nominal_label) is not int or nominal_label not in (0, 1):
        raise ValueError('Expected binary nominal class')
    probability = positive_probability if nominal_label == 1 else 1.0 - positive_probability
    return -math.log(max(probability, PROBABILITY_FLOOR))


@dataclass(frozen=True, slots=True)
class RawFullProbability:
    """Snapshot of just the fitted numeric state needed for binary probabilities."""

    _mean: tuple[float, ...]
    _scale: tuple[float, ...]
    _coefficients: tuple[float, ...]
    _intercept: float

    @classmethod
    def from_model(cls, model):
        if model.arm != 'A' or model.scaler_ is None or model.classifier_ is None:
            raise ValueError('Fitted synthetic Raw/Full Logistic Regression required')
        scaler, classifier = model.scaler_, model.classifier_
        if tuple(classifier.classes_) != (0, 1):
            raise ValueError('Expected fitted binary class order (0, 1)')
        return cls(tuple(map(float, scaler.mean_)), tuple(map(float, scaler.scale_)),
                   tuple(map(float, classifier.coef_[0])), float(classifier.intercept_[0]))

    def positive_probabilities(self, spectra):
        import numpy as np
        from scipy.special import expit
        from threadpoolctl import threadpool_limits

        raw = np.asarray(feature_rows(spectra, 'A'), dtype=float).reshape(-1, WIDTH)
        standardized = (raw - self._mean) / self._scale
        with threadpool_limits(limits=1):
            logits = standardized @ self._coefficients + self._intercept
        if not np.isfinite(logits).all():
            raise ValueError('Hypothetical spectrum produced a nonfinite logit')
        return tuple(map(float, expit(logits)))


@dataclass(frozen=True, slots=True)
class AdaptiveView:
    designs: tuple[CandidateExperiment, ...]
    budget: BudgetState
    source: tuple[OutcomeGroup, ...]
    acquired: tuple[tuple[CandidateExperiment, OutcomeGroup], ...]
    probability: RawFullProbability


class PrototypeShiftSelector:
    name = 'adaptive-v1'
    seed = None

    def choose(self, view: AdaptiveView) -> str:
        prototypes = source_prototypes(view.source)
        shift = estimate_shift(prototypes, view.acquired)
        spectra = tuple(predict_spectrum(prototypes, design, shift) for design in view.designs)
        probabilities = view.probability.positive_probabilities(spectra)
        ranked = ((-difficulty_score(probability, int(_design_key(design)[0] == 'TFA')), design.group_id)
                  for design, probability in zip(view.designs, probabilities, strict=True))
        return min(ranked)[1]


def run_adaptive_selection(scenario, selector: PrototypeShiftSelector, budget, model: LogisticAdapter):
    """Use the existing synthetic reveal/fit/evaluate loop with an adaptive view."""
    if type(scenario) is not SyntheticScenario:
        raise ValueError('Only a validated synthetic scenario is supported')
    if not isinstance(model, LogisticAdapter) or model.arm != 'A':
        raise ValueError('V1 requires synthetic Raw/Full Logistic Regression')

    source = scenario.initial
    prototypes = source_prototypes(source)
    for design in scenario.designs:
        _prototype(prototypes, _design_key(design))

    def choose(affordable, history, state, training):
        acquired = tuple(zip(history, training[len(source):], strict=True))
        return selector.choose(AdaptiveView(
            affordable, state, source, acquired, RawFullProbability.from_model(model),
        ))

    return _run_selection(scenario, selector, budget, model, 'condition_balanced', choose,
                          ADAPTIVE_INFORMATION)
