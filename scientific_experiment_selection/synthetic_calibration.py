"""Residual-space simulation and policies for the frozen Phase 2 calibration study."""
from dataclasses import dataclass
from math import isfinite, sqrt
from statistics import NormalDist

import numpy as np

from .nes_protocol import ACQUISITION, LEVELS, SPECIES
from .selection import BudgetState, SyntheticOracle


NAMESPACE = 20261214
BENCHMARK_SEEDS = range(5001, 5021)
TIE_SEEDS = (7, 11, 19)
TOLERANCE = 1e-12
NOISE_VARIANCE = 0.25
STANDARD_NORMAL = NormalDist()
Z95 = STANDARD_NORMAL.inv_cdf(0.975)

# Multipliers for common intercept, species intercept, slope, quadratic and noise.
REGIMES = {
    "control": (0, 0, 0, 0, 0.5),
    "intercept": (0, 2, 0, 0, 0.5),
    "slope": (0, 0, 2, 0, 0.5),
    "matched_linear": (0, 2, 1, 0, 0.5),
    "common_shift": (2, 0.5, 0, 0, 0.5),
    "heterogeneous": (0, 3, 2, 0, 0.5),
    "nonlinear_misspecification": (0, 2, 1, 2, 0.5),
    "noisy_misspecification": (0, 2, 1, 0, 1.5),
}
POLICIES = ("uniform", "balanced", "higher_level", "residual_priority",
            "uncertainty", "bayesian_design")


def scaled(level):
    return (level - 10) / 10


@dataclass(frozen=True)
class Design:
    group_id: str
    species: int
    level: int

    @property
    def x(self):
        return scaled(self.level)

    @property
    def cost(self):
        return 1


CANDIDATES = tuple(
    Design(f"candidate:{name}", SPECIES.index(species), int(level))
    for name in ACQUISITION for species, level in [name.split("_")]
)
TARGETS = tuple(
    Design(f"evaluator:{species}_{level}:{rep}", index, level)
    for index, species in enumerate(SPECIES) for level in LEVELS for rep in (1, 2)
)
TARGET_X = tuple(map(scaled, LEVELS))
GRID_SIZE = len(SPECIES) * len(LEVELS)


@dataclass(frozen=True)
class Observation:
    design: Design
    residual: float

    @property
    def group_id(self):
        return self.design.group_id

    @property
    def source_prediction(self):
        return self.design.level - self.residual


@dataclass(frozen=True)
class Scenario:
    candidate_outcomes: tuple[Observation, ...]
    evaluator: tuple[Observation, ...]
    evaluator_latent_residuals: tuple[float, ...] | None = None
    preparation_noise_sd: float | None = None

    def __post_init__(self):
        if tuple(row.design for row in self.candidate_outcomes) != CANDIDATES:
            raise ValueError("Candidate roster mismatch")
        if tuple(row.design for row in self.evaluator) != TARGETS:
            raise ValueError("Evaluator roster mismatch")
        if not all(isfinite(row.residual) for row in self.candidate_outcomes + self.evaluator):
            raise ValueError("Nonfinite synthetic residual")
        if self.evaluator_latent_residuals is not None:
            if (len(self.evaluator_latent_residuals) != len(TARGETS)
                    or not all(map(isfinite, self.evaluator_latent_residuals))
                    or self.preparation_noise_sd is None or self.preparation_noise_sd <= 0):
                raise ValueError("Invalid evaluator-only generating parameters")


def rng_for(seed, role, *extra):
    return np.random.Generator(np.random.PCG64(
        np.random.SeedSequence([NAMESPACE, seed, role, *extra])
    ))


def generate_scenario(regime, seed):
    """Return the paired scenario and the audit record; never passed to a policy."""
    common_sd, a_sd, b_sd, q_sd, noise_sd = REGIMES[regime]
    z = rng_for(seed, 0).standard_normal(1 + 3 * len(SPECIES))
    za, zb, zq = z[1:].reshape(3, len(SPECIES))
    intercept = common_sd * z[0] + a_sd * za
    slope = b_sd * zb
    quadratic = q_sd * zq
    z_candidate = rng_for(seed, 1).standard_normal(len(CANDIDATES))
    z_evaluator = rng_for(seed, 2).standard_normal(len(TARGETS))

    def latent(d):
        return float(intercept[d.species] + slope[d.species] * d.x + quadratic[d.species] * d.x ** 2)

    def observe(designs, noise):
        return tuple(
            Observation(d, float(latent(d) + noise_sd * e))
            for d, e in zip(designs, noise, strict=True)
        )

    scenario = Scenario(observe(CANDIDATES, z_candidate), observe(TARGETS, z_evaluator),
                        tuple(map(latent, TARGETS)), noise_sd)
    manifest = {
        "regime": regime, "seed": seed, "latent_standard_normals": z.tolist(),
        "intercepts": intercept.tolist(), "slopes": slope.tolist(), "quadratics": quadratic.tolist(),
        "preparation_noise_sd": noise_sd,
        "candidate_standard_normals": z_candidate.tolist(),
        "evaluator_standard_normals": z_evaluator.tolist(),
        "candidate_residuals": [row.residual for row in scenario.candidate_outcomes],
        "evaluator_residuals": [row.residual for row in scenario.evaluator],
    }
    return scenario, manifest


