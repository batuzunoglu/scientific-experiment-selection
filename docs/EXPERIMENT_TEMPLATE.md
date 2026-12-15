# Experiment and Computational Run Template

- Run ID and timestamp:
- Research question and hypothesis:
- Performed by / equipment:
- Real laboratory observation OR retrospective replay OR synthetic simulation? (choose one):
- Data source filenames, checksums and batch metadata:
- Plate, replicate, blank, standard, QC information:
- Protocol, experimental concentrations and units:
- Action candidate set and budget/cost:
- Git commit / locked software environment / hardware:
- Exact command and config / seed:
- Training/validation/test partition and leakage prevention:
- Observed outputs, metrics, uncertainty and figures:
- Interpretation, limitations and alternative explanations:
- Paper-ready observation and evidence link:
- Next action:

## Run record — phase-a-provisional-2026-11-08

- Question: can provisional evidence be represented reproducibly while testing the
  approved label-independent A–D functions without asserting verified chemistry?
- Kind: observed file/metadata audit plus artificial synthetic unit tests; no physical
  experiment, calibrated simulation, training or evaluation.
- Code base: HEAD `9f9089f7832aedaadc877a2bfb8e86af90a4ead9` plus uncommitted local
  Phase A modules; Python 3.12.14, standard library, deterministic/no random seed.
- Exact commands, source/output SHA-256 values and numerical configuration:
  [PHASE_A_REVIEW.md](PHASE_A_REVIEW.md). Output directory must be fresh.
- Outputs: local ignored `data/private/phase-a-2026-11-08-final/` candidate JSON/CSV
  and summary. Three files byte-identical to the final `/tmp` rerun. 72/53/18
  candidate counts; all 288 physical-label flags false; 32 software tests passed.
- Split/leakage: no folds or models; Exp5 historically exposed, Exp8 locked; no
  experimental A–D outputs or feature statistics computed. Technical grouping is a
  condition proxy, with preparation independence unknown.
- Limitation: consistency and numerical tests do not validate physical preparation,
  historical labels or predictive performance. Next: scientific review only.

## Run record — phase-a-exp3-exp5-smoke-2026-11-08

- Authority: Issue #5 comment 6727098915 plus explicit researcher instruction.
- Kind: observed numerical validation on historical measured Exp3/5 spectra;
  no new measurements, simulations, supervised fitting or label validation.
- Exact commands/config/source hashes: appended `PHASE_A_REVIEW.md` smoke section.
- Python 3.12.14, unchanged phase-a-v1 methods/epsilon 1e-12, no randomness.
- A/B/C/D successes: Exp3 96 each; Exp5 72 each. Failures 0. Empty Exp5 columns 24.
- Diagnostics: no signed cancellation or negative band values; normalized-area
  errors <=2.22044605e-16. Both artifacts byte-identical on repeat, input hashes
  unchanged. Exp8 excluded from run entirely.
- Artifacts: `data/private/phase-a-smoke-exp3-exp5-2026-11-08/` (ignored, local only).
- Next: scientific review; no method-policy changes or scientific sign-off inferred.

## Run record — synthetic-adaptive-selection-v1-2026-12-01

- **Question.** Can a model-aware policy choose the next condition using only
  source and already acquired data, and do its fixed-evaluator scores differ
  from Random or Coverage at matched proxy budgets?
- **Authority and provenance.** Researcher-approved Issue #39 implementation,
  executed by Codex on `feature/adaptive-selector-v1` from base `a99cf5f`.
  The unchanged `make_synthetic_scenario()` fabricates Gaussian-like spectra
  with no data reads. SHA-256 of the UTF-8 serialized scenario (dataclass
  fields, sorted JSON keys, compact separators) is
  `6430cdb5c9ccb8a0b136c1dae10fc968b3a4da600ce6a9d7f5fad048ddf7a777`.
  Run kind is synthetic simulation.
- **Data roles and costs.** 18 source, 12 target acquisition, and 6 held-out
  target groups (one positive and five negative). Technical replicates stay
  with each preparation. Budget 0–12, one proxy unit per acquisition.
- **Configuration.** Raw/Full A, 176 channels at 350–700 nm in 2 nm steps,
  group-weighted StandardScaler plus L2 Logistic Regression (`C=1`, `lbfgs`,
  `max_iter=5000`, `tol=1e-4`, `random_state=0`, intercept, no class
  balancing, cold starts). Random seeds 7, 11, 19. Coverage and Adaptive V1
  are deterministic. Python 3.12.14, NumPy 2.2.6, SciPy 1.15.3,
  scikit-learn 1.7.2, joblib 1.5.2, threadpoolctl 3.6.0, Matplotlib 3.10.7.
  Exact dependencies are in `requirements/logistic.txt` and
  `requirements/figures.txt`.
- **Runnable record.** From the repository root with the pinned dependencies
  installed in `.venv`:

  ```bash
  MPLCONFIGDIR=/tmp/nes-v1-matplotlib PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m scientific_experiment_selection.adaptive_benchmark --plot docs/figures/adaptive_v1/performance-versus-budget.png > docs/results/adaptive-v1-synthetic.json
  MPLCONFIGDIR=/tmp/nes-v1-tests-matplotlib PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v
  ```

