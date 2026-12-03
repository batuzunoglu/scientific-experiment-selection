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
