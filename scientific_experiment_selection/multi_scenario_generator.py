"""Frozen, file-free synthetic stress generator for Issue #41."""
from dataclasses import asdict, dataclass
from math import hypot

from .nes_protocol import ACQUISITION, CONDITIONS, SPECIES
from .selection import CandidateExperiment, OutcomeGroup, Replicate, SyntheticScenario
from .spectral import GRID

SCENARIO_SEEDS = (101, 102, 103, 104, 105)
SEVERITIES = ('mild', 'moderate', 'strong')
WELLS = 3
EVALUATION_PREPARATIONS = 2
BASELINE_NOISE = .003
PREPARATION_OFFSET_SD = .005
PREPARATION_LOG_GAIN_SD = .02
ROLE_KEYS = ('batch-signs', 'source', 'acquisition', 'evaluation')


@dataclass(frozen=True)
class BatchTransform:
    offset: float = 0.0
    tilt: float = 0.0
    gain: float = 0.0
    displacement: float = 0.0
    extra_noise: float = 0.0
    tfa_shift: float = 0.0


MAGNITUDES = (
    BatchTransform(.02, .01, .10, 2, .005, .20),
    BatchTransform(.08, .04, .30, 6, .020, .60),
    BatchTransform(.16, .08, .60, 12, .050, 1.20),
)
FAMILIES = (
    ('baseline', ('offset', 'tilt')),
    ('intensity', ('gain',)),
    ('wavelength', ('displacement',)),
    ('noise', ('extra_noise',)),
    ('analyte-dependent', ('tfa_shift',)),
    ('combined', tuple(asdict(MAGNITUDES[0]))),
)
SIGNED = ('offset', 'tilt', 'gain', 'displacement')
REGIMES = ('control',) + tuple(f'{family}-{level}' for family, _ in FAMILIES for level in SEVERITIES)

SOURCE_BATCH = 'synthetic-source'
TARGET_BATCH = 'synthetic-target'
BASELINE = (.12, .0005)
SLOPE_PER_PPM = .00002
TILT_CENTER_SCALE = (525, 175)
CENTERS = (420, 518)
WIDTHS = (28, 34)
TFA_AMPLITUDES = (.70, .22)
OTHER_AMPLITUDES = (.15, .01, .62)


def manifest():
    """Machine-readable settings, including the exact key and draw order."""
    return {
        'generator_version': 'issue-41-v1',
        'scenario_seeds': SCENARIO_SEEDS,
        'regimes': REGIMES,
        'magnitudes': {level: asdict(shift) for level, shift in zip(SEVERITIES, MAGNITUDES, strict=True)},
        'active_fields': dict(FAMILIES),
        'source_and_control': asdict(BatchTransform()),
        'species': SPECIES,
        'conditions': CONDITIONS,
        'acquisition_conditions': ACQUISITION,
        'evaluation_preparations_per_condition': EVALUATION_PREPARATIONS,
        'wells_per_preparation': WELLS,
        'acquisition_cost': 1,
        'wavelength_grid_nm': GRID,
        'linear_baseline_intercept_and_per_ppm': BASELINE,
        'baseline_slope_per_ppm': SLOPE_PER_PPM,
        'baseline_slope_origin_nm': GRID[0],
        'tilt_center_and_scale_nm': TILT_CENTER_SCALE,
        'peak_centers_nm': CENTERS,
        'peak_widths_nm': WIDTHS,
        'tfa_peak_amplitudes': TFA_AMPLITUDES,
        'other_first_peak_intercept_and_per_species_index_and_second_peak': OTHER_AMPLITUDES,
        'tfa_log_peak_shift_signs': (-1, 1),
        'preparation_offset_sd_au': PREPARATION_OFFSET_SD,
        'preparation_log_gain_sd': PREPARATION_LOG_GAIN_SD,
        'baseline_technical_noise_sd_au': BASELINE_NOISE,
        'clipping': False,
        'rng': {
            'algorithm': 'numpy.random.Generator with PCG64 and SeedSequence (default pool_size=4)',
            'role_keys': ROLE_KEYS,
            'sign_entropy': ['scenario_seed', 0],
            'sign_draw': 'integers(0, 2, 4) mapped by 2*i-1',
            'signed_fields_in_order': SIGNED,
            'preparation_entropy': ['scenario_seed', 'role_index', 'condition_index', 'preparation_index'],
            'indexing': 'zero-based in role_keys, conditions and within nominal condition/role',
            'preparation_draws': 'standard_normal(2) for offset then log gain; standard_normal((3, 176)) for well/channel noise',
        },
    }


