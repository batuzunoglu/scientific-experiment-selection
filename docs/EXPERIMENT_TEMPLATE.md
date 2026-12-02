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
