"""Verify exact Issue #41 input fingerprints without fitting any model."""
from dataclasses import asdict
from hashlib import file_digest, sha256
from importlib.metadata import distribution
from itertools import product
import json
import os
from pathlib import Path
import platform
import sys

import numpy as np
from numpy._core import _multiarray_umath as numpy_core
from numpy.lib.introspect import opt_func_info
from threadpoolctl import threadpool_info

from scientific_experiment_selection import multi_scenario_generator as generator
from scientific_experiment_selection.ablation_benchmark import (
    GENERATOR_SHA256, REFERENCE, REFERENCE_SHA256, ROLE_KEYS, fingerprint, load_reference,
)
from scientific_experiment_selection.logistic import dependency_versions

NUMERICAL_SETTINGS = (
    "PYTHONHASHSEED", "NPY_DISABLE_CPU_FEATURES", "OPENBLAS_NUM_THREADS",
    "OPENBLAS_CORETYPE", "OMP_NUM_THREADS", "OMP_DYNAMIC", "MKL_NUM_THREADS",
    "MKL_DYNAMIC", "BLIS_NUM_THREADS",
)


def artifact_identities(versions):
    identities = {}
    for name in versions:
        installed = distribution(name)
        installed_wheel = installed.read_text("WHEEL") or ""
        binaries = {}
        for file in installed.files or ():
            if file.suffix == ".so":
                with installed.locate_file(file).open("rb") as source:
                    binaries[str(file)] = file_digest(source, "sha256").hexdigest()
        identities[name] = {"wheel_metadata": installed_wheel.splitlines(), "shared_objects": binaries}
    return identities


def main():
    versions = dependency_versions()
    # Load the pools before inspecting their runtime settings without fitting.
    import scipy.linalg
    import sklearn

    python_digest = sha256(Path(sys.executable).read_bytes()).hexdigest()
    os_release = platform.freedesktop_os_release()
    exp_dispatch = opt_func_info(func_name="^exp$", signature="float64").get("exp", {}).get("dd")
    environment = {
        "os": os_release.get("PRETTY_NAME"),
        "platform": platform.platform(),
        "python": sys.version,
        "python_executable_sha256": python_digest,
        "packages": versions,
        "artifacts": artifact_identities(versions),
        "numpy_features": getattr(numpy_core, "__cpu_features__", None),
        "numpy_dispatch_features": getattr(numpy_core, "__cpu_dispatch__", None),
        "exp_float64_dispatch": exp_dispatch,
        "exp_float64_dispatch_source": "numpy.lib.introspect.opt_func_info" if exp_dispatch else None,
        "exp_float64_scalar_probe": float(np.exp(float.fromhex("-0x1.4e5e0a72f0539p+2"))).hex(),
        "threadpools": [{k: v for k, v in pool.items() if k != "filepath"} for pool in threadpool_info()],
        "numerical_settings": {name: os.getenv(name) for name in NUMERICAL_SETTINGS},
    }

    generator_digest = sha256(Path(generator.__file__).read_bytes()).hexdigest()
    if generator_digest != GENERATOR_SHA256:
        raise ValueError("Frozen Issue #41 generator checksum mismatch")
    checkpoints, expected = load_reference(REFERENCE)
    scenarios = list(product(generator.REGIMES, generator.SCENARIO_SEEDS))
    if len(scenarios) != 95 or set(expected) != set(scenarios):
        raise ValueError("Expected exactly the 95 archived Issue #41 scenario keys")

    observations = []
    for regime, seed in scenarios:
        scenario = generator.make_scenario(regime, seed)
        reference = expected[regime, seed]
        groups_by_role = (scenario.initial, scenario.outcomes, scenario.holdout)
        for role, groups in zip(ROLE_KEYS, groups_by_role, strict=True):
            actual = fingerprint([asdict(group) for group in groups])
            observations.append({
                "regime": regime, "seed": seed, "role": role,
                "expected": reference[role], "actual": actual,
                "matches": actual == reference[role],
            })
    if len(observations) != 285:
        raise ValueError("Expected exactly 285 archived Issue #41 role fingerprints")
    failed = [row for row in observations if not row["matches"]]
    role_totals = {
        role: {"checked": len(scenarios), "matched": len(scenarios) - sum(row["role"] == role for row in failed)}
        for role in ROLE_KEYS
    }
    print(json.dumps({
        "environment": environment,
        "generator_sha256": generator_digest,
        "reference_sha256": REFERENCE_SHA256,
        "scenario_count": len(scenarios),
        "archived_checkpoint_count": len(checkpoints),
        "fingerprints_checked": len(observations),
        "fingerprints_matched": len(observations) - len(failed),
        "scenarios_matched": len(scenarios) - len({(row["regime"], row["seed"]) for row in failed}),
        "role_totals": role_totals,
        "observations": observations,
    }, indent=2, sort_keys=True))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
