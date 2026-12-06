"""Record actual NumPy exp calls in the frozen control fixture and exchange kernels' outputs."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
from numpy._core import _multiarray_umath
from scientific_experiment_selection import ablation_benchmark as a, multi_scenario_generator as g

parser = argparse.ArgumentParser()
parser.add_argument("output")
parser.add_argument("--replay")
args = parser.parse_args()
expected = np.load(args.replay, allow_pickle=False) if args.replay else None
native_exp = np.exp
draw = g.standard_draws
calls, role_draws, arrays = [], {}, {}


def capture_draw(seed, role, condition, preparation):
    u, v, noise = draw(seed, role, condition, preparation)
    fingerprint = sha256(np.asarray([u, v], dtype=np.float64).tobytes() + noise.tobytes()).hexdigest()
    role_draws[f"{role}:{condition}:{preparation}"] = fingerprint
    return u, v, noise


def capture_exp(value):
    i = len(calls)
    inputs = np.asarray(value)
    values = np.asarray(native_exp(value))
    arrays[f"in{i}"] = inputs.copy()
    arrays[f"out{i}"] = values.copy()
    if expected is not None:
        restored = expected[f"out{i}"]
        assert inputs.dtype == expected[f"in{i}"].dtype
        assert inputs.shape == expected[f"in{i}"].shape
        assert inputs.tobytes() == expected[f"in{i}"].tobytes(), i
        values = restored
    calls.append(values.shape)
    return values[()] if values.ndim == 0 else values


with patch.object(g, "standard_draws", capture_draw), patch.object(np, "exp", capture_exp):
    scenario = g.make_scenario("control", 101)
if expected is not None:
    assert len(expected.files) == len(calls) * 2 + 3
for role, groups in zip(a.ROLE_KEYS, (scenario.initial, scenario.outcomes, scenario.holdout), strict=True):
    arrays[role] = np.array([rep.spectrum for group in groups for rep in group.replicates])
_, pinned = a.load_reference(a.REFERENCE)
digests = {role: a.fingerprint([asdict(group) for group in groups]) for role, groups in
           zip(a.ROLE_KEYS, (scenario.initial, scenario.outcomes, scenario.holdout), strict=True)}
np.savez(Path(args.output).with_suffix(".npz"), **arrays)
print(json.dumps({
    "dispatch": _multiarray_umath.__cpu_targets_info__["exp"]["dd"]["current"],
    "replay": expected is not None,
    "exp_calls": len(calls),
    "rng_draws": role_draws,
    "digests": digests,
    "exact_roles": {role: digests[role] == digest for role, digest in pinned["control", 101].items()},
}))