@dataclass(frozen=True)
class Posterior:
    """Species-local Gaussian posterior with symmetric 2x2 covariance."""
    intercept: float = 0.0
    slope: float = 0.0
    var_intercept: float = 4.0
    covariance: float = 0.0
    var_slope: float = 1.0

    def mean(self, x):
        return self.intercept + x * self.slope

    def cross_covariance(self, x, target_x):
        return self.var_intercept + (x + target_x) * self.covariance + x * target_x * self.var_slope

    def variance(self, x):
        return self.cross_covariance(x, x)

    def update(self, x, observed):
        gain_intercept = self.var_intercept + x * self.covariance
        gain_slope = self.covariance + x * self.var_slope
        denominator = NOISE_VARIANCE + gain_intercept + x * gain_slope
        innovation = (observed - self.mean(x)) / denominator
        return Posterior(
            self.intercept + gain_intercept * innovation,
            self.slope + gain_slope * innovation,
            self.var_intercept - gain_intercept ** 2 / denominator,
            self.covariance - gain_intercept * gain_slope / denominator,
            self.var_slope - gain_slope ** 2 / denominator,
        )

    def utility(self, x):
        numerator = sum(self.cross_covariance(x, t) ** 2 for t in TARGET_X)
        return numerator / (GRID_SIZE * (NOISE_VARIANCE + self.variance(x)))


PRIOR = (Posterior(),) * len(SPECIES)


@dataclass(frozen=True)
class State:
    remaining: tuple[Design, ...]
    acquired: tuple[Observation, ...]
    posteriors: tuple[Posterior, ...]
    budget: BudgetState


@dataclass(frozen=True)
class Decision:
    design: Design
    eligible: tuple[Design, ...]
    score: float | None


def select(policy, state, rng):
    """Read only prospective designs, acquired observations and working posterior."""
    remaining = state.remaining
    if policy == "uniform":
        eligible = remaining
        scores = {}
    elif policy in ("balanced", "higher_level", "residual_priority"):
        by_species = {s: tuple(o for o in state.acquired if o.design.species == s)
                      for s in range(len(SPECIES))}
        min_count = min(len(by_species[d.species]) for d in remaining)
        eligible = tuple(d for d in remaining if len(by_species[d.species]) == min_count)
        scores = {}
        if policy == "higher_level":
            highest = {d.species: max(o.level for o in eligible if o.species == d.species)
                       for d in eligible}
            eligible = tuple(d for d in eligible if d.level == highest[d.species])
        if policy == "residual_priority" and len(state.acquired) >= len(SPECIES):
            scores = {d: abs(by_species[d.species][0].residual) for d in eligible}
    elif policy == "uncertainty":
        eligible = remaining
        scores = {d: state.posteriors[d.species].variance(d.x) for d in eligible}
    elif policy == "bayesian_design":
        eligible = remaining
        scores = {d: state.posteriors[d.species].utility(d.x) for d in eligible}
    else:
        raise ValueError(f"Unknown policy {policy}")

    if scores:
        best = max(scores.values())
        eligible = tuple(d for d in eligible if best - scores[d] <= TOLERANCE)
    eligible = tuple(sorted(eligible, key=lambda d: d.group_id))
    design = eligible[int(rng.integers(len(eligible)))]
    return Decision(design, eligible, scores.get(design))


def initial_state():
    return State(CANDIDATES, (), PRIOR, BudgetState(total=len(CANDIDATES)))


def apply_observation(state, observation):
    design = observation.design
    if design not in state.remaining:
        raise ValueError("Unavailable design")
    s = design.species
    posterior = state.posteriors[s].update(design.x, observation.residual)
    posteriors = state.posteriors[:s] + (posterior,) + state.posteriors[s + 1:]
    return State(tuple(d for d in state.remaining if d != design),
                 state.acquired + (observation,), posteriors, state.budget.spend(design.cost))


def make_oracle(scenario):
    return SyntheticOracle(CANDIDATES, scenario.candidate_outcomes)


def predictive_errors(posteriors, evaluator):
    """Error of corrected frozen prediction, and working latent/predictive variances."""
    errors = np.array([posteriors[o.design.species].mean(o.design.x) - o.residual
                       for o in evaluator])
    latent = np.array([posteriors[o.design.species].variance(o.design.x) for o in evaluator])
    return errors, latent, latent + NOISE_VARIANCE


def score(posteriors, scenario):
    errors, latent, predictive = predictive_errors(posteriors, scenario.evaluator)
    half_width = Z95 * np.sqrt(predictive)
    result = {
        "mae": float(np.mean(np.abs(errors))),
        "rmse": sqrt(float(np.mean(errors ** 2))),
        "bias": float(np.mean(errors)),
        "coverage_95": float(np.mean(np.abs(errors) <= half_width)),
        "working_expected_coverage_95": 0.95,
        "mean_interval_width": float(2 * np.mean(half_width)),
        "latent_variance": float(np.mean(latent)),
        "predictive_variance": float(np.mean(predictive)),
    }
    if scenario.evaluator_latent_residuals is not None:
        noise = scenario.preparation_noise_sd
        probabilities = []
        for obs, truth, width in zip(scenario.evaluator, scenario.evaluator_latent_residuals,
                                     half_width, strict=True):
            d = obs.design
            center = posteriors[d.species].mean(d.x) - truth
            probabilities.append(STANDARD_NORMAL.cdf((center + width) / noise)
                                 - STANDARD_NORMAL.cdf((center - width) / noise))
        result["generating_expected_coverage_95"] = sum(probabilities) / len(probabilities)
    if not all(isfinite(value) for value in result.values()):
        raise ValueError("Nonfinite checkpoint metric")
    return result