def _rng(entropy):
    from numpy.random import Generator, PCG64, SeedSequence

    return Generator(PCG64(SeedSequence(entropy)))


def batch_signs(seed):
    return tuple(2 * int(sign) - 1 for sign in _rng([seed, 0]).integers(0, 2, len(SIGNED)))


def batch_transform(regime, seed):
    if type(seed) is not int or seed not in SCENARIO_SEEDS or regime not in REGIMES:
        raise ValueError('Expected a predeclared regime and integer scenario seed 101–105')
    if regime == 'control':
        return BatchTransform()
    family, level = regime.rsplit('-', 1)
    signed = dict(zip(SIGNED, batch_signs(seed), strict=True))
    fields = dict(FAMILIES)[family]
    magnitude = MAGNITUDES[SEVERITIES.index(level)]
    return BatchTransform(**{field: signed.get(field, 1) * getattr(magnitude, field) for field in fields})


def standard_draws(seed, role, condition, preparation):
    rng = _rng([seed, ROLE_KEYS.index(role), CONDITIONS.index(condition), preparation])
    u, v = rng.standard_normal(2)
    return u, v, rng.standard_normal((WELLS, len(GRID)))


def render_spectra(condition, transform, offset_draw, gain_draw, noise_draws):
    """Evaluate the protocol equation given unit-normal draws for one preparation."""
    import numpy as np

    analyte, level = condition.split('_')
    concentration = int(level)
    wavelengths = np.asarray(GRID, dtype=float)
    baseline = BASELINE[0] + BASELINE[1] * concentration
    slope = SLOPE_PER_PPM * concentration
    tilt = (wavelengths - TILT_CENTER_SCALE[0]) / TILT_CENTER_SCALE[1]
    if analyte == 'TFA':
        first, second = TFA_AMPLITUDES
        h = transform.tfa_shift
    else:
        first = OTHER_AMPLITUDES[0] + OTHER_AMPLITUDES[1] * SPECIES.index(analyte)
        second = OTHER_AMPLITUDES[2]
        h = 0.0
    peaks = (first * np.exp(-h) * np.exp(-((wavelengths - CENTERS[0] - transform.displacement) / WIDTHS[0]) ** 2)
             + second * np.exp(h) * np.exp(-((wavelengths - CENTERS[1] - transform.displacement) / WIDTHS[1]) ** 2))
    preparation_mean = (
        baseline + slope * (wavelengths - GRID[0]) + transform.offset + transform.tilt * tilt
        + PREPARATION_OFFSET_SD * offset_draw
        + np.exp(PREPARATION_LOG_GAIN_SD * gain_draw + transform.gain) * peaks
    )
    return preparation_mean + hypot(BASELINE_NOISE, transform.extra_noise) * noise_draws


def make_scenario(regime, seed):
    """Create one immutable realization with independent discovery/evaluation preparations."""
    target = batch_transform(regime, seed)
    source = BatchTransform()

    def group(condition, role, preparation=0):
        batch, shift = (SOURCE_BATCH, source) if role == 'source' else (TARGET_BATCH, target)
        group_id = f'{batch}:{condition}'
        if role == 'evaluation':
            group_id = f'{batch}:evaluation:{condition}:{preparation}'
        rows = render_spectra(condition, shift, *standard_draws(seed, role, condition, preparation))
        label = int(condition.startswith('TFA_'))
        return OutcomeGroup(group_id, batch, tuple(Replicate(tuple(map(float, row)), label) for row in rows))

    designs = tuple(CandidateExperiment(
        f'{TARGET_BATCH}:{condition}', TARGET_BATCH,
        tuple(zip(('analyte', 'concentration'), condition.split('_'), strict=True)), 1,
    ) for condition in ACQUISITION)
    return SyntheticScenario(
        designs,
        tuple(group(c, 'acquisition') for c in ACQUISITION),
        tuple(group(c, 'source') for c in CONDITIONS),
        tuple(group(c, 'evaluation', p) for c in CONDITIONS for p in range(EVALUATION_PREPARATIONS)),
    )