- **Output.** [JSON](results/adaptive-v1-synthetic.json) records all condition
  IDs in acquisition order, cumulative cost, budget-wise metrics and fit
  traces without spectral arrays. [Figure](figures/adaptive_v1/performance-versus-budget.png)
  shows balanced accuracy, TFA sensitivity and specificity on a 0–1 scale.
  All 65 checkpoints returned 1.000 on all three metrics. The discrete mean
  balanced accuracy over budgets 0–12 was 1.000 for each trajectory. All 65
  fits converged (16–25 solver iterations). The adaptive strategy acquired
  TFA_5 and TFA_20 in its first two actions.
- **Interpretation and next action.** The unchanged fixture is an integration
  test with a ceiling at budget zero. It provides no discriminating evidence
  about which acquisitions would improve performance in another fixture or
  laboratory batch. See Notebook Entries 041–042 for the mathematics and
  limitations. Researcher and ChatGPT review the draft PR.

## Run record — multi-scenario synthetic benchmark (Issue #41, 2026-12-01)

- **Authority and owner.** [Issue #41](https://github.com/batuzunoglu/scientific-experiment-selection/issues/41) and D-023, implemented by Codex under the researcher's bounded implementation and publication authorization. Reviewers are the Researcher and ChatGPT.
- **Question and kind.** Budget efficiency under predeclared batch shifts using simulated spectra and independent target preparations. Read Notebook Entries [045](RESEARCH_LAB_NOTEBOOK.md#entry-045--2026-12-01--issue-41-implementation-and-pre-evaluation-freeze) and [046](RESEARCH_LAB_NOTEBOOK.md#entry-046--2026-12-01--issue-41-full-synthetic-benchmark-and-interpretation) for equations, assumptions, counterfactual diagnostics, conclusions and limitations.
- **Base, environment and provenance.** Base `2e332851f933aefcc7849ee4579b6104f0a2c58a`, Python 3.12.14 on Linux x86_64 and exact pins in `requirements/logistic.txt` and `requirements/figures.txt`. Canonical protocol SHA-256 `9fff7601c57b57497809505b25e233380f492af58dc9e101c2ef63ea760956fe`. Generator source SHA-256 `895e2d0fe9a6f2819a232e7e766e4077c297896c9329ae1d05087eae54edc858`. The summary records the acquisition, source and evaluation preparation fingerprints for each scenario. No field or laboratory measurements are inputs.
- **Split and policy information.** 18 source, 12 candidate and 36 evaluator preparations, with three technical wells per preparation. Acquisition and evaluator roles use distinct draws and identifiers and a common target transformation. The fixed engine reveals only purchased preparation outcomes and evaluates on a copy of the current training model. Random seeds 7/11/19, Coverage and Adaptive V1 share the same unit-cost schedule and curves at budgets 0–12.
- **Files.** `scientific_experiment_selection/multi_scenario_generator.py` generates fabricated inputs. `multi_scenario_benchmark.py` runs the complete matrix and writes the four files under `docs/results/multi_scenario/`. `multi_scenario_plots.py` generates five display files under `docs/figures/multi_scenario/`, including the 19-page individual curves PDF. `tests/test_multi_scenario_benchmark.py` checks the generator, policy integrity and published tables. Documentation changes are in README, HANDOFF, this run record and the append-only notebook.
- **Observed outputs.** 95 scenarios, 475 complete trajectories, 6,175 converged fits and 2,470 paired rows. Zero execution failures. Four regimes had positive full-budget mean paired BA differences and 15 tied. The strong combined regime exposed near-chance results and an early specificity collapse. See [Notebook Entry 046](RESEARCH_LAB_NOTEBOOK.md#entry-046--2026-12-01--issue-41-full-synthetic-benchmark-and-interpretation).
- **Tests.** The full suite passed 160 tests on the pinned environment. The new tests cover the complete regime matrix and signed magnitudes, independent keyed streams, scalar equation equivalence, unit-cost schedules, mutation-based information isolation, paired statistics, injected failure handling, CSV integrity and preservation of the historical V1 JSON checksum.
- **Review gate.** Scientific review in the draft PR. The reported estimates are synthetic within-target-batch development evidence under five paired seeds.

Exact commands from the repository root:

```bash
uv sync --locked
uv pip install --python .venv/bin/python -r requirements/logistic.txt -r requirements/figures.txt
.venv/bin/python -m scientific_experiment_selection.multi_scenario_benchmark --protocol > /tmp/nes-41-protocol.json
.venv/bin/python -m scientific_experiment_selection.multi_scenario_benchmark --output-dir docs/results/multi_scenario
MPLCONFIGDIR=/tmp/nes-41-mpl .venv/bin/python -m scientific_experiment_selection.multi_scenario_plots \
  --results docs/results/multi_scenario --output-dir docs/figures/multi_scenario
MPLCONFIGDIR=/tmp/nes-41-mpl .venv/bin/python -m unittest discover -s tests -v
```

Numerical artifact SHA-256 values:

| File under `docs/results/multi_scenario/` | SHA-256 |
| --- | --- |
| `checkpoints.csv` | `aea24b1876f8282562adb4306d3737aeba954f21cbd5b872816c6523dc8de710` |
| `paired_differences.csv` | `feba7883a82915a0f371c5bbe259c593ba938cb31f579aa9448163ae99acb83d` |
| `summary.json` | `39eb2c4ef670b4e01ad57ca6d226e5ebb5f5d87eeee226c91a05e2fe2e3ba2ea` |
| `trajectories.csv` | `65714b2b502890ccbd10e0e247a3c436014bac2f5ee4aaab4317b8e5910cf49e` |

A second complete run and figure render reproduced all four numerical files and all five figures byte for byte on this environment. Both figure overviews and all 19 pages of the individual curves PDF were rendered for visual inspection.

```bash
.venv/bin/python -m scientific_experiment_selection.multi_scenario_benchmark --output-dir /tmp/nes-41-reproduction/results
MPLCONFIGDIR=/tmp/nes-41-mpl .venv/bin/python -m scientific_experiment_selection.multi_scenario_plots \
  --results /tmp/nes-41-reproduction/results --output-dir /tmp/nes-41-reproduction/figures
diff -qr docs/results/multi_scenario /tmp/nes-41-reproduction/results
diff -qr docs/figures/multi_scenario /tmp/nes-41-reproduction/figures
```

## Run record — Adaptive V1 ablation (Issue #45, 2026-12-02)

- **Authority and gate.** Codex owns the bounded implementation and synthetic execution approved in D-025 and [Issue #45](https://github.com/batuzunoglu/scientific-experiment-selection/issues/45#issuecomment-7367942558). Scientific review belongs to the Researcher and ChatGPT at the draft PR.
- **Question and data kind.** Explore what contributes to V1's synthetic budget efficiency by comparing nominal positive priority, frozen source difficulty, current LR with zero shift and full V1. The spectra are generated. The grid was previously exposed in Issue #41. See Notebook Entries [049](RESEARCH_LAB_NOTEBOOK.md#entry-049--2026-12-02--proposed-mechanism-focused-ablation-of-adaptive-v1), [051](RESEARCH_LAB_NOTEBOOK.md#entry-051--2026-12-02--issue-45-pre-evaluation-implementation-and-reporting-freeze) and [052](RESEARCH_LAB_NOTEBOOK.md#entry-052--2026-12-02--issue-45-full-ablation-results-and-review-handoff).
- **Freeze and environment.** Implementation base `f927a38`; protocol and initial implementation committed before the full matrix in `e91decc`. Canonical protocol SHA-256 `e25f09dae0c7bd40170cd5816636158408bcd1945780f632c187bc138f62afe2`. Python 3.12.14 on Linux x86_64, with the exact optional pins below. The protocol and summary contain the original generator settings, dependency versions, and historical file fingerprints. Source, acquisition and evaluator preparation fingerprints are recorded per scenario.
- **Files.** `scientific_experiment_selection/adaptive_ablation.py` implements the selection rules. `ablation_benchmark.py` runs the matrix and writes exports. `ablation_plots.py` renders the vector figures from the summary JSON. `tests/test_adaptive_ablation.py` and `tests/test_ablation_benchmark.py` cover selectors, training information isolation, reports, failure handling and archived evidence. README, CURRENT_STATE, NOTEBOOK_INDEX, DECISIONS, HANDOFF, this run record and the append-only notebook document authority, methods and evidence.

Commands from the repository root:

```bash
uv sync --locked
uv pip install --python .venv/bin/python -r requirements/logistic.txt -r requirements/figures.txt
.venv/bin/python -m scientific_experiment_selection.ablation_benchmark --protocol > /tmp/nes-45-protocol.json
cmp docs/results/adaptive_ablation/protocol.json /tmp/nes-45-protocol.json
.venv/bin/python -m scientific_experiment_selection.ablation_benchmark --output-dir docs/results/adaptive_ablation
MPLCONFIGDIR=/tmp/nes-45-mpl .venv/bin/python -m scientific_experiment_selection.ablation_plots \
  --results docs/results/adaptive_ablation --output-dir docs/figures/adaptive_ablation
MPLCONFIGDIR=/tmp/nes-45-mpl .venv/bin/python -m unittest discover -s tests -v
python3 -m unittest discover -s tests -v
GITHUB_BASE_SHA=f927a38 python3 scripts/check_research_notebook.py
```

**Numerical exports** in [`docs/results/adaptive_ablation`](results/adaptive_ablation/).

| File | Grain and fields |
| --- | --- |
| `protocol.json` | Pre-run settings and fixed hashes |
| `summary.json` | Role fingerprints and transforms, execution counts, policy means and paired mean/sample SD/valid \(n\) by regime and over the grid. BA win/tie/loss arrays use that order. |
| `trajectories.csv` | One row per planned trajectory, including fitted/scored counts, failures and all three early/full window means |
| `checkpoints.csv` | One row per planned checkpoint, including acquisition ID/cost, cumulative TFA, all three metrics, convergence and ceiling/zero-rate flags |
| `paired_differences.csv` | One row per scenario, contrast and budget, with all three signed differences and both cumulative TFA counts |
| `paired_windows.csv` | One row per scenario and contrast, with early/full signed means, order status and first differing acquisition budget |
| `reproduction.csv` | One row per historical trajectory, with matching checkpoint counts, role check, and discrepancy fields if present |

The Random aggregate is the mean of all three complete Random orders within a scenario. Difference columns follow the listed left-minus-right direction. Blank unavailable outcomes are accompanied by status fields. An identical complete ordered pair has a blank first divergence field. An aggregate Random comparison has `random_mean` as its order status. A failed constituent leaves all paired scores undefined. Under the unchanged selection runner, exceptions preserve the successful fit count but return no partial score curve.

The [figures](figures/adaptive_ablation/) use means across valid scenario seeds. The paired figure displays BA window differences in percentage points with sample SD. The regime PDF displays BA, sensitivity, specificity and TFA counts through budget 12 on one page per regime. Overlapping curves reflect equal displayed values.

```bash
.venv/bin/python -m scientific_experiment_selection.ablation_benchmark --output-dir /tmp/nes-45-reproduction-final/results
MPLCONFIGDIR=/tmp/nes-45-mpl .venv/bin/python -m scientific_experiment_selection.ablation_plots \
  --results /tmp/nes-45-reproduction-final/results --output-dir /tmp/nes-45-reproduction-final/figures
for f in summary.json checkpoints.csv trajectories.csv paired_differences.csv paired_windows.csv reproduction.csv; do
  cmp "docs/results/adaptive_ablation/$f" "/tmp/nes-45-reproduction-final/results/$f" || exit 1
done
diff -qr docs/figures/adaptive_ablation /tmp/nes-45-reproduction-final/figures
```

**Observed verification.** The pinned suite passed 175 tests. The base suite passed the 137 available tests and skipped 38 optional-ML tests. Two runs with the final summary tally matched byte for byte for all generated numerical files and both PDF figures. Poppler rendered the single contrast page and all 19 regime pages for visual inspection. See Entry 052 for the corrected initial summary tally and the correction to the historical always-ceiling prose count.

```bash
mkdir -p /tmp/nes-45-pdf-qa
pdftoppm -r 105 -png docs/figures/adaptive_ablation/primary-paired-contrasts.pdf /tmp/nes-45-pdf-qa/contrasts
pdftoppm -r 82 -png docs/figures/adaptive_ablation/metrics-and-tfa-by-regime.pdf /tmp/nes-45-pdf-qa/regime
```

| Artifact | SHA-256 |
| --- | --- |
| [checkpoints.csv](results/adaptive_ablation/checkpoints.csv) | `d5bbe271f98e089a09ec2263435f51d3e085980d5eb0eebb2b9d603ada8f7fe7` |
| [paired_differences.csv](results/adaptive_ablation/paired_differences.csv) | `69984eb91e04398a8d8d109f594bdcdb16b9db61adb6f0642d3d4df269ee43b0` |
| [paired_windows.csv](results/adaptive_ablation/paired_windows.csv) | `0a913e6f6e6f3c52db80d79065b261845f725fcc41e87c5b0d37a058cbcc2d37` |
| [protocol.json](results/adaptive_ablation/protocol.json) | `8774b9b775e18701521c209a46b62436b6288665f7381de655ef5a95d25cce4d` |
| [reproduction.csv](results/adaptive_ablation/reproduction.csv) | `957487a2ede39c9427f7451e5c48db39f666278037f0bfcf075f017eccaa9ba5` |
| [summary.json](results/adaptive_ablation/summary.json) | `c62870e050e9d17ec1a6f9dfb8700d3d609096bb589e2eb30527bf12fee267ae` |
| [trajectories.csv](results/adaptive_ablation/trajectories.csv) | `eaff94055ba9d17c053dc762aba1b91dd72c8f4051732f68221773a003020b03` |
| [metrics-and-tfa-by-regime.pdf](figures/adaptive_ablation/metrics-and-tfa-by-regime.pdf) | `3cb11e7c6400cabf31e196a015fa6b4ba904706eaf7c6ff42ddd6d2704064889` |
| [primary-paired-contrasts.pdf](figures/adaptive_ablation/primary-paired-contrasts.pdf) | `81767a4d05484a5e1dabacf2839ce9703775b71bbdcdc183654d5975e4f105d2` |

## Run record — Stage A dataset feasibility audit (Issue #50, 2026-12-03)

- **Question and kind.** Observed retrospective metadata and source consistency
  audit for the two single-PFAS tasks, both mixture tasks and blank-informed
  selection. No laboratory measurements, spectral QC, simulation or modeling.
- **Authority and software.** D-026, Issue #50 and Entry 055 with bounded
  execution authorization. Codex on `analysis/dataset-feasibility-audit` from
  `b36ec0d`. Python 3.13.13, standard library, deterministic without a seed.
- **Sources and procedure.** Registered private master sheets Exp3–Exp7 and
  commit `55a4119` October reconciliation metadata. Parse only allowlisted
  metadata, compare 96 coordinates per plate, and summarize by source category,
  condition, QC flag and historical role. Optional SHA-256 of allowlisted master
  records is local only. The [report](DATASET_FEASIBILITY_AUDIT.md#sources-and-reproducibility)
  has the exact command and source references.
- **Observed outputs and checks.** 480 locations and 396 recorded populated
  records. Zero condition/presence discrepancies. Byte-identical aggregate
  rerun and redacted wrong-format failure. Notebook gate tests 15/15. Full
  results, scope, missing metadata and assumptions in
  [Entry 056](RESEARCH_LAB_NOTEBOOK.md#entry-056--2026-12-03--stage-a-dataset-feasibility-audit).
- **Review.** Preserve existing exclusions and preparation group proxies,
  Exp6 external-test and Exp7 development roles. Exp8 locked. Review feasibility
  judgments and approve any raw-spectrum QC scope separately.

## Run record — Stage A follow-up (Issue #50, 2026-12-05)

- **Question and kind.** Observed documentary comparison of the original Exp7
  plan and historical mixture representation, QC recipe lineage and exact
  proposed spectrum QC scope. Software tests use fabricated fixtures only.
- **Authority and software.** Issue #50 comment 7400958885, D-026–029, PR #51
  review 6182558464, base `b99ee4b`. Python 3.13.13, standard library,
  deterministic without a seed.
- **Sources and commands.** Controlled archive index `5032168` and continuity
  handoff `883064f8`, October scoped metadata at `55a4119`, archived Exp7
  plan and reconstructed Exp5 metadata with matching archived checksums.
  [Exact runnable commands](DATASET_FEASIBILITY_AUDIT.md#follow-up-reproduction)
  use local path variables and verify frozen membership. Recorded raw reference
  digests were compared between metadata sources. No raw file was hashed.
- **Observed outputs.** 72 aligned mixture positions, 231 matching positives,
  201 plan zeros where historical components are missing. None of the 201
  were execution-verified. Thirty-two single-PFAS and eleven All6 controls.
  Two byte-identical reruns and 15 targeted fixture plus 15 notebook workflow tests.
- **Proposed scope and gate.** 205 records, with zero of twelve sample pair
  contrasts supported by matched reagent blanks. Keep private layer and exact
  manifest local. [Entry 060](RESEARCH_LAB_NOTEBOOK.md#entry-060--2026-12-05--stage-a-follow-up)
  records negative results and unresolved evidence. ChatGPT and Researcher
  review before separate commit/push or Stage B approval.

## Run record — Issue #53 Stage B preparation (2026-12-05)

- **Question and evidence kind.** Verify the proposed execution guard and frozen
  descriptive diagnostics using fabricated software fixtures. No observed
  laboratory result, new simulation or fitting.
- **Authority and base.** Issue #53, D-030 and PR #51 review 6200948884.
  Codex on local `feature/stage-b-qc-guard` from `9cefe63`.
  Python 3.13.13, standard library and deterministic fixtures without seeds.
- **Commands and scope.** The [implementation record](STAGE_B_QC_GUARD.md#verification-commands)
  gives the targeted fixture, audit, reconciliation and notebook commands.
  Fixtures exercise fabricated 205-record metadata and deliberately faulty
  approvals, provenance, workbooks, paths and selected cells. Test metrics
  use constant or linear fabricated arrays.
- **Observed.** Twenty-five Stage B fixture, six audit parser, three reconciliation
  and fifteen notebook workflow tests passed. See Entry 063 for
  the initial missing implementation and the two failed checks exposed and
  fixed during boundary testing. Historical ablation CI failed then passed
  on rerun. No current benchmark recurrence was tested.
- **Gate.** No actual archive or metadata access, real proof, new label or
  exclusion, or change to role/split. Technical/scientific reviewer decisions
  and real access approval remain pending. Exp8 remains locked.

## Run record — Issue #55 ablation reproducibility (2026-12-05)

- **Question and data kind.** Software reproduction of a recurring exact
  comparison failure using the existing synthetic control and pinned,
  checksum-verified Issue #41 reference. There are no measured results.
- **Authority and revisions.** Issue #55, D-025 and D-030. Codex on local
  `investigation/ablation-reproducibility` from PR #54 head `2d51e53`;
  comparison on a detached tree at merged main `9cefe63`.
- **Commands and provenance.** [Investigation record](ABLATION_REPRODUCIBILITY_INVESTIGATION.md#exact-reproduction-commands)
  preserves the complete attempt log and controlled comparisons. Control,
  seed 101, original policy seeds 7/11/19, budgets 0–12. Local Python
  3.12.14, NumPy 2.2.6 and the remaining pinned ML package versions.
- **Observed.** All 65 checkpoint fields matched under both dispatch
  paths. Three synthetic input role fingerprints changed under AVX2.
  Counterfactual `exp` output exchange reversed the fingerprint result
  in both directions. The exact assertion failure occurs on both
  revisions and with or without test fault injection. Full suite at
  the original PR head ran 209 tests under each path, with zero failures
  natively and one masked. Archived PR #51 CI failed twice and passed on
  attempt three. Actual dispatch for that run and PR #54 is unobserved.
- **Gate.** [Entry 065](RESEARCH_LAB_NOTEBOOK.md#entry-065--2026-12-05--issue-55-ablation-reproducibility-investigation)
  records the test-only diagnostic and its authorized inclusion in draft
  PR #54. ChatGPT and the Researcher review the separate local runner
  assessment before any CI integration.
  Preserve historical bytes and exact comparison. No real execution approval.

## Run record — Issue #55 candidate reproducibility runtime (2026-12-05)

- **Question and evidence kind.** Exact input reproduction for the 95
  existing synthetic Issue #41 scenarios. Generation only for the grid.
  Existing strict `control`/101 checkpoint test as downstream control.
- **Authority and provenance.** Issue #55 comment 7451221965, D-025,
  D-030 and diagnostic integration `ffe9291` on draft PR #54. Frozen
  archived file and generator SHA-256 verified. Seeds 101–105.
- **Runnable record.** [Runtime assessment and exact commands](ABLATION_RUNTIME_ASSESSMENT.md#exact-commands-and-outcomes)
  identify the fresh environment, exact software versions, installed
  binaries, numerical settings and two NumPy float64 `exp` dispatch paths.
- **Observed.** Native AVX512_SKX matched all 285 hashes in two independent
  processes and passed both targeted tests. AVX2 failed the preflight with
  all 285 mismatches and failed the unchanged target assertion with no
  checkpoint field mismatch. Hosted checks passed on the investigation
  commit, without full-grid preflight or recorded dispatch.
- **Gate.** Local notebook Entry 066 and prototype only. Review the exact
  runner proposal and remaining hosted uncertainty before CI integration.
  Keep earlier results, same comparison rules, and separate approval
  boundaries for fixture changes and real research execution.

The final Issue #55 brief authorizes publication of this record and one
hosted verification under the
[bounded workflow integration](ABLATION_RUNTIME_ASSESSMENT.md#bounded-hosted-validation-integration).
The original strict suite remains downstream of the exact preflight.
Keep the tested PR head and record the observed hosted runtime, per-role
matches and test outcome at review.

## Run record — Issue #55 bounded hosted verification (2026-12-05)

- **Question and evidence kind.** Check exact synthetic input compatibility
  on the actual hosted runner and observe the existing strict suite.
- **Authority.** Issue #55 comment 7451368026. One attempt under draft PR
  #54 head `bee4e61`. Entry 066 and prior investigation are preserved.
- **Commands and evidence.** [Hosted result and log provenance](ABLATION_RUNTIME_ASSESSMENT.md#hosted-result--attempt-1-at-bee4e61).
  Fixed archived seeds 101–105 and three role hashes per scenario.
- **Observed.** Run 47607809173 attempt 1 matched all 285 hashes with
  NumPy float64 `exp` reporting AVX512_SKX. The strict suite ran 210 tests
  with zero failures and two optional plotting skips. All checks passed.
- **Gate.** Review local Entry 067 and Issue #55 handoff. The single
  runner's success does not guarantee future hardware availability.
  The tested PR remains draft and no additional CI run was triggered.

## Run record — Issue #58 bounded Stage B QC and review continuity (2026-12-07)

- **Evidence kind and provenance.** One completed measured descriptive
  QC run by Antigravity, followed by conditional private archival
  approval. Public guard/diagnostics `39d88cc`. Exact metadata and
  measured results remain in the controlled private archive.
- **Authority.** D-032 and the
  [procedural approval](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7470665917)
  retained the exact approved scope and the validated read and
  descriptive algorithms. The historical signature mechanism remains
  preserved. No real signature was used.
- **Commands and evidence.** Archived environment and fixture/plot
  commands are recorded privately. The exact measured invocation
  transcript was unavailable. Codex verified the existing archive
  checksum manifest and read existing aggregate fields to prepare an
  append-only caption/provenance erratum. No measured rerun, model
  fitting or figure generation took place during this review.
- **Status.** [Entry 070](RESEARCH_LAB_NOTEBOOK.md#entry-070--2026-12-07--stage-b-preparation-procedural-authorization-and-private-archival-completion)
  records the scope, evidence limits and figure requirements. Public
  results disclosure and the proposed next experiment are separate
  decisions.


## Run record — Exp3 coequal measured baselines (Issue #21, 2026-12-08)

- **Data and run.** One registered Exp3 workbook, 70 provisional wells,
  18 nominal shared-solution conditions, two existing primary exclusions.
  The controlled archive contains the exact run arguments, verified input
  hashes, fold and fit provenance, runtime versions and artifact checksums.
  Fitted code frozen at `8eb0303ac8c78d15a8b1ece84a05b9cfe5273f03`.
- **Design.** Four fixed representations and 18 LOGO folds per arm/task.
  Logistic Regression identity uses all 17 other conditions. Known-identity
  Ridge uses the other two levels for that species. Train-only weighted
  scaling and condition-equal scores in both tasks. Fold-local mean reference
  for concentration. Logistic and process hash seeds were 0.
- **Commands and outcome.** Entry 074 and the results report give the public
  measured command shape and runnable aggregate-only reporting command.
  72 Logistic Regression and 72 Ridge fits completed. Independent fold and
  score verification passed without refitting. All 223 tests passed on local
  retry. Results are measured, with fabricated fixtures used for testing.
  [Methods, commands and aggregate results](EXP3_COEQUAL_BASELINE_RESULTS.md)
- **Status.** Observed within-Exp3 results at draft PR #59 scientific review.
  Identity is descriptive and known-identity concentration exploratory.

## Run record — Issue #5 bounded Exp3/Exp5 transfer diagnostic (2026-12-10)

- **Authority and design.** Phase 1 under D-037, [private Issue #5](https://github.com/batuzunoglu/cears-research-data/issues/5). Exp3 and Exp5 retained nominal condition means only. Fixed two-direction Raw/Area nearest prototypes at matched levels; known-identity ratio OLS and Area PLS1 versus source mean. Source-only scaling. No new wet lab, simulation or model search.
- **Runnable record.** Private runner and protocol frozen at 605f4748f43768a3a877a0732a788a799f2c512e. [Pinned private package](https://github.com/batuzunoglu/cears-research-data/tree/813ea1673298428c613eef3d73d012eb2ff04300/phase1/issue-5-batch-transfer-2026-12-10) includes exact commands, versions, input/output digests, nine CSVs, two JSONs, full predictions, focused tests and PNG/PDF figures. The literal paths and input records remain private.
- **Outcome and review.** All 24 calibration fits completed, 33 focused tests passed as reported by Codex. Coordinator independently recomputed headline metrics and checked frozen runner identity; no refit, full test rerun or independent input rehash. Ratio and PLS beat source mean in both directions, matched-level identity remains limited. Preliminary Exp8 metadata count documented; no Exp8 spectra/outcomes used according to runner and execution record.
- **Gate.** Private PR #8 merged as archive evidence, D-038 and Entries 081–082 document canonical continuation. Prospective acquisition feasibility is a proposal, not an approved run. This documentation update itself executed no scientific model or experiment.

## Run record — Issue #9 one-reference calibration replay (2026-12-12)

- **Authority and scope.** [Approved private Issue #9 assignment](https://github.com/batuzunoglu/cears-research-data/issues/9#issuecomment-7665372267), D-039 and Entries 083–086. Replay the saved Exp3→Exp5 Ratio OLS predictions only, using the historical 12 candidate/six evaluator group definitions. No new fit or measurements.
- **Design and provenance.** Use a fixed budget-zero baseline. In each budget-one action reveal one nominal reference and saved prediction, adding its nominal-minus-predicted offset only to the same species. The exact uniform and higher-available-level distributions use the same evaluator. Report group-equal MAE, mean per-action RMSE, pooled RMSE, signed bias, all paired changes and MAE win/tie/loss. The deterministic enumeration needs no seed. Frozen private protocol and script at `4696c0743c0910961494c2d5b6ad8a08ec109702`. [Pinned archive with executable commands, versions and hashes](https://github.com/batuzunoglu/cears-research-data/tree/26db7645b3c48efd2d8a1e941464db01f68f7763/phase1/issue-9-reference-replay-2026-12-12).
- **Observed and checked.** One invocation produced the common six-group baseline and all 12 action outcomes with no execution failure. Seven fabricated tests, saved-output arithmetic/CSV parity audit, package checksums, and PDF renders and labels passed. Both distributions improved mean error with several adverse outcomes. Higher-level selection had higher expected MAE and RMSE than uniform. Historically exposed Exp5 and uncertain preparation independence constrain interpretation. Exact numbers, plots and prediction records remain in the archive.
- **Gate.** [Private draft PR #10](https://github.com/batuzunoglu/cears-research-data/pull/10) and this canonical draft await Researcher and ChatGPT review. No additional run or scientific decision. The prospective plate remains deferred.
- **Publication recovery.** Entry 087 records the authorized Git/CLI continuation after the interrupted canonical publication. Verification reused the existing run record and private draft pin. There was no additional execution.
- **Review and archival integration.** Entry 089 records the independent review of saved predictions and metrics, unchanged frozen implementation and explicit limitations. Private PR #10 merged at `ee52c67d61397a38b48656a9ac4f72a7e3c1abe7`; canonical review and prior checks passed at `84ea8ddaca135f8c138b8f83085f3e7d197f1a99`. No refit or additional replay; no new execution authorization. Close Issue #9 only after canonical integration and successful current-head checks.

## Run record — Issue #11 sequential reference replay (2026-12-12)

- **Authority and evidence.** [Approved Issue #11](https://github.com/batuzunoglu/cears-research-data/issues/11#issuecomment-7665974603), D-040 and Entries 090–092. One saved-output run of the pinned Exp3→Exp5 Ratio OLS estimates with the historical candidate/evaluator role split. Archived Issue #9 outputs checked budgets zero and one.
- **Design.** Exact subset probability propagation for uniform, balanced coverage, higher-level coverage and residual-priority after six acquisitions. An acquired species' mean residual offsets its original frozen prediction. Evaluate the same six groups at budgets 0–12 with group-equal MAE, expected and pooled RMSE, bias, probability of worsening, transition effects and coverage. Compare windows 1–11, 1–6 and 7–11. No seed.
- **Commands and verification.** Frozen private implementation at `f1a98d34a2b3d714355263600775313542236fd7`. The [pinned restricted package](https://github.com/batuzunoglu/cears-research-data/tree/391b764cf8536d35145eeb5ac81ba6f38d4fb560/phase2/issue-11-sequential-replay-2026-12-12) has exact commands, versions, provenance, complete JSON/CSV and PNG/PDF figures. Ten fabricated tests passed before execution, twelve after the header repair. The final results verifier and figure checks passed. The initially missing CSV headers were repaired byte-preservingly with no further replay. No new fit or physical experiment.
- **Outcome and gate.** Both first-pass coverage policies that share a rule agree through six acquisitions. Residual-priority had lower late-window MAE than balanced coverage on the historical evaluator, and all policies had adverse states or transitions. Review [private draft PR #12](https://github.com/batuzunoglu/cears-research-data/pull/12) and the canonical draft before any separate simulator or validation scope. No new decision recorded.

- **Review and archival integration.** Entry 093 records independent subset-score, policy-state, transition and budget-summary checks, the verified header-only runner difference and review limits. Private PR #12 merged at `d891701519075b83c3cda111ad42ceee585032fb`; canonical review and prior hosted checks passed at `be29b7743cdb100d700bd28837fbdfd665cd5971`. Close Issue #11 only after canonical integration and current-head checks. No refit, replay, simulation or new execution approval.

## Run record — Synthetic calibration benchmark (Issue #13)

- **Scope and provenance.** One simulated Phase 2 known-identity concentration run under the [researcher assignment](https://github.com/batuzunoglu/cears-research-data/issues/13), with [equations, role scheme and exact analysis](SYNTHETIC_CALIBRATION_BENCHMARK.md). Review state recorded in Entries 094–096 and D-041. No measured inputs or new physical measurements. One proxy unit per preparation.
- **Run identifiers.** Canonical freeze `1ce4d4e0e7a93d4607a6d3a361fa5aabf45ddcd4`, archive freeze `e693f67a391daf0ca7275f2081621e6c841660a1`, and [pinned results package](https://github.com/batuzunoglu/cears-research-data/tree/2795cb08d871bb8411d339f638a70823f3efb708/phase2/issue-13-synthetic-calibration). [Protocol](results/synthetic_calibration/protocol.json) SHA-256 `51fcd9a2d3a78d7c869d0e73ea2e76be04234cfcb3bd065c8b9c49a440e14138` and [freeze manifest](results/synthetic_calibration/freeze.json) SHA-256 `01ff2f2b03b7a573d915374470d264364bc37be4360a236c5c33e8ebef82d6d2`. Python 3.12.14, NumPy 2.2.6 and Matplotlib 3.10.7 on Linux x86_64. Plot audit with Poppler 26.01.0. Seeds 5001–5020, order streams 7/11/19, generator namespace 20261214.
- **Files changed.** New implementation in `scientific_experiment_selection/synthetic_calibration.py`, `calibration_benchmark.py`, `calibration_audit.py` and `calibration_plots.py` under the same package. New fixture coverage in `tests/test_synthetic_calibration.py`. Frozen protocol and manifest are under `docs/results/synthetic_calibration/`. The methods, append-only notebook, decision register, experiment record, handoff, current-state snapshot, notebook index and README capture the canonical continuation. Historical code, protocols and figures were preserved.
- **Observed.** 2,880 trajectories, 34,560 actions and 37,440 checkpoints complete, zero failures. Primary MAE over 1–11 was lower on average for goal-oriented Bayesian design than the three predeclared alternatives. Adverse outcomes included acquisition harm under no systematic shift and severe predictive undercoverage with high noise. Exact tables, audit of complete outputs, five figure pairs and package hashes are in the pinned evidence above. No follow-up experiment, redesign or method adoption.

Run from the repository root with the pinned dependencies. The two test commands passed before the freeze (12 and 235 tests). The benchmark command was executed once into a fresh private evidence directory. Set `package` to the absolute path to the private archive package. The audit and plotting read saved output without running any policy. Figure reproduction uses the package's documented layout patch applied to a disposable plotting copy.

```bash
python -m unittest discover -s tests -p test_synthetic_calibration.py -v
python -m unittest discover -s tests -v
python -m scientific_experiment_selection.calibration_benchmark --protocol
python -m scientific_experiment_selection.calibration_benchmark \
  --freeze docs/results/synthetic_calibration/freeze.json --output-dir "$package/evidence"
python -m scientific_experiment_selection.calibration_audit --results "$package/evidence"
MPLCONFIGDIR=/tmp/cears-issue-13-mpl python -m scientific_experiment_selection.calibration_plots \
  --results "$package/evidence" --output-dir "$package/figures"
```

The test interpreter was the existing pinned project venv. The archived evidence includes the actual run argv, platform, elapsed time and output hashes. The evaluator consists of independent synthetic preparation draws under a shared batch function. The fixed likelihood is misspecified in some regimes. Costs and simulation magnitudes have no measured physical calibration. Researcher and ChatGPT review before disclosure or merge.

**Issue #13 review / reproduction erratum (2026-12-14).** Issue #14 reports independent saved-output checks and fabricated tests, not a benchmark rerun. Coordinator did not rerun tests or render figures. To reproduce the final figure layout, run the following on a disposable copy of the frozen plotting source before the plotting command above (do not alter the frozen source or rerun the benchmark):

```bash
git apply --unidiff-zero "$package/reporting/legend-layout.patch"
```

See Entries 097–098 and [independent review](https://github.com/batuzunoglu/cears-research-data/tree/80df91fa0fb7efb01e3f1b226f0b228c3aa6b6c1/literature/issue-13-methods-review). No new experiment executed; archive merges verified. Pooled plots must retain regime-specific no-shift, nonlinear and high-noise caveats.

Canonical integration (2026-12-15): Entry 099 records public-safe disclosure authorization and final checks gate. No new benchmark execution; prior frozen artifacts retained.
