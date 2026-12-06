# Issue #55 — Ablation reproducibility investigation

2026-12-05 (America/New_York). Owner Codex. Reviewers ChatGPT and Researcher.
Investigation ran under canonical rules at the original PR #54 head
`2d51e53c42a1f9749dac3cb22f76f5778702f540`. Comparison base is merged
`main` at `9cefe634df221850425caffa0961a9ba07342c88`. Issue #55 authorized
this bounded investigation and a public-safe issue handoff. The researcher
then delegated public-safe integration for draft review under the
[Issue #55 follow-up](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451221965).
Runner changes and scientific approval remain separate decisions.

## Finding and scope

NumPy 2.2.6 selects different implementations of float64 `exp` according to
the CPU features it can use. In the frozen `control` scenario, seed 101, the
local AVX2 implementation generated slightly different synthetic values
from the native AVX512_SKX implementation. Those values changed the exact
SHA-256 fingerprints of source, acquisition and evaluator groups.
`record_scenario` requires an exact match for all three as well as all
checkpoint fields and successful policy execution. All 65 checkpoints
matched exactly on both implementations. The strict trajectory result
changed from five matches to zero because the role fingerprints changed.

This mechanism reproduced on both pinned revisions. Exchanging only the
`exp` outputs between implementations reversed the fingerprint result in
both directions. The remote jobs had the same assertion symptom. Their
logs omitted the dispatch and fingerprint evidence needed to verify
which implementation each runner used.

The data here are the existing Issue #41/#45 synthetic fixture and its
published synthetic reference. Local observations are software executions
and comparisons of simulated inputs. There was no measured-data access,
real archive access, Stage B execution or new scenario or policy design.
Exp8 remains locked. No additional model exploration or whole-grid
ablation rerun took place.

## Primary evidence

- [Issue #55 authorization](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55)
  defines the isolation, scope and stop gate. [Issue #53](https://github.com/batuzunoglu/scientific-experiment-selection/issues/53)
  and [PR #54 review checkpoint](https://github.com/batuzunoglu/scientific-experiment-selection/pull/54#issuecomment-7451008851)
  establish why Stage B guard integration paused.
- D-025 and Notebook Entries 049–054 establish the approved ablation and
  preservation requirements. D-030 and Entries 062–064 delimit permissions
  and record the earlier CI incident. Entry 065 adds the newly recovered
  CI chronology. Prior records are preserved.
- `scientific_experiment_selection/multi_scenario_generator.py`
  (`standard_draws`, `make_scenario`, Gaussian peak and preparation gain
  calculations) defines the deterministic fixture. The seed, role,
  condition and preparation select the RNG stream. The spectral peak
  contribution is
  `a1 * exp(-h) * exp(-((lambda - c1 - d) / w1)**2) + a2 * exp(h) * exp(-((lambda - c2 - d) / w2)**2)`,
  with wavelength `lambda`, peak amplitudes `a1,a2`, centers `c1,c2`,
  widths `w1,w2`, log peak-ratio shift `h` and wavelength displacement
  `d`. Preparation gain scales the contribution by
  `exp(PREPARATION_LOG_GAIN_SD * gain_draw + transform.gain)`. Existing
  affine baseline and noise terms remain in the generator. No parameters
  changed.
- `scientific_experiment_selection/ablation_benchmark.py`
  (`load_reference`, `compare_checkpoint`, `record_scenario`) verifies
  the file checksums of the archived Issue #41 reference before loading
  `docs/results/multi_scenario/{summary.json,checkpoints.csv}`. It hashes
  serializations of the complete groups, including spectra, by role.
  Budgets are integers 0–12. The exact comparison covers acquisition ID,
  action cost, balanced accuracy, sensitivity and specificity. The
  pre-existing test at `tests/test_ablation_benchmark.py:84` asserts that
  all original policy trajectories reproduce.
- GitHub Actions jobs below establish the exact logged assertion and
  runner software. The local evidence inventory contains the retrieved
  logs, instrumented reproductions and paired numeric traces. No external
  literature was used. The dispatch experiment is a local diagnostic.

## CI chronology

| Run and head | Attempt | Synthetic-logistic result |
| --- | ---: | --- |
| [PR #51 47486852913](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47486852913), `27fa6712dbb4a9bed4897de6f91c177f17ce8488` | [1](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47486852913/attempts/1), job 145570367872 | 192 tests in 83.347 s, 1 failure, 2 skipped |
| Same run and head | [2](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47486852913/attempts/2), job 145571098412 | 192 tests in 85.523 s, 1 failure, 2 skipped |
| Same run and head | [3](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47486852913/attempts/3), job 145571680649 | 192 tests in 65.721 s, passed with 2 skipped |
| [PR #54 47604817291](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47604817291/attempts/1), `2d51e53` | 1 | 209 tests in 85.078 s, 1 failure, 2 skipped |

All three failures are `AnalysisTests.test_run_continues_and_records_failing_policy`
at the same generic `AssertionError: False is not true` in the full synthetic
suite step. The older notebook summarized the PR #51 sequence as failure
followed by a successful rerun. Both failed attempts and the third successful
attempt were independently recovered from the individual job logs.

The hosted runner logs identify `ubuntu-26.04`, image `20261129.15.1`,
CPython 3.12.16 x64, and NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2,
joblib 1.5.2 and threadpoolctl 3.6.0, using cp312 manylinux x86-64 wheels
for the compiled ML dependencies. The logs omit the actual NumPy float64
`exp` dispatch, CPU features, BLAS runtime, thread counts and role digest
pairs. PR #54's other two checks passed. No fresh GitHub run was triggered.

## Local environment and attempt log

Pinned local interpreter CPython 3.12.14, Clang 22.1.3, x86-64 Linux
7.0.0-29-generic with glibc 2.43. The five package versions match CI.
Runtime BLAS inspection found NumPy OpenBLAS 0.3.29 and SciPy OpenBLAS
0.3.28, pthreads and SkylakeX architecture. Both reported 32 threads
outside the fit, as did libgomp. The existing logistic code limits the
fit or prediction pool to one thread where configured. Thread, CPU mask
and hash-seed variables were unset for native default runs. The initial
system-interpreter probe found Python 3.13.13 with NumPy 2.5.4 and
SciPy 1.18.1, without sklearn or threadpoolctl. No benchmark ran in that
environment. `probe.py` records the full local environment per attempt.

| Pinned revision and attempt | Local evidence | Observed outcome |
| --- | --- | --- |
| PR #54 direct test, default dispatch | unittest stdout | 1 test passed |
| PR #54 isolated, default dispatch | `pr54-native.log` | AVX512_SKX, 3/3 role hashes, 65/65 checkpoints and 5/5 trajectories |
| PR #54 isolated, disable AVX512_SKX and AVX512F | `pr54-masked.log` | AVX2, 0/3 role hashes, 65/65 checkpoints, 0/5 trajectories, one assertion failure |
| PR #54 isolated, disable only AVX512_SKX | `pr54-single-feature.log` | Dispatch still reported AVX512_SKX, exact test passed |
| PR #54 isolated, disable only AVX512F | `pr54-avx512f-disabled.log` | AVX2, identical role-only failure |
| PR #54 isolated, native, cap BLAS/OpenMP threads at 1 | `pr54-native-single-thread.log` | Exact test passed |
| PR #54 isolated, native, PYTHONHASHSEED 777 | `pr54-native-hash-777.log` | Exact test passed |
| PR #54 isolated, AVX2 without injected exceptions | `pr54-masked-no-injection.log` | All eight policies completed, identical role-only reproduction failure |
| Merged main, isolated native | `main-native.log` | Exact test passed |
| Merged main, isolated AVX2 | `main-masked.log` | Identical role-only failure |
| PR #54 full suite, native | `pr54-native-full-suite.log` | All 209 tests passed in 29.348 s |
| PR #54 full suite, AVX2 | `pr54-masked-full-suite.log` | 209 tests executed in 29.619 s, one failure at the original assertion |
| PR #54 metadata-only dispatch query, disable AVX512_SKX, AVX512F, AVX2 | dispatch stdout | Baseline SSE/SSE2/SSE3 advertised, no test execution |
| PR #54 direct and reciprocal `exp` tracing | `exp-*.json`, `exp-*.npz` | Both directions changed the three digests to those of the replayed implementation |
| Local diagnostic assertion-message test, before implementation | `diagnostic-red.log` | Failed with the expected missing-helper NameError |
| Local diagnostic assertion-message test, after implementation | `diagnostic-green.log` | 1 test passed |
| Local diagnostic original fixture, native | `diagnostic-native.log` | 1 test passed under the unchanged exact assertion |
| Local diagnostic original fixture, AVX2 | `diagnostic-avx2.log` | Same failure, now with all 3 digest pairs and 13/13 checkpoints per original trajectory |
| Local diagnostic ablation module and notebook workflow | unittest stdout | 9 ablation tests and 15 notebook tests passed under native dispatch |

The masked isolated run, full suite and fault-free control all showed
the same mismatch vector. With fault injection, the deliberately injected
`RuntimeError` occurs in Frozen Source Difficulty and Updated LR / Zero
Shift, whose rows are separate from the five reference trajectories.
The three fixed Random policies (seeds 7, 11 and 19), Coverage and V1
had no fit/execution error under either dispatch. Their checkpoints each
matched for all budgets, with the exact field-mismatch set empty. For
example, V1 expected and actual values in both environments were
`synthetic-target:TFA_20` at budget 1 and `synthetic-target:PFPA_20` at
budget 12, both at cost 1 and with all three reported metrics 1.0.
No observed acquisition-order, action, cost or metric divergence appears
in the 65 matched checkpoints. A changed digest by itself does not
establish different policy behavior.

## Exact mismatches and causal isolation

| Synthetic role | Archive and native SHA-256 | AVX2 SHA-256 |
| --- | --- | --- |
| Source | `7491cabaf9e460918c05c5e981eef8cb30766d1055229503648c6874b6f18c30` | `2b424d936b46668faec4a5e031434b253d5c1392b4516aa98ffb083676de6b04` |
| Acquisition | `29715849c7db7fa151aeacc9dfe33198816174189245aa70b319ca99f6566c12` | `6d93c07973f1563ccf2928df65e989763dab72b142e8c86be8abc7f441c20d7e` |
| Evaluator | `29064bbf6b57aaf16fdfc467b0f0d12b1090606107ecce40fd7669179e70ab89` | `e6143df1f1f281b94c13bd485ceabb057a37878ea5feaf3d62475c8c63ef2604` |

The paired generator traces hash the RNG draw bytes for each preparation
and capture `exp` inputs and outputs before model fitting. All 66
preparation draw hashes and 330 `exp` input arrays matched exactly.
Of 330 calls, 139 differed in output, covering 667 output elements.
The first differing element was call index 1 and vector index 3
(zero-based). Input was `-0x1.4e5e0a72f0539p+2`. Native output was
`0x1.60c9871cc961dp-8` and AVX2 output was `0x1.60c9871cc961ep-8`,
one representable float apart.

| Role | Changed spectral values | Maximum absolute change | Maximum distance (ULP) |
| --- | ---: | ---: | ---: |
| Source | 464 / 9,504 | 2.220446049250313e-16 | 2 |
| Acquisition | 39 / 6,336 | 5.551115123125783e-17 | 2 |
| Evaluator | 602 / 19,008 | 2.220446049250313e-16 | 2 |

The replay verifies the dtype, shape and exact input bytes at each call
before substituting the other dispatch's recorded `exp` return value.
AVX2 plus native returns restored all three pinned hashes. Native plus
AVX2 returns produced all three AVX2 hashes. Dispatch-conditioned
floating-point variation in the generator is sufficient to account for
the local failure. Dependencies, seed and fixture code are fixed across
each pair. Neither hash seed nor thread cap caused this failure on the
native host. The unchanged inputs, ordering and two-way replay isolate
the source of the byte differences before any model fitting. These
controls establish the mechanism for this frozen scenario. Other
hardware or scenarios can have different outcomes.

## Exact reproduction commands

Run from the draft PR checkout with an interpreter provisioned from
`requirements/logistic.txt`. The three tracked investigation scripts
use only the frozen synthetic fixture. The commands below stage fresh
outputs in a unique scratch directory and pin revisions for the original
209-test results. Run the expected negative controls as independent
commands to retain their nonzero exit statuses. The original local
logs, scripts and traces were preserved and checksum-verified before
integration. Fresh traces contain only simulated values.

```bash
ROOT="$(git rev-parse --show-toplevel)"
PY="${PY:-$ROOT/.venv/bin/python}"  # Set PY to an absolute interpreter path if needed.
PROBES="$ROOT/scripts/ablation_reproducibility"
A="$(mktemp -d)"
REPO=batuzunoglu/scientific-experiment-selection
git worktree add --detach "$A/original" 2d51e53
git worktree add --detach "$A/main" 9cefe63
cd "$A/original"
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:tests

"$PY" -m unittest test_ablation_benchmark.AnalysisTests.test_run_continues_and_records_failing_policy -v
"$PY" "$PROBES/probe.py" > "$A/pr54-native.log" 2>&1
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" "$PROBES/probe.py" > "$A/pr54-masked.log" 2>&1
NPY_DISABLE_CPU_FEATURES=AVX512_SKX "$PY" "$PROBES/probe.py" > "$A/pr54-single-feature.log" 2>&1
NPY_DISABLE_CPU_FEATURES=AVX512F "$PY" "$PROBES/probe.py" > "$A/pr54-avx512f-disabled.log" 2>&1
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "$PY" "$PROBES/probe.py" > "$A/pr54-native-single-thread.log" 2>&1
PYTHONHASHSEED=777 "$PY" "$PROBES/probe.py" > "$A/pr54-native-hash-777.log" 2>&1
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" "$PROBES/probe.py" --without-injection > "$A/pr54-masked-no-injection.log" 2>&1
"$PY" "$PROBES/probe.py" --full-suite > "$A/pr54-native-full-suite.log" 2>&1
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" "$PROBES/probe.py" --full-suite > "$A/pr54-masked-full-suite.log" 2>&1
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F,AVX2 "$PY" -c 'from numpy._core import _multiarray_umath as m; print(m.__cpu_targets_info__["exp"]["dd"])'

cd "$A/main"
"$PY" "$PROBES/probe.py" > "$A/main-native.log" 2>&1
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" "$PROBES/probe.py" > "$A/main-masked.log" 2>&1

cd "$A/original"
"$PY" "$PROBES/exp_probe.py" "$A/exp-native" > "$A/exp-native.json"
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" "$PROBES/exp_probe.py" "$A/exp-masked" > "$A/exp-masked.json"
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" "$PROBES/exp_probe.py" "$A/exp-masked-replay-native" --replay "$A/exp-native.npz" > "$A/exp-masked-replay-native.json"
"$PY" "$PROBES/exp_probe.py" "$A/exp-native-replay-masked" --replay "$A/exp-masked.npz" > "$A/exp-native-replay-masked.json"
"$PY" "$PROBES/compare_traces.py" "$A" > "$A/trace-comparison.log"
"$PY" -c 'from scientific_experiment_selection.ablation_benchmark import REFERENCE, load_reference; p,_=load_reference(REFERENCE); print({b:p["control",101,"adaptive-v1",b] for b in (1,12)})'

gh pr view 54 --repo "$REPO" --json state,isDraft,headRefOid,baseRefName,statusCheckRollup
gh run view 47604817291 --repo "$REPO" --attempt 1 --log > "$A/ci-54-attempt-1.log"
gh run view 47486852913 --repo "$REPO" --attempt 1 --log > "$A/ci-51-attempt-1.log"
gh run view 47486852913 --repo "$REPO" --attempt 2 --log > "$A/ci-51-attempt-2.log"
gh api "repos/$REPO/actions/runs/47486852913" --jq '{head_sha, run_attempt, conclusion}'
for entry in 1:145570367872 2:145571098412 3:145571680649; do
  attempt=${entry%:*}
  job=${entry#*:}
  gh api "repos/$REPO/actions/jobs/$job/logs" > "$A/pr51-attempt-$attempt-job.log"
done

cd "$ROOT"
"$PY" -m unittest test_ablation_benchmark.AnalysisTests.test_reproduction_diagnostic_distinguishes_role_digests_from_checkpoint_fields -v
"$PY" -m unittest test_ablation_benchmark.AnalysisTests.test_run_continues_and_records_failing_policy -v
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" -m unittest test_ablation_benchmark.AnalysisTests.test_run_continues_and_records_failing_policy -v
"$PY" -m unittest discover -s tests -p test_ablation_benchmark.py -v
"$PY" -m unittest discover -s tests -p test_research_notebook_gate.py -v
"$PY" -m unittest test_ablation_benchmark test_research_notebook_gate -v > "$A/final-native-targeted.log" 2>&1
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" -m unittest test_ablation_benchmark.AnalysisTests.test_run_continues_and_records_failing_policy -v > "$A/final-masked-strict.log" 2>&1
git diff --check
git diff --exit-code HEAD -- docs/results docs/DECISIONS.md scientific_experiment_selection .github/workflows requirements
git diff --exit-code 9cefe63 2d51e53 -- scientific_experiment_selection .github/workflows requirements tests/test_ablation_benchmark.py
```

The original `gh run view` requests for the PR #51 failed attempts
returned empty log files. The REST job-log commands recovered all three
logs. Diagnostic regression tests were run first with the helper absent
and then with the completed patch. The final combined targeted run passed 24 tests and the masked strict
test still reported one failure. The final PR status query initially
requested the unsupported `baseRefOid` field. The corrected query
confirmed the pinned draft head, two passing checks and the failed
synthetic-logistic check. The git checks verified scoped changes and
unchanged protected paths. A byte-prefix comparison against HEAD
confirmed the notebook, handoff and run template have append-only edits.
For integration, `"$PY" -m unittest discover -s tests -v` passed all 210
tests in 29.803 s with the diagnostic regression. The tracked isolated
probe passed natively, preserved the single masked failure and produced
new trace-comparison stdout byte-identical to the original evidence.

## Local proposal and review gate

Changed files include `tests/test_ablation_benchmark.py`, the three
scripts under `scripts/ablation_reproducibility/`, this investigation report, `docs/RESEARCH_LAB_NOTEBOOK.md`, `docs/HANDOFF.md`,
`docs/NOTEBOOK_INDEX.md`, `docs/CURRENT_STATE.md` and
`docs/EXPERIMENT_TEMPLATE.md`. The test patch reports differing role
digests and the existing failed reproduction rows. It uses the original
Boolean predicate and preserves the original failure under AVX2. It is a
diagnostic improvement, so it leaves the environment portability issue
open. The synthetic archive, protocols, benchmark algorithms, comparator
and CI workflows were preserved.

For an environment repair, reviewers can consider an execution runner
with pinned interpreter, wheels and verified numerical behavior. Require
the archived control digests to match and record actual dispatch and
dependency provenance before using the runner for strict reproduction.
The local native path is a candidate based on this fixture. The name
AVX512_SKX alone does not establish compatibility with all pinned
references. Reviewers should require full exact regression verification
on the candidate environment within its own authorized scope.
Retry-until-green, rounding or tolerance in the role hashes, automatic
fallback and reference regeneration would undermine the existing evidence
or hide a mismatch. Keep the strict failure during review.

PR #54 remains at draft review. Entry 065 and Handoff 063 preserve
the local diagnosis and subsequent integration. Next owners are ChatGPT and the Researcher for technical and scientific
review of the causal evidence, diagnostics and remedy. Any integration,
workflow edits or real execution require separate researcher authorization.
