# Issue #55 — Candidate runtime for exact ablation reproduction

2026-12-05 (America/New_York). Owner Codex. Reviewers Researcher and ChatGPT.
Local assessment under the
[Issue #55 follow-up](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451221965).
The investigation and strict diagnostic were integrated for draft review
in `ffe9291bb82af7596fb009b3d505747c1c4268a1`. This assessment and proposed
preflight have their own local Entry 066. CI configuration changes require
a subsequent decision.

## Compatibility assessment

Using native CPU dispatch on the evaluated runtime, two independent Python
processes matched every archived synthetic input fingerprint and produced
byte-identical JSON reports. With the same environment and NumPy's feature
disable mask selecting AVX2, no role fingerprint matched. The existing
strict checkpoint test passed natively. Under AVX2 it still reported the
three digest differences for control seed 101, with all 13 checkpoints
matched in each of the five original policies. Its diagnostic fixture test
also passed natively.

| Local configuration | Source hashes matched | Acquisition | Evaluator | All roles matched | Preflight exit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Native float64 `exp` reports AVX512_SKX, first process | 95/95 | 95/95 | 95/95 | 95/95 scenarios | 0 |
| Same runtime, second independent native process | 95/95 | 95/95 | 95/95 | 95/95 scenarios | 0 |
| Float64 `exp` reports AVX2 under feature disable mask | 0/95 | 0/95 | 0/95 | 0/95 scenarios | 1 |

The preflight verifies the frozen generator SHA-256 and the two archive
file SHA-256 values through the existing reference loader. It verifies that
the archived scenario keys equal the Cartesian product of the 19 frozen
regimes and seeds 101–105. For each scenario it reconstructs source,
acquisition and evaluator groups and compares each exact serialized group
hash using the existing fingerprint function. It makes no fits and records
all expected and observed hashes. It read the 6,175 archived checkpoint
records through the existing loader for file verification. Only the
existing control scenario ran a checkpoint reproduction test in the runtime
assessment. The assessment establishes input compatibility for all 95
scenarios on one observed host, with no new policy or benchmark evidence
for the other 94.

## Observed runtime and provenance

- Ubuntu 26.04.1 LTS, kernel 7.0.0-29-generic, glibc 2.43, x86-64,
  AMD Ryzen 9 9950X, family 26, model 68, stepping 0. CPython 3.12.14
  (Clang 22.1.3), executable SHA-256
  `f7c6210eb40fadcd3c2889dddd24a15fc2c9f926aec5a03bf9da66e12d581526`.
- A fresh virtual environment was created with uv 0.13.4 using the
  existing CPython binary. Exact versions installed from wheels:
  NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2, joblib 1.5.2,
  threadpoolctl 3.6.0. Compiled package tags were
  `cp312-cp312-manylinux_2_17_x86_64` and
  `cp312-cp312-manylinux2014_x86_64`. The preflight output records
  installed wheel metadata and the SHA-256 of installed `.so` files.
  The NumPy `_multiarray_umath` binary digest was
  `e6241082eaab01d0f68b2b661522ecb9d5d2160915104df8b112cc161dfa18b4`.
- The NumPy feature map and available `exp` targets are recorded in full.
  Native NumPy reported AVX2, FMA3, AVX512F, AVX512BW, AVX512CD, AVX512DQ,
  AVX512VL and AVX512_SKX enabled, among other features. Under the mask,
  AVX512F and AVX512_SKX reported false and the actual float64 target was
  AVX2. The scalar probe with input `-0x1.4e5e0a72f0539p+2` returned
  `0x1.60c9871cc961dp-8` natively and `0x1.60c9871cc961ep-8` masked.
  The digest preflight is the criterion. NumPy's private dispatch
  metadata and a scalar witness are supplemental observations.
- Both paths reported one thread each for NumPy OpenBLAS 0.3.29,
  SciPy OpenBLAS 0.3.28 (pthreads, SkylakeX) and libgomp. Hash seed 0,
  OpenBLAS/OMP/MKL/BLIS threads capped at 1, OMP/MKL dynamic disabled,
  OpenBLAS architecture override unset. Native NumPy had no feature mask.
  The negative control only disabled features and used the supported
  `NPY_DISABLE_CPU_FEATURES` setting. No CPU features were forced.
  [NumPy 2.2 runtime dispatch documentation](https://numpy.org/doc/2.2/reference/simd/build-options.html#runtime-dispatch)
- [PR #54](https://github.com/batuzunoglu/scientific-experiment-selection/pull/54)
  remained a draft with reporting, research-notebook and synthetic-logistic
  checks successful on the investigation commit. Hosted
  [synthetic-logistic run 47606921939](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47606921939/attempts/1)
  passed on attempt 1, with 210 tests exercised and two skips. It used
  Ubuntu 26.04 image 20261129.15.1, CPython 3.12.16, and the same five package
  version pins. No hosted dispatch or 95-scenario preflight was recorded.
  The successful hosted job gives another single-fixture outcome. It
  neither establishes reproducible hosted hardware nor identifies the
  dispatch on historical failed jobs.

## Exact commands and outcomes

Run from the local assessment worktree with the uncommitted prototype.
Set `BASE_PY` to the verified local CPython 3.12.14 interpreter. Use a
new directory for each assessment. The first preflight invocation before
adding the prototype failed because the script did not exist. That
expected negative probe is preserved with the original attempts.
Environment values below are the ones used for the fresh venv and both
dispatch controls. Execute the final masked commands independently and
expect exit 1 from each. They ran here as diagnostic controls.

```bash
R="$(mktemp -d)"
BASE_PY=/absolute/path/to/verified/python3.12
uv venv --offline --no-cache --python "$BASE_PY" "$R/venv"
uv pip install --no-cache --only-binary :all: --python "$R/venv/bin/python" -r requirements/logistic.txt
PY="$R/venv/bin/python"
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:tests PYTHONHASHSEED=0
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
export OMP_DYNAMIC=FALSE MKL_DYNAMIC=FALSE
unset NPY_DISABLE_CPU_FEATURES OPENBLAS_CORETYPE

"$PY" scripts/ablation_reproducibility/preflight.py > "$R/native-preflight.json"
"$PY" scripts/ablation_reproducibility/preflight.py > "$R/native-preflight-repeat.json"
cmp "$R/native-preflight.json" "$R/native-preflight-repeat.json"
"$PY" -m unittest \
  test_ablation_benchmark.AnalysisTests.test_run_continues_and_records_failing_policy \
  test_ablation_benchmark.AnalysisTests.test_reproduction_diagnostic_distinguishes_role_digests_from_checkpoint_fields -v

NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" scripts/ablation_reproducibility/preflight.py > "$R/avx2-preflight.json"
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" -m unittest \
  test_ablation_benchmark.AnalysisTests.test_run_continues_and_records_failing_policy -v
```

The package install succeeded on the first attempt. Both native targeted
tests passed. The AVX2 preflight had no stderr and exited 1 on the 285
reported comparisons. The strict negative test exited 1 with the original
failure. Parsed diagnostics showed the three exact differing role digest
pairs and 65/65 unchanged checkpoint comparisons. All local run reports
and output files are retained with checksums. A GitHub CLI metadata attempt
hit a network connection error in the sandbox and succeeded with the
approved network path. No hosted workflow rerun was requested.

## Local proposal and review choices

The evaluated native configuration is eligible as a reference-matching
candidate. Provision and verify a controlled runner with the observed
OS/kernel and CPU runtime, exact CPython artifact and approved SHA-256
wheel pins for all five packages. Preserve the single-thread numerical
settings and record versions, wheel hashes, actual dispatch, and preflight
report for each job. The prototype records interpreter and installed
binary digests. Artifact-level runner and wheel pinning is a proposal
for the integration phase.

Place the generation-only preflight immediately before the existing
strict synthetic suite in the same provisioned runtime. Preserve the
strict test as a required check and retain its diagnostics even if the
preflight reports a mismatch. Make either failure fail the job. Publish
the JSON of synthetic digests and runtime metadata for diagnosis. A CPU
label, OS image name or package versions alone provide insufficient
compatibility evidence. GitHub's standard x64 runner specifications
describe architecture and available resources without guaranteeing a
particular SIMD dispatch. No verified equivalent hosted runner was
provisioned during this assessment.
[GitHub-hosted runner specifications](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#supported-runners-and-hardware-resources)

If a verified runner is unavailable, a versioned digest-verified
canonical synthetic input artifact is a review alternative. It would
preserve exact inputs for checkpoint reproduction on other machines while
adding separate provenance and distribution obligations. A separately
reviewed generator portability check could characterize other CPU paths
independently of strict reproduction. Either change to fixture or
generator strategy requires the Researcher's explicit approval. No
automatic fallback, tolerance, reference rewrite, skip or retry is
proposed. The historical results and workflows are unchanged.

Local changes are the prototype `scripts/ablation_reproducibility/preflight.py`,
this assessment and the notebook, handoff, run template, current state
and notebook index. Approval is pending for any further integration.
No Stage B execution, data access, broad benchmark rerun or policy change.

## Bounded hosted validation integration

[Issue #55 comment 7451368026](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451368026)
authorized publication of Entry 066 and the preflight to existing draft
PR #54 from verified head `ffe9291`, with one hosted validation attempt.
The prior evidence above is the local candidate assessment. The new
workflow pins the `ubuntu-26.04` runner label and exact CPython 3.12.16,
the interpreter logged on the preceding hosted job. GitHub can revise the
image behind that label. CPU model, SIMD availability, image build and
system libraries remain observed runtime properties. The existing exact
five dependency version pins remain in force and are installed from
binary wheels. The step logs installed binary identities. It does not
pin complete wheel-file hashes or an immutable image build.

The job runs `python -m scripts.ablation_reproducibility.preflight` after
the dependency check and before the existing strict suite. Both execute
in the same job with hash seed 0, a one-thread cap for OpenBLAS, OpenMP,
MKL and BLIS, and dynamic thread control disabled for OpenMP and MKL.
The hosted job sets no SIMD mask or OpenBLAS architecture override.
The preflight writes JSON to the job log, including all expected and
observed role digests and the exact match totals per role. The command
exits 1 for a mismatch. The job then fails before the strict suite.
The strict suite and the existing fixed budget-curve step retain their
original commands and pass criteria.

The hosted CPU model is recorded with `lscpu`. NumPy's documented
`numpy.lib.introspect.opt_func_info(func_name="^exp$", signature="float64")`
reports the active `dd` target when available. That is measured runtime
metadata, and an absent value is recorded as unobserved. The feature
map, binary digests and computed scalar witness supplement the exact
preflight. The scalar witness is a computed observation and is not
used to infer dispatch. A documented runner label or package version
does not assert hardware availability. [NumPy dispatched function inspection](https://numpy.org/doc/2.2/reference/simd/build-options.html#tracking-dispatched-functions)

For local integration verification, reuse the one-thread settings and
isolated interpreter above. Run the CLI in the same way as hosted CI.

```bash
"$PY" -m scripts.ablation_reproducibility.preflight > "$R/integration-native.json"
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" -m scripts.ablation_reproducibility.preflight > "$R/integration-avx2.json"
"$PY" -m unittest discover -s tests -v
NPY_DISABLE_CPU_FEATURES=AVX512_SKX,AVX512F "$PY" -m unittest \
  test_ablation_benchmark.AnalysisTests.test_run_continues_and_records_failing_policy -v
```

The integration report contract initially rejected the prototype because
it omitted dispatch provenance and role totals. The integrated command
met the contract on both paths. The native run reported AVX512_SKX and
95/95 per role. The masked run reported AVX2 and 0/95 per role with exit
1. The standalone strict AVX2 control retained the original assertion
failure with three different digests and 65 matching checkpoints.
Pre-push YAML parsing also caught the colon-terminated binary-only pip
argument in a plain YAML scalar. The block scalar correction passed
parsing and the workflow checks confirmed the strict suite and fixed
budget-curve steps were unchanged. The local full suite on CPython 3.12.14 exercised 210 tests in 28.644 s,
with zero failures and two existing optional plotting skips. No hosted
validation was used for these local checks.

The single run is the normal pull-request synchronization run from the
new commit. Its status, exact digest outcomes and log provenance are
recorded after execution in Issue #55 and a separate append-only local
follow-up to preserve the tested remote head. No second hosted attempt is
authorized. A mismatch would leave the check failed and prompt review of
a verified runner or a separately authorized canonical input artifact.

## Hosted result — attempt 1 at bee4e61

[Hosted run 47607809173, attempt 1](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47607809173/attempts/1)
was the one pull-request run authorized by the final brief. The run
metadata records head `bee4e61cb5529396dfafa49fe856323fb1c8c849`,
event `pull_request`, one attempt and success. The preflight report
matched **285/285 archived role hashes** across **95/95 scenarios**:
source 95/95, acquisition 95/95, and evaluator 95/95. The retained
JSON records no digest differences. Its expected digest map and
generator/archive SHA-256 values agree with the local archived-reference
run. The existing strict test and its diagnostic regression passed.
The unchanged suite ran 210 tests in 72.456 s, with two optional
plotting skips and zero failures. The fixed B-arm smoke check also
passed, and the separate reporting and research-notebook checks passed.

The runtime was Ubuntu 26.04 image `20261129.15.1`, x86-64 Linux Azure
kernel 7.0.0-1020, glibc 2.43, Intel Xeon Platinum 8573C, family 6,
model 207, stepping 2. CPython 3.12.16 was built with GCC 15.2.0.
Its executable SHA-256 was
`b41931ede07c48874a96d435155f3c1691cc5bf6e0d1104370c28ad8eb3f8532`.
The hashed NumPy core extension matched the local candidate
`e6241082eaab01d0f68b2b661522ecb9d5d2160915104df8b112cc161dfa18b4`.
NumPy 2.2.6 directly reported AVX512_SKX for float64 `exp` via
`numpy.lib.introspect.opt_func_info`. This was measured by the
runtime API. Enabled features included AVX2, AVX512F, AVX512BW,
AVX512CD, AVX512DQ, AVX512VL and AVX512_SKX. The scalar witness returned
`0x1.60c9871cc961dp-8`. Dependency and thread settings matched the
workflow pins. The logged OpenBLAS 0.3.29 and 0.3.28 and libgomp pools each
reported one thread. CPU and numerical library architecture reports
remain distinct observations.

The completed job log was retained through
`gh run view 47607809173 --repo batuzunoglu/scientific-experiment-selection --attempt 1 --log`.
Run API metadata fixed the checked head and attempt number. The sandboxed
metadata request initially failed with a network connection error.
The approved network path succeeded. The extracted JSON was decoded
from that log and checked row by row for 285 unique keys, reference
digest equality, individual observed/expected equality and correct
role totals. Exact file identities:

| Evidence | SHA-256 |
| --- | --- |
| Full hosted synthetic-logistic log | `944f69662861d641769157c26fba083767f6d6cf54b8a7b2f8ae220dc76a1bb4` |
| Exact preflight JSON extracted from the log | `e58dde9ba1bbda3c987e1d938fa7e222d2253385777602fdaabbe37f2b907d93` |

This certifies input compatibility on the observed hosted runner and
the result of the existing tests there. It does not certify every
future runner behind the release label, the dispatch of historical
failed runners, or exact checkpoint reproduction for all 95 scenarios.
The original historical evidence and results remain intact. This
observed-result follow-up is local and the public-safe evidence is
reported in Issue #55 so draft PR #54 stays at the verified head with
no additional CI attempt. The Researcher and ChatGPT own the review.

## Issue #56 evidence recovery and merged status

2026-12-06. The preceding hosted-result section is preserved verbatim
from the prior session's original write. It records its prior local
review state. The [Researcher's merge handoff](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451519952)
and [review 6208374027](https://github.com/batuzunoglu/scientific-experiment-selection/pull/54#pullrequestreview-6208374027)
establish the accepted software scope at merged main
`86e922577d42314841d937effef46a77700d84a3`. The historical result
remains one hosted observation. No Actions execution was triggered
for recovery.

The previous temporary checkout was absent. The run-level and job-level
`gh run view --log` retrievals of run 47607809173 and job 145950326036
both returned empty files. The successful read-only fallback was:

```bash
gh api repos/batuzunoglu/scientific-experiment-selection/actions/jobs/145950326036/logs > hosted-job-api.log
git show 86e922577d42314841d937effef46a77700d84a3:docs/results/multi_scenario/summary.json
```

The downloaded job API log is 529,506 bytes, 7,797 lines, with SHA-256
`630e88cb53d6dc2dedd3e1a450ee16bde95494129132ffdcb95fecf204cf8ecd`.
It is a distinct format from the old CLI-decorated full log whose
original checksum is recorded above. Those formatted bytes were
not recovered. The verification script stripped timestamp prefixes
from the job API log, decoded the preflight object, preserved its
original JSON text and final newline, and compared the expected and
actual `(regime, seed, role)` maps against the pinned archive summary.
The first local extraction command had a Python syntax error and the
corrected extractor completed. All 285 digest pairs matched. The
extracted JSON SHA-256 is exactly
`e58dde9ba1bbda3c987e1d938fa7e222d2253385777602fdaabbe37f2b907d93`,
as in the original handoff. The recovered log verifies the reported
dispatch, 210 tests, two skips and zero failures. The recovery log,
extracted JSON, exact local verification script and hashes are retained
in the local evidence directory outside the diff. No benchmark or
preflight was rerun.
