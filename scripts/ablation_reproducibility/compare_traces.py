"""Compare archived traces from the existing Issue #45 control/101 fixture."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])


def summary(tag):
    return json.loads((root / f'exp-{tag}.json').read_text())


native = summary('native')
masked = summary('masked')
assert native['rng_draws'] == masked['rng_draws']
assert native['exp_calls'] == masked['exp_calls']
assert summary('masked-replay-native')['digests'] == native['digests']
assert summary('native-replay-masked')['digests'] == masked['digests']
print(f"Exact RNG draws: {len(native['rng_draws'])}")

with np.load(root / 'exp-native.npz') as original, np.load(root / 'exp-masked.npz') as alternate:
    calls_changed = 0
    elements_changed = 0
    for i in range(native['exp_calls']):
        original_inputs, alternate_inputs = original[f'in{i}'], alternate[f'in{i}']
        assert original_inputs.dtype == alternate_inputs.dtype
        assert original_inputs.shape == alternate_inputs.shape
        assert original_inputs.tobytes() == alternate_inputs.tobytes()
        expected, actual = original[f'out{i}'], alternate[f'out{i}']
        changes = np.flatnonzero(expected != actual)
        if not changes.size:
            continue
        if calls_changed == 0:
            j = int(changes[0])
            print(f'First difference: call {i} item {j}: '
                  f'{float(original_inputs.flat[j]).hex()} -> '
                  f'{float(expected.flat[j]).hex()} / {float(actual.flat[j]).hex()}')
        calls_changed += 1
        elements_changed += changes.size
    print(f"Calls compared: {native['exp_calls']}, changed calls: {calls_changed}, "
          f'changed outputs: {elements_changed}')

    for role in native['digests']:
        expected, actual = original[role], alternate[role]
        assert np.all(np.signbit(expected) == np.signbit(actual))
        expected_bits, actual_bits = expected.view(np.int64), actual.view(np.int64)
        print(f'{role}: {np.count_nonzero(expected != actual)}/{expected.size} '
              f'max absolute {np.max(np.abs(expected - actual))} '
              f'max ULP {np.max(np.abs(expected_bits - actual_bits))}')
