"""Read-only instrumentation of the existing Issue #45 control/101 test."""
import argparse
from dataclasses import asdict
import importlib.metadata as md
import json
import os
import platform
import sys
import unittest
from unittest.mock import patch

import sklearn  # Load the ML libraries before threadpool_info inspects them.
from numpy._core import _multiarray_umath
from threadpoolctl import threadpool_info
import test_ablation_benchmark as test
from scientific_experiment_selection import ablation_benchmark as a

parser = argparse.ArgumentParser()
parser.add_argument("--full-suite", action="store_true")
parser.add_argument("--without-injection", action="store_true")
opts = parser.parse_args()
print(json.dumps({
    "python": sys.version, "platform": platform.platform(),
    "dependencies": {
        **{p: md.version(p) for p in ("numpy", "scipy", "joblib", "threadpoolctl")},
        "scikit-learn": sklearn.__version__,
    },
    "threads": [{k: v for k, v in row.items() if k != "filepath"} for row in threadpool_info()],
    "environment": {k: os.environ.get(k) for k in
                    ("PYTHONHASHSEED", "NPY_DISABLE_CPU_FEATURES", "OPENBLAS_CORETYPE",
                     "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")},
    "exp": _multiarray_umath.__cpu_targets_info__["exp"],
}), flush=True)


def capture(key, scenario, runs, history, historical_roles, tables):
    result = a.record_scenario(key, scenario, runs, history, historical_roles, tables)
    roles = {role: a.fingerprint([asdict(group) for group in groups]) for role, groups in
             zip(a.ROLE_KEYS, (scenario.initial, scenario.outcomes, scenario.holdout), strict=True)}
    mismatch = []
    for row in tables["checkpoints"]:
        checkpoint = dict(zip(a.TABLE_FIELDS["checkpoints"], row, strict=True))
        index = (*key, checkpoint["policy"], checkpoint["budget"])
        if index not in history:
            continue
        expected = history[index]
        actual = {field: checkpoint[field] for field in a.REPRODUCTION_FIELDS}
        changes = {field: {"expected": expected[field], "actual": actual[field]} for field in actual
                   if actual[field] != expected[field]}
        if changes:
            mismatch.append({"checkpoint": index, "differences": changes})
    print(json.dumps({"scenario": key, "expected_role_digests": historical_roles, "actual_role_digests": roles,
                      "errors": {k: v.error for k, v in runs.items()},
                      "reproduction": tables["reproduction"],
                      "checkpoint_field_mismatches": mismatch}), flush=True)
    return result


if opts.without_injection:
    scenario = test.make_scenario("control", 101)
    runs = a.run_scenario(scenario)
    points, roles = a.load_reference(a.REFERENCE)
    tables = {name: [] for name in a.TABLE_FIELDS}
    capture(("control", 101), scenario, runs, points, roles["control", 101], tables)
    sys.exit(0 if all(row[-1] for row in tables["reproduction"]) else 1)

with patch.object(test, "record_scenario", capture):
    if opts.full_suite:
        suite = unittest.defaultTestLoader.discover("tests")
    else:
        suite = unittest.TestSuite([test.AnalysisTests("test_run_continues_and_records_failing_policy")])
    sys.exit(0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1)
