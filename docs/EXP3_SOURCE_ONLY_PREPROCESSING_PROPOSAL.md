# Exp3 source-only comparison of fixed spectral representations

**Status correction (2026-12-08): DEFERRED / NOT APPROVED / NOT RUN.** Historical proposal below preserved. D-034 and Entry 072 explain why it is not the next task. No fitting authority.

**Proposed for Researcher and ChatGPT review, 2026-12-07.** Codex prepared
this protocol under [Issue #58](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7503044157).
Separate approval is required for the exact input manifest, measured data
access, implementation and fitting. No model or new measured result is
part of this proposal.

## Scientific question

For the fixed binary TFA versus other-PFAS benchmark, do two predefined
Full-spectrum representations change held-out Exp3 condition
discrimination relative to Raw/Full under the same weighted Logistic
Regression? The private Stage B report used raw RMS to describe
repeatability and nominal shifts and recorded spectral area and
long-wavelength mean as separate scale diagnostics. Those diagnostics
motivate candidate representations without demonstrating predictive
benefit, a chemically inert tail, or batch equivalence. Prior Stage A
documentary evidence did not establish matched reagent blanks for the
acquisition contrast. This proposal contains no matched-blank arm or
blank matching claim. See [Stage A feasibility](DATASET_FEASIBILITY_AUDIT.md#proposed-stage-b-spectrum-qc-for-separate-approval)
and [Stage B archive status](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7470991240).

| Arm | Fixed operation on each 176-channel spectrum | Scientific rationale and risk |
| --- | --- | --- |
| Raw/Full (A, reference) | Use the recorded intensities at 350–700 nm, 2 nm spacing. | Preserves absolute absorbance and shape. Retains any additive backgrounds or amplitude variation. |
| Long-wavelength offset / Full | With channels indexed from zero, subtract `mean(x[150:176])` from every channel. The 26-point window is 650–700 nm inclusive. Retain signed values. | Tests a constant-offset hypothesis. It may also subtract analyte or matrix signal. The tail mean comes from the same spectrum, without an external reference, labels or pooled spectra. |
| Area/Full (C) | Divide all 176 intensities by the historical signed trapezoidal area on the inclusive 380–580 nm window. Existing `area_factor` uses the fixed 2 nm spacing and requires a finite factor greater than `1e-12` in recorded AU·nm. | Tests dependence on absolute amplitude while retaining the broad shape. It can discard concentration or class information and amplify noise. The normalization denominator differs from the 350–700 nm descriptive QC area. |

The long-wavelength arm is a new proposal for this binary comparison.
The area definition comes from [D-012](DECISIONS.md#d-012--2026-11-08-approved-four-arm-spectral-representation-comparison)
and `scientific_experiment_selection/spectral.py`. Raw/Full and the
learner follow the pinned binary benchmark. Keep the two alternatives
separate. The set excludes combined corrections, smoothing, feature
selection, Compact8, sample clipping, learned blank references, new
windows and parameter or decision-threshold searches.

## Exact proposed source data and evaluation

- **Candidate inputs.** One registered Exp3 workbook only, with a newly
  approved private purpose-specific manifest and existing exact digest and
  worksheet/header/grid binding. Limit selected numeric values to the
  wavelength column and the 70 eligible single-analyte wells from 18
  reported shared-solution condition groups, as recorded in the
  [Exp3 LOGO plan](PHASE_B_LOGO_PLAN.md#3-deterministic-18-fold-logo-allocation).
  Exclude the two previously excluded physical wells under D-016. Keep
  the historical claims, QC flags and group assignment unchanged. D-020
  permits provisional label use under its stated limits and does not
  verify chemistry. Confirm the manifest, group dependency, allowed
  workbook byte/hash/XML access and selected decoding before fitting.
  The QC approval for a different purpose cannot be reused as ML approval.
- **Excluded data.** No blank, mixture, QC-control or excluded well as
  a predictor or training observation. Exp5, including its fixed
  evaluator and acquisition data, Exp6 and Exp8 are outside the
  comparison. Do not reuse historical evaluator outputs for selecting
  a preprocessing arm. Exp3 source predictions remain development
  evidence from one historical batch.
- **Split.** Use D-017/D-019's deterministic 18-fold leave-one-group-out
  plan, one nominal PFAS × concentration shared-solution group held
  out, the other 17 used for training. Run all three arms on identical
  groups, ordering, wells and labels. No technical aliquot crosses a
  fold boundary. Chemical identities and independence between distinct
  condition preparations or stocks remain limited by the historical
  record. If credible metadata reveal a shared-preparation dependency
  spanning fold boundaries, stop for split review.
- **Learner.** Binary label 1 for nominal TFA, 0 for the five nominal
  other PFAS. For fold training size `N_train` and group size `n_g`,
  each training well in group `g` receives weight
  `N_train / (17 * n_g)`. Fit the weighted StandardScaler and classifier
  on training rows only. Apply fixed row-local representations at
  prediction and reuse that fold's fitted scaler. Reuse the numerical
  configuration from `logistic.py` and `_logistic_core.py`: L2,
  `C=1`, `lbfgs`, `class_weight=None`, intercept, `tol=1e-4`,
  `max_iter=5000`, `random_state=0`, one numerical thread, the
  pinned `requirements/logistic.txt` environment, and unmodified
  `LogisticRegression.predict`. No threshold calibration or
  hyperparameter search. A future authorized measured entry point
  must preserve this numerical core and the data boundary without
  repurposing the synthetic adapter or retrospective Exp5 loader.
- **Metrics.** Pool out-of-fold predictions once per arm. Average
  technical-well correctness within each held-out condition, then
  average across the three TFA groups for sensitivity and the 15
  other-PFAS groups for specificity. Their mean is balanced accuracy.
  Report the paired alternative-minus-Raw deltas for all three metrics,
  and paired condition correctness differences and a condition-weighted
  confusion summary. Each condition contributes one unit across its
  wells in the confusion summary. A single-class holdout fold has no
  standalone binary balanced accuracy. Fold fits overlap and technical
  wells are dependent. Report descriptive paired differences, without
  treating wells or folds as independent to construct a confidence
  interval or a test of superiority.

## Review criteria and stop conditions

Freeze the three arms, manifest, fold mapping, estimator and reporting
rules before scores are seen. The planned comparison has 54 fits
(18 per arm) if all checks pass. Stop before fitting on a digest or
membership discrepancy, ambiguous provisional label or role requiring
adjudication, missing or nonfinite Raw channel, wrong grid, group
leakage, or missing training class. Do not expand candidate data to
repair a failure. If a derived arm has an invalid denominator or
nonfinite transform, preserve the valid Raw and other arm records.
Report the affected arm as incomplete and its expected versus observed
group/well coverage. Do not drop failed groups to publish a winning
matched subset. A nonconvergent fit fails that planned arm without
retuning. No replacement choice is made from incomplete arms. Complete
arms can present improvement, null results and trade-offs for review.
Even a favorable source-only difference does not select preprocessing
automatically or establish independent-batch performance.

## Prospective evaluation and relevance to selection

Under a separate laboratory protocol and approval, collect at least
two new evaluation batches with the same six nominal species by
three concentration conditions in each. The proposed initial design
has one independently documented preparation per condition per batch,
with a common prespecified technical replication count. Use new,
documented preparation/stock lineages, randomized plate positions and
recorded reagent lot, timing, day and instrument provenance. Review the
replication plan and feasible sample size before collection. The
initial design would permit preparation- and batch-level reporting,
with too few batches for precise estimation of between-batch variation.
Freeze Raw and any one review-approved candidate, classifier and
scoring rules before unblinding. Fit only on the separately authorized
development preparations and never use these evaluation preparations
for tuning or adaptation. Report each batch as well as pooled
preparation-aware summaries. Do not borrow the historical Exp5
evaluator, Exp6, or Exp8 for this route.

The comparison would establish a fixed source observation/learner
baseline and characterize failure modes relevant to the first adaptive
acquisition. A later experiment-selection comparison should allocate
separate prospective target acquisition and evaluation preparations.
Select whole preparations, reveal measured outcomes only after
acquisition, and use matched budgets and a sealed evaluator across
comparators. Cross-batch benefit, policy ranking and rewards require
their own reviewed protocols. The [charter](PROJECT_CHARTER.md) and
D-008 retain six-class identity and concentration goals, traditional
baselines, numerical RL, prompt-only, tool-using and RL-trained SLM
agents, hybrid comparisons, prospective validation and publication.
This binary comparison is a bounded development step.

## Publication evidence plan

Preserve private predictions, folds, fit/disposition records, inputs and
versions. Derive privacy-reviewed aggregate CSV/JSON and reproducible
plotting code. Plan a paired condition-level difference panel with
expected and valid counts, and an arm-level balanced accuracy,
sensitivity and specificity panel showing condition denominators and
failure status. If prospective evaluation is authorized, add a
batch/preparation-level panel for the frozen arms. Use vector PDF and
high-resolution PNG, English captions, units and explicit denominators.
Distinguish within-run descriptive spread from uncertainty, and retain
null, adverse and incomplete outcomes. Nature is an aspirational venue.
No measured figure or new data are authorized by this proposal.
