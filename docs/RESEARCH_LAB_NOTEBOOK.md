# Research Lab Notebook

**Purpose:** Chronological, append-only record of how we reason about, choose, implement, test and revise scientific methods. This notebook is the research narrative. Use [DECISIONS.md](DECISIONS.md) for brief durable decisions, [HANDOFF.md](HANDOFF.md) for operational session state, and [EXPERIMENT_TEMPLATE.md](EXPERIMENT_TEMPLATE.md) for individual reproducible physical/computational runs.

**Every future research session:** Read the latest entry before work; record date, question, evidence, alternative choices, decision status, rationale, risks, actions actually performed, exact result artifacts, and next step. Explicitly label **researcher-approved**, **working proposal**, **observed**, **historical**, **simulated**, or **not run**. Do not turn a proposed method into a tested/approved method. Record negative results and changes to prior decisions rather than rewriting them.

**Public-repository rule:** Document technical rationale without uploading original experimental spectra or nonpublic source workbooks. Any public data release requires a separate review.

---

## Entry 001 — 2026-11-08 | Distinguishing new models from independent tests

**Question.** If we retrain a model from scratch, can Exp5 become a completely untouched test batch, despite prior Exp3/Exp5 modeling?

**Evidence.** Past Ce–ARS development records (`Preprocessing_Worklog.md` and `CeARS_Feature_Strategy_Model_Development_Guide.md`, historical local/Library records not yet versioned here) explicitly compare preprocessing, wavelength/feature choices and model performance across Exp3 and Exp5. The repo's [Issue #3](https://github.com/batuzunoglu/scientific-experiment-selection/issues/3) and [reconciliation report](DATASET_RECONCILIATION_REVIEW.md) establish source-file matches but not definitive physical label validity. Background references: [Dwork et al., Science 2015, DOI 10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375); [Avoiding common machine learning pitfalls, Patterns 2024, DOI 10.1016/j.patter.2024.101046](https://doi.org/10.1016/j.patter.2024.101046).

**Explanation.** New model weights do not erase earlier researcher-level model-selection feedback. Even if Exp5 is omitted from the new model's fitting, previous Exp5 results may already have influenced choices of pipeline/algorithm. This is *historical exposure and adaptive test reuse*, distinct from direct train/test feature leakage.

**Current working safeguards, subject to split sign-off:**
- Exp3: model development / training candidates.
- Exp5: **previously exposed** batch-transfer / development evaluation; do not market as a pristine independent final test. It is still valuable for explicit cross-batch analysis.
- Exp8: intended **locked** 10-ppm final independent batch evaluation, *provided historical exposure is checked*. Do not open Exp8 outcomes for preprocessing/model/reward decisions; its limited concentration coverage must be disclosed.
- Prefer newly prepared independent batches for later prospective and RL/agent generalization validation. If existing held-out outcomes are viewed, report the resulting exposure and preserve a new future lockbox.

**Status:** Methodological safeguard documented and explained; final split approval remains pending. No labels or actual data partitions changed. No model trained.

## Entry 002 — 2026-11-08 | Two supervised tasks from the beginning

**Researcher-approved decision:** Model **PFAS identity** and **PFAS concentration** as **two distinct, coequal analytical tasks from the start**. Do not describe concentration as merely an optional future extension.

| Task | Proposed target | Evaluation focus |
| --- | --- | --- |
| Individual PFAS identity | six-class label: TFA, PFPA, PFBA, PFHxA, PFOA, PFNA | grouped balanced accuracy, macro-F1, confusion matrices, transfer to another batch |
| Individual PFAS concentration | measured target concentration (ppm); initial method may be conditional on known identity | grouped MAE/RMSE, error by PFAS, concentration and batch, unseen-concentration tests |

**Reason:** Amplitude may encode concentration, whereas normalized shape may distinguish compound identity. A preprocessing choice that improves one task could harm the other. Testing both guards against overclaiming a universal optimum.

**Important qualification:** The first concentration model is a *known-identity / oracle-identity* calibration benchmark, not an end-to-end device that knows the correct analyte. Later, compare a cascaded pipeline using **predicted identity** and propagate identification errors. No concentration, PFAS identity, condition code, batch ID or well ID may enter as a predictive input unless the explicitly defined deployment scenario would genuinely supply it; these values are targets/metadata otherwise.

**Status:** Researcher-approved high-level task choice. Exact algorithms, calibration design, candidate wells and final splits are not yet selected. No model fit.

## Entry 003 — 2026-11-08 | Preprocessing and feature extraction: review before coding

**Question.** Should UV–Vis preprocessing and engineered spectral features be mandatory?

**Rationale.** Each transform can suppress baseline/batch noise but can also remove PFAS identity or concentration information. A transformation that preserves chemical identity may destroy absolute intensity and distort concentration calibration. Historically, Raw, offset correction, Area, L2, SNV, PQN, derivatives and legacy Compact8 were explored; those exploratory comparisons do not establish a universal winner.

**Working comparison proposal — not yet approved as a fixed experiment matrix:**
- Always preserve original raw spectra and maintain a **Raw/full-spectrum reference**.
- Separately examine preprocessing effect while holding the feature set/model fixed; examine feature-extraction effect while holding the underlying representation/model fixed.
- Candidate initial transparent factorial comparison: Raw/full, Raw/Compact8, Area/full, Area/Compact8. Consider PQN separately as justified; record its training-only reference construction. Neither Area nor PQN is chosen as the winner.
- Baseline/blank subtraction, SNV, derivative and any engineered feature need explicit rationale, numerical safety checks, and task-specific validation before activation. Exp8 has no confirmed valid same-run Ce–ARS blank and must not be used to estimate blank correction.
- The historical Compact8 is a **baseline candidate**, not a mandatory representation; be careful with ratios near zero and with centroid/spread after mean-centered SNV (not physically valid under the original definitions).
- For any fold, fit scaling, supervised feature selection, PCA/PLS and PQN reference (if learned) from **training data only**; never use Exp8 or a nominal external test batch to choose a method. Preserve the unchanged raw spectrum and the versioned derivation of every feature.

**Status:** No preprocessing or feature-extraction scheme has been approved as the default. The researcher requested a methodological discussion before implementation. **Codex Issue #5 Phase A should prepare verified candidate well mappings and a method-comparison protocol first, not silently lock or run a preprocessing pipeline.** Existing issue instructions requiring immediate implementation are superseded by this note pending a review.

## Entry 004 — 2026-11-08 | Ongoing research-record convention

**Researcher-approved process:** Use this file like a dated laboratory notebook for every substantive research decision and experiment. Record the *why* as well as the *what*. Keep decisions separate from evidence, observed results separate from expectations, and negative results available for review. Prompt coding assistants to do the same in [AGENTS.md](../AGENTS.md).

**Change-management rule:** Any future decision that changes a prior model, preprocessing, holdout, reward or laboratory protocol gets a new entry referencing the superseded entry; no retrospective rewriting of the historical record. A change is not “approved” merely because code ran.

**This entry:** Documentation only. No new spectra, QC adjudication, model training or experimental measurement. No claims of new empirical results.

**Next single decision gate:** Agree on the first fair preprocessing × representation comparison and on how calibration/identity folds will be grouped. Then implement a read-only, evidence-aware dataset builder under [Issue #5](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5).

## Entry 005 — 2026-11-08 | Approved initial preprocessing × feature-extraction comparison

**Researcher approval:** The researcher explicitly approved the four-branch comparison after reviewing Area Normalization's mathematical meaning and the mixed historical results. This supersedes the *unapproved method matrix* status in Entry 003, **not** its warnings or the distinction between identity and concentration.

**Scientific question:** Does removing overall absorbance magnitude or compressing a 176-point spectrum into eight interpretable features help PFAS identity classification, and does either operation destroy information needed to predict PFAS concentration?

**Initial controlled 2 × 2 design:**

| Branch | Spectral preprocessing | Model input representation |
| --- | --- | --- |
| A — Raw / Full | No spectral preprocessing | 176 raw absorbances (350–700 nm) |
| B — Raw / Compact8 | No spectral preprocessing | Eight prespecified Compact8 features |
| C — Area / Full | Area normalization | 176 normalized absorbances (350–700 nm) |
| D — Area / Compact8 | Area normalization | Eight Compact8 features from normalized spectra |

**Area Normalization definition:** Compute the trapezoidal integral of the original spectrum over 380–580 nm and divide *every* original wavelength intensity (350–700 nm) by that same positive, nonzero factor. Validate finite signals and nonzero/nonpathological area; record failures rather than silently changing spectra. No blank subtraction or baseline correction is part of these four branches. This is per-well processing; no test-derived reference is fitted.

**Compact8 definitions, from the historical method:** point intensity at 420 and 518 nm, A420/A518 (guard denominator), spectral centroid and spread over 380–580 nm, integrated absolute first derivative over 380–580 nm, first derivative at 450 nm, and fitted slope over 440–480 nm. Use the historical Savitzky–Golay derivative convention: window 15 points, polynomial order 2, 2 nm grid, first derivative; specify boundary behavior and numerical integration conventions in implementation. Do not add or select extra features using Exp5/Exp8 results. Interpret normalized signals as normalized coordinates, not original absorbances.

**Two separate tasks for every branch:**
- Identity: six-class single-PFAS classification; initial reference model family **regularized logistic regression**; macro-F1 and balanced accuracy, confusion and per-class recall.
- Concentration: single-PFAS concentration regression in ppm; initial reference family **Ridge regression** conditional on *known analyte identity*. Report MAE/RMSE and by-PFAS/concentration errors. This conditional setting is an oracle identity benchmark; later evaluate cascading predicted identity into concentration.
- Exact hyperparameters, normalization of ML features, grouping/folds, model fit and evaluation must be reproducible; **fit any learned scaling/selection on training folds only**. Technical replicates do not constitute independent preparation batches. Historical Exp3/Exp5 exposure must be disclosed; Exp8 remains locked pending audit of past exposure.

**Why approved:** Holding the model family and sample assignments fixed within each task lets us compare (A vs B) extraction, (A vs C) normalization, and (B vs D) the effect of normalization on engineered features. The raw/full control is essential because intensity differences may encode both chemical identity and concentration. Earlier cross-batch spectral matching sometimes favored Area, while some Compact8/model-level analyses favored Raw; neither method has earned universal preference. See historical `Preprocessing_Worklog.md` and `CeARS_Feature_Strategy_Model_Development_Guide.md` for prior exploratory observations.

**Limitations and status:** This is an **approved experiment design, not an observed result**. No model was trained, no preprocessing run, no raw Excel written, no QC label or split altered by this documentation update. PQN/SNV/L2/blank correction are **outside this initial four-branch comparison**, though they may be considered later through a new logged decision. Only the *choice of comparison* is approved; exact well eligibility and grouping require audit and explicit review before model fitting.

**Notebook responsibility:** ChatGPT records researcher-approved research questions, alternatives, reasons and scope promptly from the discussion; Codex reads the notebook and appends exact implementation, scripts, parameters, runs, checks, results/negative outcomes and limitations. Neither actor may claim researcher approval for unapproved changes. Every update is reviewed with the researcher via a GitHub diff/PR.

**Next action:** Proceed with Issue #5 Phase A: build and verify a read-only spectral dataset contract and candidate well inclusion manifest, then implement the **four explicitly approved feature representations** with synthetic tests and scientific explanation, subject to source availability. Stop for review **before model training or a new data publication**.

## Entry 006 — 2026-11-08 | Make notebook updates enforceable during coding

**Researcher instruction and approval:** Consistent, structured research documentation is required throughout the project without repeated reminders. The researcher asks ChatGPT and Codex to take necessary action so later publication work can rely on the experiment narrative.

**Problem:** Written agent instructions alone are easy to overlook; a new code commit might introduce methodology or results without recording the rationale, executed commands, parameter values, provenance and failures. An assistant cannot guarantee automatic updates when nobody is running it.

**Decision / implementation:** Add a small Python `scripts/check_research_notebook.py` quality gate and a GitHub Actions `research-notebook` pull-request check. For research-code, analysis, experiment, modeling, tests, config and selected methodological-document changes, the same PR must append a new dated entry to this file. Historical notebook content must remain byte-for-byte intact. New lightweight synthetic unit tests exercise the checking logic. Update `AGENTS.md` so assistants log discussions and implementation at their respective steps; no direct research pushes to `main`.

**Why:** The code and the contemporaneous explanation of its purpose and limits should be reviewed as one versioned change. This creates a repeatable reminder whenever someone opens or updates a PR, while preserving earlier research decisions and failures.

**Limitations:** This is a workflow/process check, **not** an audit of whether a scientific entry is correct or sufficiently complete. It runs on PRs only while GitHub Actions is enabled; without a required branch-protection status check, a direct push could bypass it. It cannot recover unrecorded conversations or run on the user's Ubuntu machine without a local action. Notebook ownership: ChatGPT records the researcher's stated decisions and reasoning; Codex records exact observed implementation/tests/results, and both need researcher review.

**Current observations:** Workflow/checker/tests and this entry were authored in a new GitHub branch. No raw experiment files were loaded, no ML dataset was constructed, no models fitted, and no chemistry outputs produced. Test/workflow execution remains to be verified, and should not be marked passed unless observed.

**Next action:** Review/merge the process PR, then start Issue #5 Phase A with the approved Raw vs Area and Full vs Compact8 2×2 design, local evidence-aware well manifest, deterministic feature extraction, and synthetic unit tests. Stop before model fitting and before publishing raw spectra.

## Entry 007 — 2026-11-08 | Phase A preflight: raw hashes match; evidence stop

**Question.** Are the prerequisites in Issue #5's latest implementation comment
satisfied on this Ubuntu checkout?

**Authority/status.** Researcher requested Phase A only, no training, uploads,
commits or pushes. Read AGENTS.md, README, charter, decisions, handoff, Entries
001–006, full Issue #5 and all four comments, plus both reconciliation reports.
Comment 6726670028 explicitly requires stopping if independent chemistry evidence
is missing. The four-arm design stays approved; this is an observed preflight
discrepancy, not a new scientific decision or completed implementation.

**Evidence and actual runs.** Initial tree clean on main at
`9f9089f7832aedaadc877a2bfb8e86af90a4ead9`. Fresh SHA-256 calculations for Exp3,
Exp5 and Exp8 matched the tracked raw manifest; independent `sha256sum` agreed.
Fresh CSV inspection counted 96 Exp5 rows, all `reconstructed`. Recursive search
of the recovered-records root found neither `02_Exp5_Plate_Preparation.xlsx` nor
`05_Exp5_Final_Sample_Labels.xlsx`, both referenced in its DATA_SCHEMA.md.
Exact runnable checks, full hashes, paths and limitations are recorded in
[PHASE_A_PREFLIGHT_REVIEW.md](PHASE_A_PREFLIGHT_REVIEW.md).

**Alternatives and why.** Proceeding with provisional claims could support
software preparation, but would disregard the latest issue's explicit stop
condition. Stopped and documented the gap instead of treating inherited labels
as independent chemistry evidence. No labels, zeros, QC actions, splits or
representation definitions were changed. No additional methodological approval
is inferred.

**Implementation/testing status.** Documentation only: new preflight report and
append-only notebook/handoff/learning notes. No candidate manifest or A–D code
implemented, no synthetic tests added or run, no models fitted, no raw spectra
parsed/transformed/uploaded. Candidate counts 72/53/18 were not freshly verified.
No new observed or simulated laboratory result. No fetch/sync, new branch,
staging, commit or push performed. Local notes await review.

**Limitations / next decision.** Missing within the inspected directory does not
prove the source files do not exist elsewhere. Hash agreement establishes bytes,
not physical labels. Supply independent preparation evidence or clarify whether
provisional Phase A implementation may proceed despite that stop condition.
Exp5 exposure and Exp8 lock remain unchanged. Phase A remains incomplete.


## Entry 008 — 2026-11-08 | Provisional Phase A implementation after scientific review

**Question and review.** Can we prepare auditable software while independent Exp5
preparation evidence remains missing? Read the latest Issue #5 scientific review,
[comment 6726841885](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5#issuecomment-6726841885).
It distinguishes physical-label verification from label-independent preparation.
The researcher explicitly accepted limited provisional continuation in this session.
Entry 007 and its local preflight report are preserved, not rewritten or renumbered.

**Approval status.** Provisional manifest and the previously approved four
representations plus synthetic tests are authorized. Physical labels, sample
eligibility, evaluation folds and numerical implementation sign-off remain pending.
No authorization for ML fitting, chemistry adjudication, publication, commit or push.

**Alternatives and rationale.** Continuing the blanket stop would conflate missing
chemical validation with ability to test deterministic software. Promoting inherited
labels to truth would be unsupported. Implemented provisional claims with explicit
`physical_label_verified=false`, complete source evidence and unresolved warnings,
while making transformations independent of labels. Raw/full remains the required
control; neither normalization nor compression is designated a winner.

**Implementation.** Added `spectral.py`, `raw_spectra.py`, `dataset_contract.py` and
two test modules. Manifest covers all 288 coordinates, including excluded/empty
locations, source hash/cells, QC, original references, preparation/replicate claims,
proposed batch role, both future target tasks and lock status. No missing component
is imputed. Preparation status derives from source variants, not batch identity.
Actual preparation groups remain unknown; batch:condition is only a conservative
technical-group proxy, with no independence claim and no folds constructed.

A/C produce 176 values; B/D eight. Area uses the inclusive 380–580 trapezoid and
scales all original channels. Compact8 uses the approved points, ratio, moments,
derivative area/450 derivative and 440–480 slope. Implementation conventions:
discrete intensity-weighted centroid/spread; trapezoidal areas; fixed SG 15/poly2/
delta2/deriv1 with polynomial-interpolated boundaries; unsmoothed slope inputs;
configurable numerical epsilon 1e-12. Negative moment weights are flagged invalid,
not clipped. Branch errors preserve valid Raw/full. These conventions/limits are
reviewable implementation choices, not validated instrument QC or proof of exact
archived feature-matrix reproduction. No experimental feature statistics informed them.

**Observed runs/results.** Exact runnable commands, full source/output hashes,
counts, artifact paths, files and numerical details are in
[PHASE_A_REVIEW.md](PHASE_A_REVIEW.md). Fresh raw SHA-256 matches for Exp3/5/8;
22 evidence-package size/hash matches; all 28 input hashes retained. Raw populated
well counts 96/72/21; candidate counts **72/53/18** match historical expectations.
All candidates remain chemically unverified. Exp3 D6/D7 review flags retained;
Exp5 B7 excluded; E10:E12 mixtures outside this task; Exp8 F1:F3 invalid reagent
blanks and absent G1:G6 preserved. All Exp8 rows locked. All 96 Exp5 rows retain
reconstructed status. Missing Exp8 components remain missing.

Final local outputs: `data/private/phase-a-2026-11-08-final/{candidate_wells.json,
candidate_wells.csv,summary.json}` (Git-ignored, no spectra). Independent rerun at
`/tmp/phase-a-2026-11-08-final-rerun` produced three byte-identical files. Manifest
JSON SHA-256 `619f1e73df3e6bb4930ed77906c0dc17156787ea60f7d3e085ab03ebb13990f3`.
An earlier intermediate output directory was retained and superseded by `-final`.

**Tests and negative outcomes.** Baseline 13 tests passed. Initial new-test imports
failed for missing modules before implementation. Later regression tests exposed
missing explicit-claim disagreement detection and hardcoded preparation status;
both fixed from the source of the defect. Fresh code review prompted evidence-based
status and exact 15-sample impulse coverage; end-to-end synthetic export/count-stop
coverage added. Final `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover
-s tests -v`: **32 tests passed** (19 new). Python 3.12.14; standard library only;
no random seed needed. Tests are artificial fixtures, not observed chemical behavior.

**Not run / limitations.** No experimental feature extraction/export, training,
predictions, performance evaluation or model-selection statistics. Raw workbooks
were read only for structure/presence checks, not chemical inference. No uncertainty
resolved; prior All6/QC alternatives preserved. Package hashes and inherited audit
agreement are not independent chemistry evidence. Exp5 remains historically exposed;
Exp8 lock remains conditional on historical-use audit. Source reader is schema-specific.
Current checkout/local notes preserved without sync, stash, staging, commits or push.

**Next decision.** Researcher review of the local manifest, numerical conventions,
source limitations, candidate eligibility and eventual grouped split protocol.
Implementation is locally complete; scientific/data sign-off remains pending.

**Final local verification.** `git diff --check` passed; direct `valid_append` check
against the saved notebook through Entry 007 passed, preserving all prior bytes.
Synthetic API example produced shapes 176/8/176/8 and area 400.0. All 28 input
hashes rechecked after documentation unchanged. Index empty; final local artifacts
ignored. The PR checker CLI only compares committed refs and therefore did not
exercise this uncommitted diff; no CI execution or publication is claimed.

## Entry 009 — 2026-11-08 | Local review package prepared; no implementation change

Read Issue #5 scientific review comment 6726971791. It acknowledges engineering
progress provisionally and requests exact local reports/diffs before final sign-off.
Researcher requested a local ChatGPT review package, explicitly withholding code
changes, training, commits and pushes. Packaged complete preflight/Phase A reports,
source/test snapshots, tracked and untracked diffs, manifest metadata and fresh test
logs at `/tmp/phase-a-chatgpt-review-2026-11-08`; ZIP and combined Markdown accompany it.

Fresh exact test command: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest
discover -s tests -v`: 32 tests passed, exit 0. Full stdout/stderr and command in
package `tests.txt`. Read-only checks confirmed candidate counts 72/53/18; Exp3
D6/D7 review inclusion, Exp5 B7 exclusion/E10:E12 mixture exclusion; all 96 Exp5
statuses reconstructed; all physical-label flags false; Exp8 lock/missing values
preserved; all 28 recorded input hashes match; prior notebook through Entry 007
preserved. Code/test SHA-256 snapshots before/after match; index empty.

No source/tests changed and no real-spectrum transformation, model, prediction,
chemistry adjudication or publication performed. Synthetic tests and documentary
checks remain software evidence only. Scientific risks and numerical implementation
choices remain pending independent review. Suggested real-spectrum smoke test from
the review was not run: the comment places it after code review. Next action is
ChatGPT review of the local package, then researcher decision; no final sign-off.

## Entry 010 — 2026-11-08 | Label-independent measured Exp3/Exp5 transformation smoke test

**Question/authority.** Read ChatGPT scientific code review Issue #5 comment
6727098915. It independently reviewed the uploaded package, reported 19 new tests
passing and SG agreement with SciPy on synthetic data, and requested real-data
numerical validation before sign-off. Those independent results are attributed to
that review, not rerun here. Researcher authorized only the read-only Exp3/Exp5
smoke test and stability diagnostics. Prior Entries 007–009 remain intact.

**Alternatives/why.** Retaining synthetic-only evidence leaves actual signal-domain
compatibility unknown. Silently changing signed-area or negative-intensity policy
would alter the approved methods. Ran the unchanged branches on every populated
Exp3/5 column and reported stability metrics instead. No labels/QC metadata used
for transformations or well filtering; no method preference or model selection.
Relative-area threshold 1e-6 is descriptive only, not an added rejection rule.

**Exact runs/artifacts.** New standard-library orchestration script
`scripts/smoke_phase_a_exp3_exp5.py`; exact two commands, definitions, full diagnostic
ranges and limitations appended to `docs/PHASE_A_REVIEW.md`. First output:
`data/private/phase-a-smoke-exp3-exp5-2026-11-08/{summary.json,per_well_diagnostics.csv}`;
repeat output `/tmp/phase-a-smoke-exp3-exp5-rerun-2026-11-08`. Both commands exit 0;
two artifacts byte-identical. Repeat stdout/stderr/command/exit captured in first
folder's `execution.log`. Python 3.12.14; no randomness, ML or new dependencies.

**Observed results.** Exp3: all A/B/C/D succeed for 96/96 measured wells. Exp5:
all A/B/C/D succeed for 72/72. No failing well IDs/reasons. Exp5 G1:H12 are 24
absent spectra, not transform failures. All populated review/excluded/QC/mixture
wells included; numerical success does not change eligibility. Dimensions and
finiteness checked; exact Raw/full passthrough and provenance equality asserted.

Area ranges: Exp3 5.9882–46.9998; Exp5 25.6058–36.297 absorbance·nm.
Relative signed/absolute area=1 in every well; zero negative band values and zero
relative-cancellation flags. Minimum raw A518: 0.0289/0.0874; minimum normalized
A518: 0.00339648305/0.00341328918 (Exp3/5). Minimum raw moment sums 3.0257/12.9118,
normalized 0.504097089/0.504098436. All well above unchanged epsilon 1e-12.
Maximum normalized-area error 2.22044605e-16 both batches; maximum relative raw
reconstruction error 1.45469474e-16/1.44485037e-16. ×2 arithmetic rescaling leaves
C/D unchanged to recorded precision (max absolute differences 0). This is a
consistency probe, not a new physical concentration observation.

**Preservation/limitations.** Exp3/5 hashes match prior records before and after;
existing transform/reader/inventory module hashes unchanged. Only the two selected
raw workbooks were opened; Exp8 not used, rehashed or transformed. No spectra/full
feature vectors exported. No new measurements or chemistry simulations; results
are observed computations on historical measured spectra. No threshold, formula,
QC/label, missing value, split or preprocessing change. Exp5 remains reconstructed
and historically exposed. All physical-label/eligibility decisions remain provisional.
No independent real-data feature truth, tolerance sensitivity under future noise,
near-cancellation policy or method superiority established. New script validated
by run assertions/repeatability; no new unit-test pass count claimed. Original
source methods preserved, no models, staging, commits, push or upload.

**Next decision.** Scientific review of real-spectrum diagnostics and remaining
numerical/domain risks before final Phase A sign-off or any future scoped PR.

## Entry 011 — 2026-11-08 | Final publication scope prepared; approval pending

Read scientific review Issue #5 comment 6727151818, which provisionally accepts
Phase A engineering conditional on matching final evidence and requests exact
publication scope. Researcher requested preparation only, no models/commit/push.
Reviewed final source/test/docs diff and proposed a 15-file explicit allowlist in
`docs/PHASE_A_PUBLICATION_REVIEW.md`, excluding all raw files, private candidate
manifests and `data/private/**`. Entries 007–010 and committed history preserved.

Fresh exact command `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover
-s tests -v` passed 32 tests, exit 0. Prior saved Exp3/5 smoke results/log and method
hashes checked; no raw spectra or Exp8 opened in this preparation. No implementation
changes or new methodological choices. Known numerical-domain/non-atomic-output
limitations remain documented; physical labels, eligibility, grouping and training
protocol approval remain separate. Local full patch/file hashes/test log accompany
the scope review under `/tmp/phase-a-publication-review-2026-11-08`.

Next: researcher review and explicit approval of precise public code/docs scope.
No staging, commit, push, PR creation, model fitting or publication performed.

## Entry 012 — 2026-11-08 | Researcher authorized the exact Phase A publication scope

Researcher explicitly approved publishing exactly the 15 files in
PHASE_A_PUBLICATION_REVIEW.md, committing/pushing only the Phase A feature branch
and opening a PR against main. No merge, training or scientific-label changes
are authorized. All 15 contents matched the reviewed snapshot before appending
this authorization and handoff note within the same approved file scope.
Entries 007–011 and all preceding notebook bytes are preserved.

Fresh `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v`
passed all 32 tests, exit 0. No raw workbooks were opened for this publication
step. Branch `feature/ml-dataset-contract` created from main at
`9f9089f7832aedaadc877a2bfb8e86af90a4ead9`; sandbox initially blocked ref creation,
then the approved elevated retry succeeded. Next: verify the exact staged allowlist,
append-only notebook, secret/private-content exclusions and whitespace; commit,
push feature branch and create reviewable PR. Final PR URL/CI outcomes will be
reported after observation in the session/PR, not predicted here. Scientific
uncertainty, prior negative results, label/QC claims and method limits unchanged.

## Entry 013 — 2026-11-08 | ChatGPT review of GitHub PR #10

**Question:** Does the published Phase A engineering pull request match the approved scope and preserve scientific safeguards, and can it be considered ready for a separate merge decision?

**Evidence inspected directly on GitHub:** [PR #10](https://github.com/batuzunoglu/scientific-experiment-selection/pull/10) at original reviewed commit `0429de91a024585481e948ad557f64b3301ebcdb`. Confirmed exactly 15 changed paths: three implementation modules, one measured-spectrum smoke script, two test files, and nine methods/review/notebook documentation files. PR patches include no raw workbook, `data/private/**` file, per-well output or private candidate manifest. Documentation refers to local paths but does not embed their contents. No obvious credential/token patterns appeared in the changed text. Read the full Python source and relevant review/decision/notebook content.

**CI observed:** [GitHub Actions run 42537656978](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/42537656978) passed the append-only notebook check and unit test step; the job log explicitly reports `Ran 32 tests ... OK`. This checks the repository's software behavior using synthetic fixtures; it does not independently reproduce the historical laboratory measurements or certify reconstruction of Exp5 preparations.

**Review finding:** The implementation is appropriately scoped as **provisional, label-independent Phase A infrastructure**: 176-channel raw reader, deterministic raw/area/Compact8 branches, evidence-preserving candidate manifest and explicit training-authorization false flags. The Exp3/Exp5 measured-spectra smoke success and hashes are supported by prior local execution reports; the reviewer did not rerun those raw-file operations in GitHub. Exp8 is still a locked candidate holdout; no ML model training, performance estimate, automatic chemical-label adjudication or superiority claim is included.

**Known limitations remain visible:** strict Compact8 negative-weight and ratio thresholds; absolute epsilon and signed-area near-cancellation policy not established for future spectra; non-atomic output files; provisional identity/concentration claims and unknown independent preparation groups; Exp5 reconstructed and historically exposed. These do not block publishing this **versioned engineering research baseline**, but they block a claim of validated chemistry or automatic permission to train predictive models. The versioned notebook and PR reviews are the audit trail for later research reporting.

**Decision/status:** ChatGPT's scientific/code **review supports merging this scoped Phase A PR after the researcher's separate approval**, contingent on final PR CI passing after this documentation entry. This is **not** an authorization to perform the merge, train models, change labels, expose Exp8, or publish private data. No computation, model training or experimental run was performed as part of this entry.

**Next decision:** merge approval, then an independent scientific review of candidate well eligibility, chemistry provenance, preparation-group-aware CV and a prospective untouched evaluation protocol before any supervised ML fitting.

## Entry 014 — 2026-11-08 | Phase A engineering PR merged to main

**Researcher approval:** The researcher explicitly approved merging [PR #10](https://github.com/batuzunoglu/scientific-experiment-selection/pull/10) after scientific/code review.

**Observed GitHub action:** PR #10 was squash-merged to `main` with commit `8922ee3783db97c4f67084671375982daa93a2f4`. Its final reviewed head was `3cb699735a76c169416dcb674c3dcbd616c0c037`; the corresponding [CI run](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/42537955788) completed successfully (32 unit tests and the research-notebook gate). Only the agreed 15 implementation/test/documentation files were included; no raw workbooks or private candidate manifests were committed. The merge itself did not retrain models, decide any chemical identities, or evaluate Exp8.

**Why this milestone matters:** The approved Raw/full, Raw/Compact8, Area/full and Area/Compact8 representations, audited source reader, provisional well manifest builder and documented Exp3/Exp5 smoke-test procedure are now a versioned, reproducible engineering foundation for *future* supervised experiments. The existing notebook preserves why preprocessing was compared rather than assumed helpful.

**Scientific status:** **Phase A engineering published, but physical chemistry labels, QC inclusion, preparation independence, grouped CV design and authorization to train remain unresolved.** Previous reports of 168/168 Exp3/Exp5 measured spectra successfully transforming are from the historical local smoke run, not a new experiment performed during merge. Exp5 historical exposure remains explicit; Exp8 remains locked.

**Next decision gate:** Scientifically review the proposed training eligibility, concentration target, replicate/preparation-group definitions and evaluation split. Do not train a model or inspect Exp8 outcomes until those decisions are explicitly approved.

## Entry 015 — 2026-11-08 | Lightweight collaboration between Codex and Antigravity

**Researcher request:** Codex's short-window usage allowance is limited, while the researcher also has a Gemini account and an Ubuntu workstation. They asked for a practical Antigravity installation and a simple, generally accepted way for different agents to know their responsibilities and hand off work without creating unnecessary complexity.

**Question and alternatives:** Introduce a custom multi-agent orchestrator/server, duplicate tool-specific instructions, or reuse existing project conventions. A full orchestrator adds unnecessary infrastructure, concurrency and security concerns for the current research stage. Antigravity officially recognizes root `AGENTS.md` instructions, so a second `GEMINI.md` would introduce divergence risk.

**Decision/proposal implemented on a documentation feature branch:** Retain the root `AGENTS.md` as the shared coding-agent rulebook; add one short `docs/AGENT_WORKFLOW.md` for explicit one-owner-per-issue responsibility, isolated branches/worktrees, read-only reviewer by default, GitHub Issue/PR handoffs and a compact status template. ChatGPT/researcher coordinate scientific decisions, Codex owns main implementation, Antigravity is initially a bounded independent reviewer/tester. No concurrent writes to the same tree, no overlapping undocumented notebook edits, and no independent agent approval of chemistry, training, raw release or merge.

**Why:** Shared file-based instructions, Git branches/PRs and auditable Issue updates are simple, portable across model providers and already familiar to the project. The current notebook gate continues to ensure dated records in authorized research PRs, with human checking scientific completeness.

**What was done:** Authored the workflow guide and updated `AGENTS.md`, `docs/DECISIONS.md`, the notebook and handoff in a new GitHub branch. The user requested Ubuntu setup guidance; **Antigravity was not installed on the researcher's machine by ChatGPT** and no model execution/test results or physical experimental measurements are claimed.

**Limitations and next step:** This is human-directed task coordination, not automatic agent-to-agent messaging. Start with a safe Antigravity CLI installation verified from Google's official docs, then run a small read-only pilot. PR must be reviewed before merge. Phase B scientific eligibility, grouping, holdout and model-training approval remain entirely separate and unresolved.

## Entry 016 — 2026-11-08 | First Antigravity read-only Phase B risk-audit pilot

**Question.** Can Antigravity use the same scientific repo instructions and provide a useful second-agent review without interfering with Codex's work or spending Codex's short-window allowance?

**Delegation and evidence.** Following merged PR #12's `AGENTS.md` and `docs/AGENT_WORKFLOW.md`, Antigravity was assigned a read-only, explicitly scoped [Issue #13](https://github.com/batuzunoglu/scientific-experiment-selection/issues/13) audit on the Ubuntu checkout. The researcher supplied the agent's structured handoff: clean `main` at `a1ff18e`, `git status --short` clean, no modified files, and reading project decisions/notebook/reports plus `dataset_contract.py` and its tests. The assistant did not itself witness Antigravity's local session; these execution details are **agent-reported**. No ML model or additional lab test was run.

**Findings independently cross-checked in published code.**
1. `dataset_contract.py:44` allows a historical `qc='review'` well to remain a candidate, with explicit `qc_review` warning at line 56. Exp3 D6/D7 require a **separate future eligibility review**. Crucially, candidates are *not* approved training rows: line 96 sets `training_authorized=False`.
2. `dataset_contract.py:89–91` sets `preparation_group='UNKNOWN'` and uses the `experiment:condition` technical-replicate **proxy**, explicitly marking preparation independence unverified. Random well-wise CV risks leakage/overconfidence if wells share their physical preparation; the available evidence **does not prove** the independent preparation structure.
3. The code preserves `physical_label_verified=False`, Exp5's reconstructed/historically exposed warning and proposed Exp8 locked holdout (lines 54–55, 86–96). No chemical ground truth is established by these flags.

**Review outcome and rationale.** The pilot is **useful and accepted as an independent read-only risk review**, not a new verified scientific experiment and not a defect-fix request. This demonstrates a practical, minimal handoff via an Issue and shared Markdown rules, without multi-agent orchestration or simultaneous writes. It does not establish comparative model quality, token cost, or performance improvement.

**Open scientific gate.** Before Phase B model fitting, researcher and ChatGPT must agree how to treat Exp3 D6/D7, which preparation/replicate groups and leakage-safe CV are defensible, how to handle provisional labels and which concentration task evaluations are legitimate. Exp5 remains a historically explored transfer/development batch; Exp8 stays locked pending historical exposure audit. **No training approval or experiment design change is inferred from the audit.**

**Actions actually taken.** Posted the reviewed findings and qualifications in [Issue #13 comment 6729448802](https://github.com/batuzunoglu/scientific-experiment-selection/issues/13#issuecomment-6729448802); this entry documents the rationale. No code, raw workbooks, private manifests, model artifacts or data splits were changed.

**Next:** Resume Phase B *scientific protocol discussion* with the researcher; only after sign-off delegate a bounded implementation issue to a named coding agent.

## Entry 017 — 2026-11-08 | Exp3 D6/D7 primary analysis exclusion with sensitivity follow-up

**Researcher-approved decision.** The researcher explicitly accepted the recommendation to **exclude physical Exp3 wells D6 and D7 from the primary supervised ML analysis** and preserve them for a separate sensitivity analysis. Approval followed Antigravity's read-only Issue #13 audit and ChatGPT's scientific discussion. The decision is also recorded in [Issue #5 comment 6729516343](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5#issuecomment-6729516343).

**Evidence and alternatives.** `docs/WELL_MAP_DISCREPANCIES.md` identifies D6/D7 as historical `review-retain` PFHxA_10 wells with a preparation concern and available raw spectra. Options considered: include them in primary fitting despite uncertainty, delete/exclude entirely, or exclude from the primary analysis while preserving them for a transparent controlled sensitivity analysis. The third approach was approved because it reduces dependence on disputed preparation while showing whether their inclusion materially changes conclusions.

**Interpretation and boundaries.** These are **physical well identifiers, not condition codes**. The Phase A manifest's 72 Exp3 individual-PFAS candidate wells remain historical candidate records; excluding these two would give a **provisional primary subset of 70** if no other exclusion applies. This decision **does not rewrite** source QC labels, candidate manifest, source hashes or raw data; does not verify remaining chemistry; and does **not** set `training_authorized=True` for any sample. Keep D6/D7 traceable and use a *frozen* primary procedure in the later +D6/D7 sensitivity comparison rather than tuning on them.

**What was actually done.** Documented researcher approval and rationale in the Issue, notebook, decision register and handoff. **No code, source workbooks, split implementation, test result, new experimental measurement or model fit** was produced by this decision.

**Next unresolved scientific decision.** Establish defensible grouping for technical replicates and any shared sample preparations before selecting grouped validation/CV. Current `experiment:condition` grouping is a proxy, not proof of physically independent preparations. Later decide full eligible-well list, task-specific six-class identity and known-identity concentration evaluation, Exp5's historically exposed status and Exp8's lock. No training authorization yet.

## Entry 018 — 2026-11-08 | Exp3 technical replicates share one prepared solution

**Scientific question.** Should the four measured Exp3 technical replicates per PFAS × concentration condition be treated as independent samples for train/validation splits?

**New researcher-provided experimental fact.** The researcher confirmed directly: all four replicates under each Exp3 condition were aliquots from **the same prepared solution**. The researcher approved keeping every such group together. This is a first-hand experimental statement, **not** a newly supplied or independently audited original preparation record; do not retroactively rewrite source evidence or assert independence across different conditions, dilutions or stock batches.

**Approved constraint.** In future Exp3 Phase B evaluations, an individual `Exp3:PFAS_concentration` condition (shared-solution group) is **indivisible across train/validation**. A random well-wise train/validation split is disallowed because replicate wells from the same solution could leak shared preparation signatures. The existing software's `technical_replicate_group=f'{exp}:{condition}'` matches this reporting convention for Exp3, but the manifest's `preparation_group='UNKNOWN'` and `group_independence_verified=False` remain scientifically conservative until provenance is documented. Do **not** infer that the convention is valid for Exp5 or Exp8.

**Design consequences.** Exp3 has nominally 6 PFAS × 3 concentrations = 18 shared-solution condition groups, four technical wells each in the historical candidate design. Previous Entry 017 approval excludes Exp3 D6/D7 from primary ML analyses while retaining them for a separate frozen-protocol sensitivity analysis; their reported parent PFHxA_10 group remains one indivisible group with its remaining candidate wells. This grouping may assess predictions for held-out condition combinations, **not** generalization to new independent preparations of the same condition. Additional shared-stock dependencies between different conditions are unknown.

**Alternatives and reasoning.** Random well splitting would treat aliquots as independent and invite optimistic leakage. Grouped splitting with preparation provenance avoids this specific within-condition leakage; defining exact folds requires a separate task-specific decision because leaving out whole concentrations changes the generalization question. This entry approves the grouping constraint, **not** a specific CV algorithm or reported model result.

**Observed actions and limits.** Recorded the researcher's statement and decision in [Issue #5 comment 6729570912](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5#issuecomment-6729570912) and the decision/handoff records. No ML model trained, no simulation or new physical experiment performed, no raw XLSX, dataset-contract code, provisional labels, eligibility flags, source hashes or Exp8 outcomes changed. Exp5 remains reconstructed and historically exposed. Next: independently review grouped-CV design for six-class identity and known-identity concentration prediction.

## Entry 019 — 2026-11-08 | Choose balanced three-fold grouped CV for Exp3 Phase B

**Question.** After agreeing to keep all four technical wells from one prepared Exp3 solution together, which CV procedure best suits the small 6-PFAS × 3-concentration experiment? The researcher asked why the previous “grouped CV” and “grouped K-fold” suggestions differed and requested the most suitable choice. Grouped CV is the general principle; grouped K-fold is a concrete implementation. There was no reversal of the leakage-prevention decision.

**Alternatives.** Random well-level K-fold can split aliquots of the same solution and overestimate validation accuracy. Off-the-shelf GroupKFold prevents that leakage but does not guarantee every PFAS is represented in each fold. StratifiedGroupKFold attempts class balance, but its greedy procedure does not guarantee exact balance. Leave-one-group-out has just one held-out condition group per validation pass, omitting most PFAS classes from that pass and complicating per-fold classifier metrics. With the designed 18 condition groups, an explicit **balanced three-fold grouped protocol** achieves both group separation and complete PFAS class coverage.

**Selected scientific protocol.** Use **three fixed folds**, each holding out six whole PFAS × concentration groups: one group per each of six PFAS identity classes and two groups at each nominal concentration (5, 10 and 20 ppm). A simple deterministic assignment is `fold=(class_index+concentration_index)%3`, where class order is `TFA, PFPA, PFBA, PFHxA, PFOA, PFNA` and concentration order `5, 10, 20`; publish and validate the explicit group-to-fold map before any ML training. Each group appears in validation exactly once and never concurrently in training. The existing Exp3 D6/D7 primary exclusion leaves only two wells in their PFHxA_10 group, without deleting the group or rewriting source QC; nominal fold well sizes become 22, 24 and 24.

**Purpose and limitations.** Assess relative performance on previously unseen *condition-level solution groups within Exp3*, not on genuinely independently prepared replicates of the same chemical condition or independent batches, because those are not established. The same fixed outer folds can support the two previously accepted **separate** tasks: six-class PFAS identity classification and known-identity concentration regression. The latter has only **two independent solution concentration conditions per PFAS** in each training split; resulting regression estimates, particularly extrapolation to 5 or 20 ppm, must be considered highly uncertain/pilot-only. Learned scaling, feature selection or model fitting must be confined to training folds. Do not claim final unbiased model-selection performance from the same CV folds if model tuning is guided by them.

**Evidence/authorization status.** The researcher requested choosing the best method, not immediate model fitting. Details are recorded in [Issue #5 comment 6729701226](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5#issuecomment-6729701226). No fold implementation, real data opening, model training, evaluation, chemical relabeling or Exp8 inspection was performed here. The decision is a proposed implementation protocol requiring manifest/fold checks and separate researcher review of task-specific metrics/hyperparameters and remaining label eligibility before any training is authorized.

**Next:** prepare a small *metadata-only*, label-claim-based fold allocation and automated leakage/class/concentration-balance checks for scientific inspection. Keep all source and training-authorization flags unchanged, including Exp5 historically exposed and Exp8 locked.

## Entry 020 — 2026-11-08 | Researcher selects Leave-One-Group-Out as primary validation

**Question and decision.** After Notebook Entry 019 selected balanced 3-fold grouped CV, the researcher proposed **Leave-One-Group-Out (LOGO)** because they wanted to see every group's prediction individually. ChatGPT clarified that **both** methods use every group for validation exactly once: 3-fold holds out six groups per fitting for three total fits, whereas LOGO holds out one condition group for each of eighteen fits. The researcher explicitly answered **"evet"**, approving **LOGO as the primary Phase B evaluation strategy**. This supersedes the primary-method choice in Entry 019 / D-018 without rewriting that historical scientific discussion. The D-017 same-solution separation constraint is unchanged.

**Scientific rationale and tradeoff.** A dataset with only 18 nominally distinct PFAS×concentration condition groups benefits from holding out each one separately, analyzing condition-specific errors, and fitting on the remaining 17 groups. LOGO requires 18 training runs per fixed specification, yields only one ground-truth PFAS class per validation fold, and does **not** independently validate new physical preparations of an identical PFAS×concentration condition. Fixed balanced grouped 3-fold remains a possible **secondary robustness analysis**, but may not be chosen opportunistically based on results to claim an unbiased winner.

**Exact planned outer-fold contract (not implemented).** Group by the researcher-confirmed shared Exp3 PFAS×concentration prepared solution. Each of 18 nominal groups is held out in one fold; all technical replicate wells of that group stay together, and the other 17 condition groups form training. Earlier approved primary exclusion of physical Exp3 D6/D7 remains in effect, resulting in a **provisional** 70-well primary pool and two retained wells in the PFHxA_10 group. Keep historical QC, `candidate_included` and `training_authorized=False` unchanged until separate evidence/implementation approval.

**Separate tasks and metrics.** For six-class identity classification, a LOGO validation fold contains wells from one true class, so per-fold macro-F1, confusion matrix or six-class estimates are not meaningful. Pool all **out-of-fold** predictions from the 18 folds, predefine the principal aggregate metric, and report condition-level errors. Because D6/D7 change a group's well count, the primary metric should weight solution groups equally rather than treating correlated technical wells as independent examples; the precise aggregation rule and confidence statements need a separate protocol approval. For **known-identity** concentration regression, each PFAS has only two other concentration-level solution groups available during each fitting; predictions at 5/20 ppm can be extrapolation. Interpret results as exploratory. All learned scaling/model selection must be nested in training data, with frozen estimator and metric choices before inspecting outer-fold results.

**Other limitations.** Group separation avoids directly splitting the same prepared solution, but independence among different conditions is unverified (possible shared stocks, batches). Exp5 is reconstructed/historically exposed and not a pristine test; Exp8 remains locked pending exposure audit. No raw data, held-out outcomes, CV code, experiment or ML model was used or changed in this decision.

**Evidence and next action.** Researcher confirmation and reviewed scientific limits are recorded in [Issue #5 comment 6729822449](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5#issuecomment-6729822449). Next prepare a metadata-only LOGO fold map and leakage audit for scientific review, then freeze eligibility and model/metric protocol before any separate training authorization.


## Entry 021 — 2026-11-08 | Phase B deterministic 18-fold LOGO plan and leakage tests

**Question.** How should the researcher-approved 18-fold Leave-One-Group-Out (LOGO) cross-validation plan (D-019) be implemented and verified in code without accessing private experimental spectra, violating same-solution replicate constraints (D-017), dropping the PFHxA_10 group under Exp3 D6/D7 primary exclusion (D-016), or training machine learning models?

**Context and authorization.** Under Issue #19, Antigravity was assigned as the bounded implementation owner on dedicated branch `feature/phase-b-logo-plan`. Codex is not active in this worktree during this task. Authorized actions are strictly standard-library implementation, synthetic group-leakage tests, and evaluation plan documentation. No raw lab files, private manifests, or model training were accessed or performed.

**Implementation.**
1. Created `scientific_experiment_selection/logo_plan.py` (standard-library only). Provides canonical Exp3 condition groups (`TFA, PFPA, PFBA, PFHxA, PFOA, PFNA` × `5, 10, 20` ppm), canonical group formatting (`Exp3:{PFAS}_{concentration}` consistent with `dataset_contract.py`), deterministic 18-fold LOGO plan generator (`generate_logo_plan`), group ID validation (`validate_group_ids`), and sample partitioning with strict within-fold leakage guards (`split_samples_by_fold`, `verify_fold_leakage`, `verify_plan_integrity`).
2. Created `tests/test_logo_plan.py` containing synthetic test cases:
   - `test_canonical_groups_count_and_content`: verifies exactly 18 groups across 6 PFAS and 3 concentrations.
   - `test_make_and_parse_group_id`: verifies round-trip string formatting and validation.
   - `test_eighteen_folds_generated_deterministically`: verifies 18 folds, pure determinism, and that each canonical group is held out exactly once.
   - `test_zero_group_leakage_in_all_folds`: verifies 1 validation group and 17 training groups per fold with zero overlap.
   - `test_fail_closed_on_malformed_duplicate_or_unexpected_groups`: verifies rejection of duplicate, missing, unexpected, or malformed group IDs.
   - `test_synthetic_well_partition_and_technical_replicate_inseparability`: demonstrates that all 4 technical replicate wells of each condition group stay strictly together on one side of each split.
   - `test_synthetic_d6_d7_primary_exclusion_preserves_pfhxa_10_group`: demonstrates that under D-016 primary exclusion of wells D6 and D7, the provisional primary candidate pool has 70 wells and the `Exp3:PFHxA_10` condition retains 2 candidate wells (`D5`, `D8`), ensuring the group is preserved across all folds.
   - `test_split_samples_fail_closed_on_bad_inputs`: verifies rejection of missing or malformed sample group keys.
3. Created `docs/PHASE_B_LOGO_PLAN.md` documenting the 18-row group-to-fold mapping, replicate inseparability, provisional 70-well primary candidate counts, and mandatory evaluation rules:
   - Six-class PFAS classification requires pooled out-of-fold predictions and equal group weighting because validation folds each have only one true class.
   - Known-identity concentration regression has only two training concentration groups per analyte per fold and is exploratory.
   - Distinguishes static metadata and evaluation structures from physical measurements and unverified chemical ground truth.

**Exact execution and observed test results.**
- `uv run python -m unittest discover -s tests -v`: executed all 40 tests (32 prior tests + 8 test methods in `test_logo_plan.py`), 40 passed in 0.444s, exit code 0.
- `uv run python -m scientific_experiment_selection doctor`: passed with exit code 0 (`scientific_runs: none`).
- `python3 scripts/check_research_notebook.py`: verified append-only integrity of research notebook.

**Limitations and boundaries.**
- Static metadata and synthetic fixtures only; no raw laboratory workbooks (`.xlsx`) or private candidate manifests were accessed.
- Replicate independence across different conditions remains unverified (`preparation_group='UNKNOWN'`, `group_independence_verified=False`).
- Exp5 remains historically exposed and reconstructed; Exp8 remains locked pending exposure audit. Neither is included in this Exp3 LOGO plan.
- No machine learning models were trained, no hyperparameter search was conducted, and no model performance was estimated.
- No git commits, pushes, PRs, or training authorizations were made.

**Next step.** Stop for researcher and ChatGPT scientific/code review.


## Entry 022 — 2026-11-08 | Harden LOGO fail-closed validation and clarify per-fold metrics

**Question.** How to address the three fail-closed validation weaknesses identified in ChatGPT independent code review of Issue #19, and correct the overly broad characterization of per-fold single-class validation metrics, without altering the approved 18-fold LOGO architecture or touching private experimental data?

**Review feedback and identified vulnerabilities.**
1. Contradictory caller-supplied group metadata: `generate_logo_plan(groups=...)` accepted caller-provided dicts with mismatched metadata (e.g. `pfas_claim='PFNA'` on `Exp3:TFA_5`), trusting caller fields rather than deriving authoritative metadata from group IDs.
2. Incomplete training-group validation: `verify_fold_leakage` checked group count and disjointness from the validation ID, but did not enforce that training group IDs equal the exact canonical 17-group complement; altered training IDs (e.g. foreign experiment IDs like `Exp5:PFOA_10`) passed without error.
3. Loose numeric conversions and unverified sample metadata: `make_group_id('TFA', 5.9)` silently truncated float concentration to integer 5; `split_samples_by_fold` did not check consistency between optional sample metadata (e.g. `experiment_id='Exp5'`, `condition_claim='PFNA_20'`) and `technical_replicate_group='Exp3:TFA_5'`; and an arbitrary subset missing the held-out group could silently produce an empty validation partition without warning.
4. Overly broad documentation wording: stating that all per-fold multiclass metrics are "statistically invalid" overlooked valid single-class metrics (accuracy, true-class recall, proper loss), whereas the true methodological issue is that standalone six-class macro-F1, AUROC, and full confusion matrices are not suitable representations of multiclass performance when only one class is present.

**Implementation and hardening.**
1. Authoritative group validation (`validate_group_record`): all group records passed to `generate_logo_plan` or verified in fold records are checked against authoritative metadata parsed from the group ID (`parse_group_id`). Contradictory caller metadata raises `ValueError`.
2. Canonical complement enforcement in verifier: `verify_fold_leakage` now enforces that the set of training group IDs in every fold equals `canonical_18_groups - {validation_group_id}` exactly. Foreign, duplicate, non-canonical, or missing training IDs are rejected with detailed diagnostics. Redundant `training_groups` dicts and fold-level summary fields (`held_out_pfas`, `held_out_concentration_ppm`) are also verified for consistency.
3. Strict concentration typing and sample metadata cross-check:
   - `make_group_id` strictly rejects float/fractional concentrations (e.g. `5.9` or `5.0`), requiring exact integers or clean integer strings in `{5, 10, 20}`.
   - `validate_sample_metadata` cross-checks optional sample keys (`experiment_id`, `condition`, `condition_claim`, `pfas_claim`, `label_claim`, `concentration_ppm`, `concentration_claim_ppm`) against the group ID; contradictions fail closed.
   - Added `allow_empty_validation: bool = True` to `split_samples_by_fold` (documented as not validating dataset completeness by default) and added `validate_fold_evaluation_readiness` to explicitly confirm non-empty validation and complete 17-group training coverage before evaluation.
4. Corrected documentation: refined `docs/PHASE_B_LOGO_PLAN.md` Section 4.1 to clarify that standalone per-fold six-class macro-F1, AUROC, and confusion summaries are not suitable, while single-class accuracy/recall/loss remain calculable, and reconfirmed mandatory pooled out-of-fold predictions and equal group weighting for primary evaluation.
5. Added 5 synthetic negative test methods in `tests/test_logo_plan.py` (total 13 tests in suite) verifying rejection of float concentrations, contradictory caller group metadata, foreign/altered training sets, contradictory sample metadata, and empty validation/incomplete training readiness.

**Exact execution and observed test results.**
- `uv run python -m unittest discover -s tests -v`: all 45 tests passed in 0.457s (exit code 0; 32 baseline + 13 LOGO plan/leakage/hardening tests).
- `uv run python -m scientific_experiment_selection doctor`: exit code 0 (`scientific_runs: none`).
- `python3 scripts/check_research_notebook.py` validation: append-only check confirmed valid (`valid_append: True`).
- `git diff --check`: exit code 0.

**Boundaries.** No raw data or private manifests accessed; no models trained; work remains local on `feature/phase-b-logo-plan` without commit or push.
**Next step.** Submit updated five-file review package for follow-up ChatGPT review.


## Entry 023 — 2026-11-08 | Fix redundant sample metadata and readiness integrity guards

**Question.** How to resolve the two remaining validation weaknesses identified in ChatGPT's Draft PR #20 review (review 5820798245 / Issue #19 comment 6730328542) while preserving the five-file scope, LOGO design, and prior notebook history?

**Review feedback and identified gaps.**
1. Redundant sample metadata and fractional concentration truncation (`logo_plan.py:311–336`):
   - `sample.get('condition_claim') or sample.get('condition')` and `sample.get('pfas_claim') or sample.get('label_claim')` only validated the first truthy field when both were present, allowing contradictory pairs such as `{'condition_claim': 'TFA_5', 'condition': 'PFNA_20'}` or `{'pfas_claim': 'TFA', 'label_claim': 'PFNA'}` to pass.
   - `int(conc_num)` in `validate_sample_metadata` truncated float values such as `concentration_ppm=5.9` to `5`.
2. Evaluation readiness integrity and scope documentation (`logo_plan.py:393–435`):
   - `validate_fold_evaluation_readiness` did not call `verify_fold_leakage(fold_record)`, did not validate per-sample metadata via `validate_sample_metadata`, did not check for duplicate or overlapping physical well IDs (`physical_well` / `well`) within or across validation and training partitions, and did not validate or enforce its `expected_training_groups` parameter.
   - Documentation described the check as "dataset completeness" rather than condition-group coverage and metadata consistency.

**Implementation and fixes.**
1. Independent sample field validation and strict integer concentrations:
   - Added `_validate_exact_concentration` to reject `bool`, `float`/fractional values (e.g. `5.9`, `5.0`), and malformed strings across `make_group_id` and `validate_sample_metadata`.
   - Updated `validate_sample_metadata` to independently check every present field among `group_id`, `technical_replicate_group`, `experiment_id`, `batch_claim`, `condition_claim`, `condition`, `pfas_claim`, `label_claim`, `concentration_claim_ppm`, `concentration_ppm`, `physical_well`, and `well`.
   - Added `_extract_sample_well` to validate `physical_well` and `well` independently and reject disagreements when both are present.
2. Hardened `validate_fold_evaluation_readiness` and `split_samples_by_fold`:
   - `validate_fold_evaluation_readiness` now verifies `fold_record` via `verify_fold_leakage`, validates `min_validation_samples` and `expected_training_groups` (`17`), validates every validation and training sample via `validate_sample_metadata`, rejects duplicate or overlapping physical well IDs within and across validation and training sets, and rejects mixed presence/absence of well identifiers across samples.
   - `split_samples_by_fold` also rejects duplicate physical well IDs when present.
   - Updated docstrings and `docs/PHASE_B_LOGO_PLAN.md` Section 5 to state that `validate_fold_evaluation_readiness` establishes condition-group coverage and metadata consistency, not full 70-well physical plate completeness or verified chemical ground truth.
3. Focused negative synthetic tests in `tests/test_logo_plan.py`:
   - Expanded `test_rejects_contradictory_sample_metadata_and_fractional_concentrations` to test simultaneous contradictory `condition_claim`/`condition`, `pfas_claim`/`label_claim`, `experiment_id`/`batch_claim`, `physical_well`/`well`, and fractional/float `concentration_ppm` (`5.9`, `5.0`) and `concentration_claim_ppm` (`'5.9'`).
   - Added `test_readiness_rejects_corrupted_fold_samples_and_duplicate_wells` testing corrupted `fold_record`, corrupted sample metadata in `split_result`, duplicate physical wells in validation or training, overlapping physical wells between validation and training (`physical_well` vs `well`), inconsistent well key presence, and invalid `expected_training_groups`.

**Exact execution and observed test results.**
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 -m unittest discover -s tests -p test_logo_plan.py -v`: 14/14 tests passed in 0.019s (exit code 0).
- `uv run python -m unittest discover -s tests -v`: 46/46 tests passed in 0.465s (exit code 0; 32 baseline + 14 LOGO plan/leakage/hardening tests).
- `uv run python -m scientific_experiment_selection doctor`: exit code 0 (`scientific_runs: none`).
- `python3 scripts/check_research_notebook.py`: passed (`Notebook gate: dated append-only research entry found`).
- `git diff --check`: exit code 0.

**Boundaries.** No raw data or private manifests accessed; no ML models trained; no merge performed.
**Next step.** Push commit to `feature/phase-b-logo-plan` on Draft PR #20 and stop for final ChatGPT review.

## Entry 024 — 2026-11-08 | Propose Phase B pre-fit eligibility, metrics, and fixed baseline protocol

**Question.** With the researcher-approved Exp3 LOGO splitter merged in PR #20 (Issue #19), what must be scientifically decided before the first real supervised model fitting for Ce–ARS/PFAS identity and known-identity concentration prediction?

**Current evidence and boundaries.** Reviewed current published project charter, D-012/D-016/D-017/D-019, `docs/PHASE_A_REVIEW.md`, `docs/PHASE_B_LOGO_PLAN.md`, Issue #5, and merged source/software CI. Phase A documents 72 Exp3 individual-PFAS candidates (6 PFAS × 3 concentration conditions × 4 technical aliquots); D-016 excludes physical D6 and D7 in primary Phase B analysis, leaving **70 provisional candidates in 18 non-overlapping nominal shared-solution groups**. No independent chemical preparation verification exists for all nominal condition labels. All candidate source rows previously retained `physical_label_verified=False` and `training_authorized=False`. Exp5 is reconstructed and historically exposed; Exp8 remains intended locked holdout. No raw/private/Exp8 files were accessed for this proposal.

**Alternatives considered.**
- Promote historical condition labels to independently verified ground truth: **rejected** absent preparation/source evidence.
- Train immediately on all 72 Exp3 candidate wells using well-level K-fold: **rejected** because D6/D7 exclusion is researcher-approved and shared-solution technical replicates leak under well-level splitting.
- Require perfect independent preparation logs as an unconditional barrier to all future exploratory analysis: **not adopted as a new rule**; researcher may instead explicitly authorize a clearly labeled **provisional-label pilot** with strict scientific claims and no false verification flag.
- Predefine modest fixed baseline models/metrics using the accepted 18-fold LOGO infrastructure, then obtain a separate fitting approval: **proposed**, subject to researcher review.

**Proposed scientific protocol (NOT approved/frozen).**
1. **Exp3 eligibility audit**: Exp3-only metadata audit for 70 primary candidate wells, 18 groups, no blank/mix/QC samples, required spectral presence and consistent claimed PFAS/concentration/QC/source provenance; exclude only D6/D7 automatically. Do not silently alter other historical review notes or original labels. Confirm any additional source conflicts with researcher, never upload a private per-well manifest to GitHub.
2. **Classification primary metric**: mean held-out **condition-group accuracy** over 18 LOGO groups, each group equal weight (two-well PFHxA_10 group not suppressed). Given exactly three groups per PFAS, this also yields class-balanced recall. Secondary: pooled OOF **group-weighted macro-F1**, confusion matrix, per-class recall. Avoid pretending each individual technical well is an independent batch.
3. **Known-identity concentration regression primary metric**: mean condition-wise **MAE in ppm** over 18 LOGO groups; secondary condition-weighted RMSE and residuals by PFAS and concentration. Use separately known/claimed PFAS as oracle for this task, not model-predicted PFAS. Only two training concentration conditions per analyte in each fold; 5/20 held-out predictions are extrapolations and must remain exploratory.
4. **Model/representation scope**: four previously approved A Raw/full, B Raw/Compact8, C Area/full, D Area/Compact8 features; same 18 folds. Proposed fixed benchmark: most-frequent dummy vs regularized logistic regression (train-only scaling; fixed C=1.0) for identity; per-PFAS training-mean dummy vs Ridge (train-only scaling; fixed alpha=1.0) for concentration. Exact group/sample weighting, numerical choices and runtime dependency versions require protocol freeze before training. No search over hyperparameters in pilot.
5. **Selection bias**: Even if fixed folds are used, comparing four representations on the same LOGO development predictions and choosing a winner does not produce a final untouched generalization estimate. Exp5 may later give a qualified historically exposed transfer diagnostic; Exp8 must not be touched until its audit and explicit authorization.

**Decision status and execution.** The researcher instructed beginning this next phase; **the exact eligibility waiver, metrics, estimator specification and permission to fit have not yet been explicitly approved**. Proposed choices are in [Issue #21](https://github.com/batuzunoglu/scientific-experiment-selection/issues/21). No new software, feature extraction, model, fit, prediction, metrics, private metadata, or chemical audit was executed. This is documentation/planning only. No alteration to `training_authorized` or `physical_label_verified`.

**Next action.** Obtain researcher sign-off on the provisional-label policy and protocol; then assign a bounded agent task for an Exp3-only metadata audit and, after passing separate fit-authorization gate, an initial fixed-parameter benchmark. Preserve original negative and uncertain evidence; report both observed tests and failures.

## Entry 025 — 2026-11-08 | Researcher approves use of historical Exp3 labels for a clearly provisional pilot

**Question and precise authorization.** The researcher was asked whether the historical PFAS identity and concentration claims for the **70 prospective primary Exp3 candidate wells** may be used in an explicitly labeled *provisional-label ML pilot*, without treating them as independently verified physical chemical identities. The researcher explicitly replied **“evet onaylıyorum.”** This approves the limited provisional-label **use policy**, and proceeding to a private/local **metadata-only Exp3 candidate eligibility audit**, not verified-label promotion or unconditional model training.

**Current source evidence and unresolved facts.** Phase A generated 72 nominal single-analyte Exp3 candidate rows covering six PFAS × 5/10/20 ppm with four technical aliquots per nominal condition. The earlier D-016 scientific decision excludes physical D6/D7 from primary analysis but retains original raw/QC/history and a frozen-protocol sensitivity path; 70 candidate wells remain **provisionally**, in 18 condition groups including retained D5/D8 (PFHxA_10). D-017 establishes from the researcher's first-hand account that technical replicate wells within each condition share a prepared solution, but does not verify independence between conditions. Original preparation records do not independently certify actual chemicals and all source rows previously retained `physical_label_verified=False` and `training_authorized=False`. Some historical review notes (e.g., B4/B5/C9) need explicitly documented treatment, not silent exclusion.

**Accepted interpretation.** An exploratory model may eventually estimate relationships between spectra and **nominal historical label claims**, with clear uncertainty disclosure and no claim that the trained model generalizes to independently re-prepared solutions/batches. The approval must not be read as converting a claimed label into verified chemistry, changing source/QC/well files, promoting any source flags, opening Exp8, or declaring measured ML performance.

**Alternatives and tradeoffs.** Insist on independent physically verified preparations for all training before any provisional analysis (more stringent but indefinite blockage); silently use historical labels as verified ground truth (scientifically unsound); or proceed with a carefully labeled provisional pilot plus eligibility audit and distinct evaluation gate (**researcher-approved third choice**). Avoid well-level leakage and keep original unverified evidence visible.

**Immediate next task — approved bounded use.** A dedicated Codex task may **read an existing local/private Exp3-only Phase A candidate metadata manifest** (not raw spectra or Exp5/Exp8 measurements), check exact candidate count, physical coordinate uniqueness, missing/conflicting claimed conditions, preserved historical QC/warnings and group membership, and report only redacted aggregated evidence. The exact 70 eligible wells must be reviewed prior to fitting. Any unexpected discrepancy is a stop, not a silent fix or extra well exclusion. Source flags remain untouched.

**Still proposed, not scientifically frozen.** Notebook Entry 024's group-equal accuracy, condition-weighted pooled F1/confusion, concentration MAE, dummy/logistic/Ridge settings and feature A/B/C/D comparison remain candidates for a separate pre-fit review. Neither a model nor a preprocessing fit is authorized by the present approval.

**Execution status and next gate.** No raw/private file was accessed by ChatGPT; no audit, software code, model fit, metrics, or scientific experiment was executed here. Approval and scope are recorded in [Issue #21 comment 6730714986](https://github.com/batuzunoglu/scientific-experiment-selection/issues/21#issuecomment-6730714986) and Decision D-020. Next: obtain private eligibility-audit handoff and then separately freeze model/metric protocol and authorize fitting.

## Entry 026 — 2026-11-08 | Issue #23 private Exp3 metadata eligibility audit

**Owner/authority/question.** Owner Codex; scientific reviewers researcher + ChatGPT.
Read AGENTS.md, AGENT_WORKFLOW.md, Issue #23 (no comments), D-020 and Entry 025.
Question: does inherited provisional Exp3 metadata support the expected primary
pool while preserving all uncertainty? Started from clean latest main after merged
PR #22, base `f08acbd`, dedicated `feature/phase-b-exp3-eligibility-audit`. No concurrent
writing agent was used. Scope permits private read-only metadata audit, synthetic
checks and a safe Draft PR after security/test gates; no training or merge.

**Rationale/alternatives.** Compared expected contract/count/group structure with
existing metadata claims. Did not promote provisional labels or require expected
unknown physical verification to become true. Only the previously approved primary
analysis exclusion is applied as a derived count; historical-note candidates remain
retained. Any new structural/claim/provenance discrepancy would stop for review,
not cause silent repair, relabeling or additional exclusion. No new scientific
approval, model/metric or split design selected; DECISIONS.md unchanged.

**Implementation/commands.** Added `scripts/audit_exp3_eligibility.py`, fabricated
synthetic fixtures/tests and `docs/EXP3_ELIGIBILITY_AUDIT.md`; appended this entry and
handoff checkpoint. Complete exact audit wrapper, CLI template, commands, public
allowlist and limitations are in that report. Private input: documented Phase A
candidate metadata, description only. Combined file is parsed locally and Exp3
selected before any validation/diagnostics; foreign rows never enter analysis,
logs or model context. No private source paths/digests, well-level records, original
source text, class-by-well assignments, spectra or private artifacts are reproduced.
The tool returns only fixed aggregate categories/counts and redacts CLI failures.
Source bytes compared before/after; flags/QC/labels not modified.

**Observed aggregate results.** 96 unique Exp3 coordinates; 72 original candidate
and 24 noncandidate records. Two analysis-only exclusions leave **70 provisional
primary candidates across 18 groups**, including two retained members of the special
reduced group. Three disclosed historical-note candidates remain included. Two
original candidate QC-review records preserved. All 96 records remain physically
unverified with source warnings; seven retain unresolved-conflict warnings and seven
retain historical-findings warnings (overlapping categories). **Zero new structural,
claim or provenance discrepancies**. Both local audit invocations exit 0; final
status `consistent-pending-scientific-review`. No row or flag is training-authorized.

**Software evidence and negative tests.** Baseline 46 tests passed. New synthetic
suite initially failed for missing module; later negative tests exposed incomplete
conflict/lineage/source-reference checks in the new audit and were fixed before
final run. No metadata repair. `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest
discover -s tests -p test_exp3_eligibility.py -v`: 11 passed. Full command
`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v`: 57 passed,
exit 0. `synthetic_logo_check()` uses only canonical synthetic metadata: 18 folds,
18 distinct held-out groups, zero group overlap. No real-metadata folds/fits run.
Python 3.12.14, standard library only, deterministic/no seed. Tests use fabricated
fixtures, not hidden copies of real records.

**Limitations / stop.** Observed metadata/software checks, not new laboratory
measurements, simulations of chemistry, physical verification or performance.
Source provenance is checked internally; raw measurements are deliberately not
opened/rehashed. Historical-note disclosure does not validate preparations; group
independence remains unverified. No raw XLSX, Exp5 transfer, Exp8 measurements,
preprocessing fit, predictions, metrics or models accessed/performed. No scientific
label, original candidate/QC or authorization flag changes. Follow Issue #23's
staged privacy audit and allowlisted Draft publication; next ChatGPT/researcher
review of aggregate eligibility and remaining Issue #21 protocol must precede fitting.

**Pre-publication security result.** Exact five-file staged allowlist verified;
complete new diff reviewed. No raw/private/unrelated artifact, actual per-well
assignment, source text, private location/digest or detected credential pattern
in newly added content. Synthetic fixtures and issue-approved constants only.
Notebook/handoff append-only checks and staged whitespace check passed. Authorized
next step: commit/push safe five-file scope and open Draft PR; outcome and CI will
be reported in the PR handoff after observation. Stop at independent review.

## Entry 027 — 2026-11-08 | Issue #23 CI test-launcher portability correction

**Observed negative result.** First Draft PR #25 workflow run 42551592982 passed
the notebook gate but failed two new CLI tests: the tests invoked a local virtual
environment interpreter unavailable on the clean CI runner. This was a test harness
portability defect, not a private-data discrepancy or changed scientific result.

**Correction and evidence.** Reproduced the two launcher errors using copies of
only public source/scripts/tests in an isolated temporary directory without a local
virtual environment. Changed only the test subprocess interpreter to `sys.executable`.
Audit implementation, private input, real aggregate results and scientific flags
unchanged; private metadata was not reopened. After the fix, both the clean copied
suite and repository suite passed all 57 tests. Exact repository command:
`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v`.
The copied-suite check invokes the same `-m unittest discover -s tests -v` arguments
with `sys.executable` and bytecode disabled, after copying only the three public code,
script and test directories. Only synthetic fixtures are used. No model/Exp8/raw
access, no decisions modified. Original Entry 026 retained. Reaudit the same five-file
publication scope and push correction to the existing Draft; stop for review.


## Entry 028 — 2026-11-08 | Fix research-notebook CI race when ready_for_review overlaps PR merge

**Owner, authority, and question.** Owner: Antigravity; reviewers: ChatGPT + researcher ([Issue #24 comment 6731003297](https://github.com/batuzunoglu/scientific-experiment-selection/issues/24#issuecomment-6731003297)). Started from clean `main` at `424ea813a9e96acd9085236054a903ffdb00a697` on dedicated branch `fix/notebook-gate-merge-race`. Question: how can `scripts/check_research_notebook.py` eliminate false-negative CI failures when a `ready_for_review` workflow run overlaps a squash or normal merge of the same PR, while preserving strict append-only enforcement and failing closed on invalid or ambiguous baselines?

**Observed CI failures and root cause.** In GitHub Actions run `42550850591` (PR #22, head `52d1303`) and run `42552272582` (PR #25, head `4036d03`), earlier CI runs on the identical PR head SHAs passed both the notebook gate and unit tests, but the `ready_for_review` workflow triggered moments before PR merge failed at `Require dated research notebook entry` with `ERROR: No new notebook content was appended.` During `actions/checkout@v4`, `HEAD` was checked out at the PR's synthetic merge commit (`refs/pull/<N>/merge`, merging PR head into pre-merge `main`), whereas `origin/main` in the fetched repository had already advanced to the post-merge `main` commit containing the PR's new notebook entries. Because `scripts/check_research_notebook.py` computed changed paths using `git diff origin/main...HEAD` (three-dot merge-base semantics, which saw the PR's research changes relative to pre-merge `main`) but loaded `old` via `git show origin/main:docs/RESEARCH_LAB_NOTEBOOK.md` (branch-tip semantics, which read the post-merge notebook), `old` and `new` were identical (`added == ""`), causing a false negative.

**Evaluation of alternative baseline strategies.**
1. *Mixing `origin/main...HEAD` with `origin/main:<path>` (previous code):* Vulnerable to any advancement of `origin/main` between PR merge-ref creation and checkout.
2. *Naive `git merge-base origin/main HEAD` for both diff and file retrieval:* Works when `origin/main` advances via a **squash merge** $S$ (parent $B$), because $S$ and the PR synthetic merge commit $M_{\text{pr}}$ (parents $B, F$) share only $B$. However, it **fails after a normal (`--no-ff`) merge commit** $M_{\text{main}}$ (parents $B, F$), because both $B$ and the feature tip $F$ are common ancestors of $M_{\text{main}}$ and $M_{\text{pr}}$, so `git merge-base` returns $F$ (the feature branch tip) rather than the pre-merge base $B$. Comparing $M_{\text{pr}}$ against $F$ would either yield an empty diff (silently bypassing the gate) or compare the notebook against itself.
3. *Immutable event base SHA (`GITHUB_BASE_SHA`) + `refs/pull/<N>/merge` first-parent (`HEAD^1`) verification with `merge-base` fallback (selected):*
   - Pass `GITHUB_BASE_SHA: ${{ github.event.pull_request.base.sha }}` in `.github/workflows/research-notebook.yml` so CI supplies the immutable pre-merge base SHA from the PR event payload; fall back to `origin/<GITHUB_BASE_REF or main>` when unset.
   - In `resolve_base_commit()`, verify the target ref resolves to a valid commit object (`^{commit}`). Inspect `HEAD`'s parents (`git rev-list --parents -n 1 HEAD`). When `HEAD` is a two-parent PR synthetic merge commit `(P1, P2)` where `P1` (`HEAD^1`) is on the target base history (`is_ancestor(P1, target_ref)`) and `P2` (`HEAD^2`) is the PR head (`not is_ancestor(P2, P1)`), use `P1` directly as `base_commit`. Because commit parents are immutable in the Git object graph, `P1` remains the exact pre-merge `main` commit regardless of whether `origin/main` subsequently advances via squash merge or normal merge.
   - For single-parent branch checkouts (or feature branches that merged `main` into themselves), use `git merge-base <target_ref> HEAD`.
   - Use the single resolved `base_commit` for both `git diff --name-only --diff-filter=ACMR <base_commit> HEAD` and `git show <base_commit>:docs/RESEARCH_LAB_NOTEBOOK.md`.
   - Fail closed (exit code 2) if the target ref is missing/invalid or if `base_commit == head_sha`, preventing silent bypass when comparing an already-merged branch head against post-merge `origin/main` without a distinct pre-merge base.

**Implementation and synthetic Git-history regression tests.**
- Updated `.github/workflows/research-notebook.yml`, `scripts/check_research_notebook.py`, and `tests/test_research_notebook_gate.py`.
- Preserved the 5 existing unit tests and added 8 synthetic Git-history tests in `tests/test_research_notebook_gate.py` (13 total in module):
  1. Unmerged PR with genuine dated append passes (both branch checkout and `refs/pull/1/merge`).
  2. `refs/pull/1/merge` checkout after `origin/main` advances from a **squash merge** passes (both with and without `GITHUB_BASE_SHA`).
  3. `refs/pull/1/merge` checkout after `origin/main` advances from a **normal (`--no-ff`) merge commit** passes (verifying naive `merge-base` would have returned `feature_sha`, while `resolve_base_commit` returns `base_sha`).
  4. Research code change without a notebook append fails (exit code 1).
  5. Rewriting/deleting historical notebook content fails (exit code 1).
  6. Undated/malformed appended heading fails (exit code 1).
  7. Plain non-research documentation change (`README.md`, `docs/HANDOFF.md`) passes without requiring a notebook entry (exit code 0).
  8. Missing/invalid `GITHUB_BASE_SHA` or identical `base_commit == HEAD` fails closed (exit code 2).

**Exact commands and observed results.**
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 -m unittest discover -s tests -p test_research_notebook_gate.py -v`: 13/13 passed in 0.217s (exit 0).
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v`: 65/65 passed in 0.751s (exit 0).
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m scientific_experiment_selection doctor`: exit 0 (`scientific_runs: none`).
- `git diff --check`: exit 0.

**Limitations and boundaries.** CI quality-gate engineering only. No scientific code, dataset contracts, eligibility rules, labels, or decisions modified; no raw XLSX, `data/private/**`, or Exp5/Exp8 files accessed; no ML models trained. Next: open Draft PR against `main` and stop for ChatGPT review (do not mark ready-for-review or merge).


## Entry 029 — 2026-11-09 | Fix PR notebook gate false-pass when main advances between event base and synthetic merge checkout

**Owner, authority, and question.** Owner: Antigravity; reviewers: ChatGPT + researcher ([PR #26 review 5821207205](https://github.com/batuzunoglu/scientific-experiment-selection/pull/26#pullrequestreview-5821207205) and [Issue #24 comment 6731187621](https://github.com/batuzunoglu/scientific-experiment-selection/issues/24#issuecomment-6731187621)). Branch: `fix/notebook-gate-merge-race` (updating Draft PR #26 against `main` at `424ea813a9e96acd9085236054a903ffdb00a697`). Question: how do we prevent a false-pass in `scripts/check_research_notebook.py` when `main` advances from the event base `GITHUB_BASE_SHA = B` to a newer commit `N` (containing an unrelated notebook entry) *before* `refs/pull/<N>/merge` is checked out (`M = (N, F)`), while preserving the post-squash and post-normal merge race fixes from Entry 028?

**Reproduced blocking edge case (negative finding in commit `0879b7f`).** In commit `0879b7f1664b3dc5e4a18c07f1f559bec37673e0`, `resolve_base_commit()` selected the synthetic merge first parent `P1` (`parents[0]`) only when `is_ancestor(P1, target_ref)` was true. When `target_ref` was set to `GITHUB_BASE_SHA = B`, and another PR updated `main` from `B` to `N` (appending a legitimate unrelated notebook entry) before `actions/checkout@v4` fetched `refs/pull/<N>/merge`, GitHub's synthetic merge commit `M` had parents `(P1 = N, P2 = F)`. Because `N` is a descendant of `B` rather than an ancestor (`is_ancestor(N, B) == False`), `resolve_base_commit()` fell back to `git merge-base(B, M) == B`. Comparing `B -> M` included the unrelated `main` notebook append from `B -> N`, causing a feature branch `F` that modified research code *without* any notebook entry of its own to falsely pass the gate.

**Resolution and merge-shape verification.**
1. Added `same_base_history(commit_a, commit_b)` in `scripts/check_research_notebook.py` (`is_ancestor(commit_a, commit_b) or is_ancestor(commit_b, commit_a)`).
2. In `resolve_base_commit()`, when `HEAD` is a two-parent PR synthetic merge commit `(P1, P2)`, select `P1` (`parents[0]`) when `P1` and `target_ref` belong to the same base-history line in **either direction** (`same_base_history(parents[0], target_ref)`), `P2` is not an ancestor of `P1` (`not is_ancestor(parents[1], parents[0])`), and (when `GITHUB_HEAD_SHA` is supplied) `HEAD` descends from `GITHUB_HEAD_SHA` with `P2` descending from `GITHUB_HEAD_SHA` and `P1` not descending from `GITHUB_HEAD_SHA`.
3. Passed `GITHUB_HEAD_SHA: ${{ github.event.pull_request.head.sha }}` alongside `GITHUB_BASE_SHA` in `.github/workflows/research-notebook.yml`, failing closed (exit code 2) if either SHA is invalid or not in `HEAD`'s ancestry.
4. Added two end-to-end synthetic Git-history regression tests in `tests/test_research_notebook_gate.py` (plus invalid `GITHUB_HEAD_SHA` fail-closed verification in `test_git_missing_or_identical_base_fails_closed`, bringing the module to 15 tests and the full suite to 67 tests):
   - `test_git_pr_merge_ref_rejects_missing_entry_when_main_advances_after_event_base`: models `B -> N` (with unrelated Entry 002 on `main`), `B -> F` (research code change in `scientific_experiment_selection/model.py` without any notebook entry), and synthetic PR merge `M = (N, F)` under `GITHUB_BASE_SHA = B`. Verifies `resolve_base_commit() == N` and `check_repo() == 1` (`require an appended`), not `0`.
   - `test_git_pr_merge_ref_passes_when_main_advances_after_event_base_and_pr_appends_own_entry`: positive counterpart with the same topology where `F` genuinely appends its own dated Entry 003; verifies `resolve_base_commit() == N` and `check_repo() == 0`.

**Exact commands and observed results.**
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 -m unittest discover -s tests -p test_research_notebook_gate.py -v`: 15/15 passed in 0.317s (exit 0).
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v`: 67/67 passed in 0.819s (exit 0).
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m scientific_experiment_selection doctor`: exit 0 (`scientific_runs: none`).
- `git diff --check`: exit 0.

**Limitations and boundaries.** CI quality-gate engineering only within the same five-file scope. Entry 028 preserved unchanged; no scientific code, dataset contracts, eligibility rules, labels, or decisions modified; no raw XLSX, `data/private/**`, or Exp5/Exp8 files accessed; no ML models trained. Next: push to Draft PR #26 and stop for ChatGPT review (keep Draft and unmerged).

## Entry 030 — 2026-11-09 | Synthetic-only next-experiment selection MVP

**Owner, question and authority.** Codex implements Issue #27; scientific reviewers
ChatGPT + researcher. Read project/agent workflow, binding D-012/D-016/D-017/D-019/
D-020, notebook and Issue #21 discussion. Researcher approved direction (TFA versus
non-TFA, selection of conditions under budget) and explicitly requested this
synthetic-only scaffold, not real-data fitting. Dedicated branch
`feature/synthetic-experiment-selection-mvp` starts at exact approved main base
`aaf8ca8`. No concurrent writing agent or private-source access.

**Scientific explanation / alternatives.** A next-measurement policy must act before
knowing the measured spectrum. Random and nominal design coverage need prospective
settings only; ordinary uncertainty on hidden candidate spectra would peek. Implemented
Random and elementary factor-level coverage, with a refusing uncertainty stub until
budgeted screening or validated surrogate information gets scientific approval.
Selectors receive designs/acquisition metadata/budget only, never oracle outcomes
or holdout scores. No decision-register, spectral formula or scientific label changes.

**Implementation choices for review.** `selection.py` has frozen synthetic candidate,
replicate/group/scenario/budget contracts, one-shot oracle, selector/model protocols,
seeded Random, deterministic greedy nominal-level novelty (ID tie break), sequential
whole-condition acquisitions and separate fixed evaluator. Integer positive costs
are synthetic units; zero budget records baseline only. Conditions, not technical
wells, are the acquisition unit. Initial/acquisition/holdout group IDs are disjoint.
Training hooks receive grouped outcomes and per-well weights with equal group totals;
that engineering normalization does not freeze a real estimator protocol. A fake
spectrum-agnostic weighted-mean adapter exercises fit/predict only. Evaluator predicts
on a deep copy so ordinary predict mutations do not feed evaluation data back to
learner state; no evaluator result reaches selector inputs. Curves/logs record
budget, seed, actions and condition-equal toy accuracy from zero acquisitions.

`selection_demo.py` builds only fabricated synthetic constants; paired runs use
identical initial/pool/holdout, cost schedule, budget and fresh policies/adapters.
`docs/SELECTION_MVP.md` specifies architecture, access boundaries, DoE rule, weight
convention and caveats; a short implementation plan accompanies it. No data readers,
real models, runtime dependencies or feature framework added.

**Observed executions / negative evidence.** New test module failed initially
because selection.py did not exist. After implementation, 19 synthetic test methods
cover immutability, unique/disjoint groups, no peeking, invalid/duplicate/holdout
selection, one-shot whole-group reveal order, positive/zero/insufficient budgets,
equal group totals, run/order determinism, seed and actual-cost logging, fixed
holdout isolation, counterfactual outcome invariance and uncertainty refusal.
`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -p test_selection.py -v`
passed 19 tests. Demo command
`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m scientific_experiment_selection.selection_demo --seed 7 --budget 3`
ran successfully with three one-unit acquisitions and a zero-acquisition starting
point per method. These are synthetic software demonstrations, not measured
experimental performance or a calibrated chemical simulator. Full-suite/gate/privacy
verification recorded below before publication. Python 3.12.14, standard library,
explicit demo seed 7 (other synthetic seeds in tests), no stochastic real experiment.

**Limits / next review.** Greedy coverage is not optimal experimental design;
uncertainty remains nonexecuting. Canonical group IDs must truthfully represent
shared preparations; alias detection/physical independence is not established.
Pure Python boundaries are not a sandbox against malicious introspection/global
state or externally captured oracle objects. Returned curves can only remain a
valid evaluation if not reused for tuning. Adapters must support deepcopy; no
laboratory transactions/recovery. Integer costs, fake model and toy diagnostic are
engineering choices, not frozen real benchmark settings. No Exp3/5/8 files,
private manifests, spectra or measured outcomes accessed, no real models fitted,
no preprocessing change or real benchmark result claimed. Safe code/synthetic tests/
docs Draft PR only; stop for ChatGPT/researcher review, no ready/merge/training.

**Final local verification.** Full command
`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v`
passed **86/86 tests** (67 prior + 19 new), exit 0. Final demo was repeated twice
with seed 7/budget 3; stdout byte-identical, both methods have cumulative cost points
0/1/2/3 and three distinct condition acquisitions. No effectiveness comparison is
inferred from the fake adapter's toy scores. `git diff --check` passed. Safe eight-file
code/test/docs scope only, prior notebook/handoff/learning bytes preserved, decision
register unchanged. Before Draft publication, exact staged allowlist/full diff and
secret/path/data exclusion audit must pass; actual PR/CI outcome will be reported
in the PR handoff after observation. No model or real-data access authorization.

## Entry 031 — 2026-11-09 | Synthetic Logistic Regression NES integration

**Owner/authority.** Codex, Issue #29; scientific reviewers ChatGPT + researcher.
Read AGENTS/workflow, required decisions and latest Issue #21 approvals (6749253141,
6749392851, 6749605069). Dedicated `feature/synthetic-logistic-nes` from latest main
`861e07e` after PR #28. Approval covers the synthetic implementation and Draft PR,
not real measured-data access/fitting, eligibility certification or merge.

**Question/rationale.** Exercise the approved binary learner, train-only weighting/
scaling, fixed acquisition/evaluation split and condition-aware metrics with existing
Random/DoE engine. Unlike the fake mean adapter, optional scikit-learn Logistic
Regression learns only from fabricated spectral arrays. Preserve all four planned
representations; start B Raw/Compact8, no blank/baseline/area correction in B.
Standard-library scaffold remains usable without optional ML libraries.

**Implementation.** New public nominal-protocol/synthetic generator/metric module,
lazy optional LR adapter, paired demonstration and 16 synthetic tests. Engine gains
an explicit condition-balanced evaluation mode, preserving default accuracy behavior
and oracle/selector/budget/holdout guards. Optional requirements pin numpy 2.2.6,
scipy 1.15.3, scikit-learn 1.7.2, joblib 1.5.2 and threadpoolctl 3.6.0. Dedicated
CI installs/verifies pins before full tests/demo; old standard-library job unchanged.
No spectral formula, decision-register, historical eligibility or source-flag edits.

Approved constraints: binary TFA=1/other=0, LR L2/C=1.0/class_weight=None; weighted
training-only StandardScaler and condition-equal fitting. Fixed engineering solver
settings for review: lbfgs/max_iter=5000/random_state=0/tol=1e-4/intercept=True,
no warm start, native thread limit 1. No hyperparameter search. Every acquisition
recomputes per-well N/(G*n_group), fits a fresh scaler and classifier on initial+
already acquired whole groups only, and logs training provenance/convergence.
A feature/convergence failure aborts without dropping samples or changing recipe.

**Split/evaluation.** The public six-holdout/twelve-acquisition nominal assignment
from Issue #21 is encoded and validated before the demo, using synthetic prefixes
and fabricated analytic Gaussian curves only. Initial fixture has 18 groups/70
rows; acquisition 12/35; fixed evaluator 6/18. These illustrate public design counts,
not a private manifest or real-world preparation certification. Each class recall
averages correctness within conditions first, then equally over same-label conditions;
BA is mean sensitivity/specificity. Missing class is an error, not a fabricated
score. Every curve includes all costs 0–12, with whole-condition unit acquisition
cost. Evaluator uses a deep-copied fitted model; no scores/features enter selectors.
Uncertainty remains blocked. D-019 LOGO is a separate protocol, not run here.

**Exact commands / observed results.** Full reproducible installation/demo/test
commands, model details, exact synthetic curves and caveats are in
`docs/SYNTHETIC_LOGISTIC_NES.md`. Executed:
- `uv pip install --python .venv/bin/python -r requirements/logistic.txt`: exact five
  optional packages installed; no real datasets or models downloaded.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -p test_logistic_nes.py -v`:
  16 passed. Initial missing-module failure preceded implementation; negative tests
  include convergence and bad-transform errors as expected failure cases.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v`:
  102 passed (86 existing + 16 new), no skips with optional dependencies installed.
- In a clean venv created with `venv.EnvBuilder(with_pip=False)`, same unittest
  arguments passed all available tests: 102 run, 10 ML-dependent tests skipped.
- Full B-arm `demonstrate()` default (equivalent to
  `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m scientific_experiment_selection.logistic_demo --arm B --budget 12 --seeds 7 11 19`)
  completed four runs, each with 13 scaler/classifier fits (baseline+12 acquisitions).

**Synthetic observations, not chemical results.** All four BA curves start at 0.5
and end at 1.0. For seeds 7/11/19 and DoE respectively, BA remains 0.5 until cost
6/4/1/6 and then is 1.0; every checkpoint and seed is retained in the report.
Specificity stays 1.0; sensitivity changes from 0 to 1. These are computations on
one predeclared fabricated fixture, not proof of laboratory gains or a winning
selector. Generator constants were not changed to improve held-out scores.
The one positive evaluator condition creates severe condition-level uncertainty.

**Limits/next.** No real Exp3/5/8 files, private manifests, experimental spectra,
source labels or outcomes accessed; no actual-spectra fitting/metrics, new chemical
claims or benchmark tuning. Pure Python boundaries assume trusted adapters/canonical
IDs and cannot sandbox malicious introspection/global state. Optional pins constrain
reproducibility; other platforms need independent numerical checks. All four arms
are supported/tested, but only B budget curves reported, with no arm selection by
holdout score. Separate real access/eligibility/fitting and future Exp8 audit gates
remain. After final notebook/privacy/whitespace checks, open Draft only and stop
for ChatGPT/researcher scientific and code review.

**Final local verification.** Exact documented B-arm CLI executed twice with
--budget 12 --seeds 7 11 19; stdout byte-identical and every run contains cost
checkpoints 0–12 and 13 refits. Final full suite 102/102 passed after adding explicit
weighted-scaler variance verification; no skips with pinned dependencies installed.
Whitespace passed. Publication scope is 11 public code/test/workflow/requirements/
documentation files only; no raw/private artifacts. Prior notebook/handoff bytes
must remain intact; decisions, spectral formulas and standard-library fake demo
unchanged. Complete staged privacy/credential/path audit and notebook gate precede
Draft handoff. CI/PR outcome will be reported after actual observation, not assumed.

## Entry 032 — 2026-11-09 | Issue #31 existing-label to raw-column consistency check

**Owner/scope.** Codex; reviewers researcher + ChatGPT. Read updated Issue #31,
its supplemental comment, Issue #21 approvals and the required project/agent/source
reports. Latest main after PR #30, base `5ae57fb`; dedicated branch
`feature/exp3-exp5-raw-label-join`. Authorized bounded read-only join of the existing
mapping to Exp3/5 raw columns, not label reconstruction, fitting or Exp8 access.

**Reference / alternative.** Three preferred source options (compact attachment,
original all-wells and supplemental exact supervised-classification workbook) were
absent in the documented local source folder. Used the explicitly permitted existing
historical Step4 Well_Metadata fallback. No home crawl, source import or unnecessary
historical archaeology. Only that metadata sheet was parsed, not prediction/score
sheets. Existing labels/roles were the reference; no spectral shape inferred chemistry.
This does not independently certify the exact historical fitted y-vector lineage
or wet-lab identities. The source's historical assertions remain assertions.

**Implementation and actual result.** Small standard-library join module keyed by
experiment and physical well, with approved analysis-only exclusions, frozen 12/6
Exp5 role assignment, raw hash/header/grid/finite-176-point/presence checks and
metadata claim/group/role checks. Original source labels/QC and eligibility flags
not edited; no model-use flag used alone for inclusion. Read-only checks passed:
**70 training / 35 acquisition / 18 holdout / 3 excluded**, 123 included columns
matched, group counts 18/12/6, **zero mismatch categories**. Source bytes unchanged.
No per-well report, private digest/path, label map or raw/feature arrays exported.
Having passed the bounded join, source investigation stopped as instructed.

**Commands and software evidence.** Exact redacted CLI, source-resolution wrapper,
source description, limitations and full test commands in RAW_LABEL_JOIN_AUDIT.md.
Actual join CLI exited 0. New suite command
`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -p test_raw_label_join.py -v`
passed 7 synthetic tests. Full
`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v`
passed 109 tests (102 existing + 7 new). Initial missing-module failure preceded
implementation. Negative tests cover schema/provenance/join/role failures and
redaction using fabricated workbooks only. Python 3.12.14, no new dependency/seed.

**Status / limits / next.** Observed file/metadata consistency, not new measured or
simulated chemical results. No actual-spectrum model fitting, metrics, preprocessing
or held-out outcome selection. No Exp8 workbook/row inspection. Labels are the
researcher-endorsed provisional analytical reference, not newly physically verified.
No original source, exclusion, formula, model protocol or scientific decision changes.
Five safe code/test/doc files only for Draft review after staged privacy/notebook/
whitespace checks; prior entries preserved. Next researcher + ChatGPT reviews the
aggregate join and then separately decides on actual Exp3/Exp5 pilot fitting.

## Entry 033 — 2026-11-09 | Archive researcher Exp3–Exp8 label master privately, register checksum publicly

**Question and authorization.** Researcher uploaded `CeARS_All_Experiments_Exp3_to_Exp8_Well_Label_Master(1).xlsx` and asked to preserve it for future experiment work, explicitly deferring supervised model fitting. The GitHub repository is public, and the existing project workflow protects provisional well-level mappings/private data. Therefore the original workbook was saved **unchanged in private ChatGPT File Library**, while the public GitHub change is **only a safe locator/checksum register**; do not mistake the latter for a copy of the workbook or a link accessible to Codex.

**Evidence and verification.** File SHA-256 `68cf034687f167fac1c5b881c95a140e87b33cdf8b61ef75db839f1b4c556761`, 164,473 bytes. Imported the uploaded workbook read-only: 10 sheets, including `ALL_WELLS` with 576 records (96 per experiment Exp3–Exp8). Compared 288 overlapping Exp3/Exp5/Exp8 source rows with the earlier uploaded combined mapping on 23 common fields: zero discrepancies. Compared 123 currently included Exp3/Exp5 pilot rows with the saved private pilot mapping on well/condition/replicate and QC/presence fields: zero discrepancies. These checks compare **source assertions**, not independently confirmed preparation chemistry. No UV–Vis model fit, feature extraction, experimental measurements, tuning or Exp8 training occurred.

**Storage and safeguards.** Private archive: `/Scientific_Experiment_Selection/CeARS_All_Experiments_Exp3_to_Exp8_Well_Label_Master_original.xlsx`. Existing private reference: `/Scientific_Experiment_Selection/Exp3_Exp5_Pilot_Label_Map.xlsx`. New public register: `docs/EXPERIMENT_LABEL_MASTER_REGISTER.md`; no actual well-level master, private manifests or raw spectra included in the public repository. Archive may contain Exp8 labels but **Exp8 remains locked and unused**. `verification_status=Verified` belongs to the supplied workbook and is not a new independent physical verification claim.

**Next step/permission.** Resume from the verified Exp3 70 / Exp5 acquisition 35 / Exp5 fixed holdout 18 pilot boundary. When the researcher later expressly authorizes actual-spectra fitting, supply/copy the verified private dataset into Codex's offline controlled workspace, validate file SHA-256, obey the frozen group split and provenance/exclusion rules, and do not commit source workbooks to public GitHub. No current model-training or public-release authorization is inferred from this archival request. Documentation-only Draft PR awaits review/merge.

## Entry 034 — 2026-11-09 | Issue #34 controlled measured Exp3→Exp5 NES pilot

**Owner/question/authority.** Codex; scientific and code reviewers researcher +
ChatGPT. Read Issue #34 and latest Issue #21 approval 6752036077, AGENTS/workflow,
charter, decisions, notebook/handoff, prior join audit and synthetic LR protocol.
Dedicated branch `feature/measured-exp3-exp5-pilot`, latest main `8beacead30c6fd9e33ccaf7454f67fed46ddd0cb`
after reviewed PR #32. Narrow authorization is actual local retrospective binary
TFA/non-TFA fitting/evaluation on the previously validated Exp3/5 mapping, followed
by safe Draft publication and review. No new scientific decision or merge authority.
Entry 033 is reserved for the separate optional archival documentation PR; its
branch/register is untouched. All earlier notebook entries remain byte-for-byte.

**Design/alternatives/why.** Issue #34 explicitly requires a measured-specific
loader/adapter rather than weakening synthetic guards or misnaming actual batches
as synthetic. Reused the read-only raw/join checks, frozen feature functions,
existing Random/DoE selectors and budget state. Extracted only numeric weighted LR
fit and condition-score arithmetic for shared use, retaining synthetic wrapper
validation. No spectral formula, split, reward, label, source flag, model setting,
seed or exclusion changed. Required exact frozen 70/35/18 counts, 18/12/6 groups,
three exclusions, source claims/checksums/grid and complete transforms before fit.
No label archaeology or fresh reconstruction. Known audited Step4 metadata remains
the existing local reference, distinct from independent physical verification.

**Approved scientific recipe.** B Raw/Compact8 first; A raw/full, C area/full and D
area/Compact8 subsequently, with identical roles and fixed parameters. Fresh weighted
StandardScaler + L2 LR C=1, class_weight=None, lbfgs, max_iter=5000, tol=1e-4,
random_state=0, fit_intercept=True, warm_start=False and existing exact dependency
pins. Both fit steps use `N/(G*n_group)`, recomputed after each complete condition.
Random seeds 7/11/19 and deterministic nominal DoE, checkpoints/cost 0–12, one
whole condition per proxy unit. DoE novelty is within acquisition history only.
Evaluator predicts on copied models, averages well correctness within condition
then within class, and records BA/sensitivity/specificity privately. No evaluator
feedback reaches selectors/scaling/weighting or method choice.

**Observed actual measured-data execution, separate from synthetic tests.** Ran
one local B-first then A/C/D protocol. CLI exit 0, 16 full trajectories and **208
fresh converged fits**. All **123 included wells** transformed in each arm. No
additional exclusions or source edits; before/after source hashes unchanged. Private
artifact consistency checks passed: 13 checkpoints/run, 12 unique acquisitions,
paired orders across representations, 70 initial and 105 final training wells,
identical per-arm baseline/final metrics across policies and correct BA arithmetic.
These are actual computations on previously measured spectra, not new physical
experiments, a calibrated simulation or evidence of policy superiority. Complete
measured trajectories and all models/predictions remain private; no real metric
values, spectra, per-well map or source digest/location are published in this entry.

**Exact commands / evidence.** Runnable source-variable CLI and full protocol are
in MEASURED_PILOT.md. Actual local wrapper resolved only the two documented roots
and exact prior Step4 relative location; no home search or Exp8 open. Private
reproduction record retains resolved interpreter/argv/environment, hashes, code
hashes, versions, authorization and input mapping. Private aggregate REVIEW.md
contains every arm/policy/seed BA, sensitivity and specificity checkpoint without
per-well exports; detailed JSON and 208 fitted checkpoints remain ignored locally.
`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v`
initially passed **121/121** after implementation (109 prior + 12 new). Final checks
are appended below after observation. New tests use analytic synthetic spectra and
fabricated workbook mappings only. Initial new-module import failure preceded code.
A separate no-ML run exposed one test assertion invoking the optional adapter without
dependencies; guarded that assertion on ML availability, leaving implementation and
measured execution unchanged. Clean standard-library command
`PYTHONDONTWRITEBYTECODE=1 /tmp/issue34-stdlib-env/bin/python -m unittest discover -s tests -v`
passed **121 tests, 16 optional ML skips**. No actual data fitting in public CI.

**Limitations/next decision.** Historical labels remain researcher-endorsed
provisional analytical references, not independently proven physical solutions;
source authorization/verification assertions remain unchanged and pilot authority
is separate. Exp5 is historically exposed and retrospective, with only one positive
evaluator condition; correlated technical wells do not give independent conditions
or confidence/generalization guarantees. Budget is a proxy, not measured laboratory
cost. No holdout tuning, uncertainty policy, LOGO task, Exp8 access or private GitHub
upload. Trusted Python interfaces are not a hostile-code security sandbox. Publish
safe code/synthetic tests/method docs only after final privacy, notebook and tests;
open Draft and stop for ChatGPT/researcher review of both code and private aggregate
trajectories. Do not merge or choose a best arm/seed/checkpoint using this holdout.

**Final local verification.** Full optional-ML suite after the test-only portability
correction: **121 tests in 19.257s, OK, exit 0**, no skips. Clean standard-library
suite: **121 tests in 1.559s, OK (skipped=16), exit 0**. `git diff --check` exited 0;
byte-prefix checks against origin/main confirmed all prior notebook/HANDOFF text
preserved and `valid_append` accepted the dated entry. Measured implementation code
is unchanged from the recorded actual execution. Eight-file public allowlist and
staged privacy check precede feature-branch commit; GitHub notebook/ML CI outcomes
will be reported only after observation. No merge.

## Entry 035 — 2026-11-09 | Authorized sanitized measured-results publication

**Question/owner/approval.** Owner Codex; reviewers researcher + ChatGPT. The latest
researcher instruction on PR #35 (comment 6753082959) explicitly authorizes public
aggregate measured performance so ChatGPT can review complete trajectories directly
in GitHub. This supersedes Entry 034's private-only **score reporting** boundary;
it does not authorize private inputs/outputs, new fitting, tuning, label changes,
Exp8 access or merge. Read the full instruction and preceding scientific review.
Continue the existing feature branch, preserving all prior notebook entries. PR
#33's separate Entry 033 remains on its untouched branch; future authorized notebook
reconciliation must retain both histories before any merge.

**Alternatives/why.** Copying the private report wholesale was rejected by the
instruction. Implemented an explicit deterministic allowlist exporter that reads
only the completed aggregate REVIEW.md and run summary, constructs static arm/
representation/policy/seed labels and numeric checkpoint scores, and discards all
private prose and non-score fields. Published both human-readable
MEASURED_PILOT_RESULTS.md and machine-readable aggregate JSON for review/reuse.
Six decimal places match the original report; the full-precision run summary is
rounded to that precision for comparison, without rerunning any model. DoE's
runner name `coverage` is displayed as DoE/nominal coverage; deterministic seed is
JSON null. Selected-condition sequences are intentionally omitted as unnecessary.
No private file was copied wholesale; no requested aggregate artifact was omitted.

**Observed measured results (existing run, not synthetic).** Published all **16
trajectories × 13 checkpoints**, with acquired condition count, cumulative proxy
cost, BA, sensitivity and specificity. All B and D checkpoints have BA 0.500000,
sensitivity 0.000000 and specificity 1.000000. A's common baseline/final BA is
0.933333/0.833333; C's is 0.900000/0.600000. All intermediate fluctuations and all
three Random seeds plus DoE are retained in the result files. These are descriptive
retrospective measured Exp3→Exp5 model results, not new physical experiments or
independent validation. No best arm/policy/seed/checkpoint selected or model retuned.

**Validation and runnable record.** The exporter verifies each of **624 metric
values** against both private originals; exit 0 for export and subsequent --check,
reporting 16 trajectories / 208 checkpoints / status verified. It fails closed on
missing/duplicate/unknown trajectories, invalid curve keys, scores outside [0,1],
nonfinite or boolean scores, mismatched/missing checkpoints/costs, BA arithmetic
inconsistency (six-decimal tolerance), source/report disagreement and per-arm
baseline/final inconsistency. Source/output aliases and hardlinks are rejected;
private source hashes are compared internally, never published. Independent byte
integrity checks cover the entire existing private run directory before/after.
Exact local source-variable commands (values remain outside Git):

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m scientific_experiment_selection.pilot_results_export --review "$PRIVATE_REVIEW" --summary "$PRIVATE_SUMMARY" --markdown docs/MEASURED_PILOT_RESULTS.md --json docs/results/exp3-exp5-nes-2026-11-09-aggregate.json
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m scientific_experiment_selection.pilot_results_export --review "$PRIVATE_REVIEW" --summary "$PRIVATE_SUMMARY" --markdown docs/MEASURED_PILOT_RESULTS.md --json docs/results/exp3-exp5-nes-2026-11-09-aggregate.json --check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -p test_pilot_results_export.py -v
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 /tmp/issue34-stdlib-env/bin/python -m unittest discover -s tests -v
git diff --check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python scripts/check_research_notebook.py
```

**Synthetic software tests.** Six new tests use fabricated aggregate trajectories
and privacy canaries only, not measured scores or private inputs. Initial missing-
module failure preceded implementation; the first parser run caught the Markdown
separator being mistaken for a numeric row. A separate failing hardlink test led
to rejecting inode aliases before writing. All six targeted tests subsequently
passed. Public Actions runs only synthetic software tests, never private-source
export or measured fitting. Final full-suite and publication checks follow below
once observed.

**Limitations/next.** Labels remain provisional; the 70/35/18 fixed eligibility and
condition-equal scoring are unchanged. Exp5 is historically exposed; its sole
positive evaluator condition TFA_10 and technical replicates do not establish
independent positive preparations, confidence or generalization. Cost is one proxy
unit per whole prepared condition, not measured money/time. Random and nominal DoE
are not model-adaptive or uncertainty selectors. Numerical outcome review is still
pending, including negative/no-improvement results. Raw spectra, well-level labels/
predictions, feature matrices, fitted models, local paths and private hashes remain
excluded. Stop at Draft PR #35 for ChatGPT review; no merge or scientific changes.

**Final local verification.** Full pinned-ML suite: **127 tests in 19.063s, OK,
exit 0** (121 prior + six exporter tests, no skips). Clean standard-library suite:
**127 tests in 1.542s, OK (skipped=16), exit 0**. Final aggregate --check again
verified all 208 checkpoints/624 scores; `git diff --check` exited 0. Final staged
allowlist/privacy/source-integrity and appended-entry checks precede publication;
CI results will be reported on the PR after observation. No measured refitting.

## Entry 036 — 2026-11-09 | Independent numerical review, accepted retrospective record, and researcher pause

**Researcher instruction and status.** The researcher authorized integrating Draft PR #33 first and then PR #35 with necessary accurate scientific notes, while explicitly choosing to **review the existing results before initiating any next research step**. This is **not** authorization for a new experiment, model rerun, reweighting, feature tuning, holdout-guided selection, or use of Exp8.

**Independent review and evidence boundaries.** ChatGPT independently inspected the public measured-pilot results report and aggregate JSON at PR #35 head `606d0ad63e06d0b8ac851059ddf4253be0befc44`: all **16** A/B/C/D × Random(7/11/19)/DoE trajectories, all **208** cost checkpoints (0–12), and **624** reported BA/sensitivity/specificity values. Every Markdown row matched the corresponding published JSON value, without discrepancies; the BA identity and score bounds were coherent. Codex's private-original 624-value verification was reported, but the original private Ubuntu `REVIEW.md` and `summary.json` were **not independently accessed by ChatGPT**. GitHub CI at that reviewed head passed **127 software tests**, and notebook checks passed. These are retrospective **measured-spectra model calculations**, not new laboratory measurements.

**Observed fixed evaluator BA and TFA sensitivity:** A Raw/Full `k=0: 0.933333 / 1.000000`, `k=12: 0.833333 / 0.666667`; C Area/Full `k=0: 0.900000 / 1.000000`, `k=12: 0.600000 / 0.333333`; B Raw/Compact8 and D Area/Compact8 show `BA=0.500000, sensitivity=0, specificity=1.000000` at **every checkpoint for every predeclared selection strategy**. Additional acquired conditions did not produce a reliable monotone improvement on the fixed evaluator. A/C intermediate values depend on acquisition ordering, but **Random vs DoE superiority is not established** and no winner or best budget was selected. DoE is nominal coverage of acquisition history only and is **not** model-adaptive active learning.

**Critical interpretation limits.** Fixed evaluator has **one TFA-positive prepared condition** (three related technical wells) and five non-TFA conditions; one positive-well decision changes BA by about `1/6`. Historical Exp5 has already been explored; the evaluator is not pristine. Labels are researcher-endorsed provisional analyses, not independently confirmed physical preparation. Costs are proxy whole-condition units. The possible reasons for B/D failure or A/C degradation are **hypotheses** requiring separately authorized group-level diagnostics; they are not yet verified causes. The frozen results, including unfavorable runs, must be preserved without tuning to this evaluator.

**Version-control integration and future boundary.** PR #33's archive note **Entry 033** must remain before PR #35's Entries 034–035; the corresponding HANDOFF checkpoints are renumbered to prevent duplicate headings. The PR #35 branch is reconciled by preserving original content and joining the current `main` documentation branch. This Entry 036 captures independent scientific assessment before the authorized merge; neither scripts nor private artifacts or training inputs are changed by this entry. After final CI and merged-commit checks, **pause here for researcher review**. Potential future work such as Exp3 preparation-level leave-one-group-out assessment or training-only Compact8 diagnosis requires a fresh explicit decision; **Exp8 remains locked**.

## Entry 037 — 2026-11-10 | Publication figures and reproducibility archive of the measured pilot

**Question/owner/authority.** Owner Codex; scientific reviewers researcher + ChatGPT.
The researcher explicitly requested reporting/archival figures of the existing
measured Exp3–Exp5 pilot, with no new training, scientific-method changes or Exp8
access. GitHub confirms PR #33 and PR #35 merged into main; dedicated branch
`analysis/measured-pilot-paper-figures` starts at latest main
`cf0084fcc0b6ba4113edaab7e5c157d4db19a5e6`. Read the project/agent instructions,
charter, decisions, notebook/handoff, published results and actual implementation.
Latest prior notebook Entry 036 and all earlier entries are preserved. This reporting
instruction supersedes the pause only within this task, not for a next research phase.

**Source/evidence.** Sole main-figure data source:
`docs/results/exp3-exp5-nes-2026-11-09-aggregate.json`; SHA-256:
`3d0ebbb13632854b14ee4e97dabdcef305f06dca4ebd1246b621456ff55e767e`.
Before plotting, verified four arms, Random seeds 7/11/19, one deterministic DoE,
all budgets 0–12, **16 trajectories / 208 checkpoints / 624 score values**. Main
plotting imports no learner or private-source module. The CSV retains every source
JSON metric value through Decimal parsing/writing, with no added rounding. The
source JSON itself already has six-decimal reporting precision; no additional
measurement precision is inferred or recovered. Existing result files are unchanged.

**Reporting alternatives/why.** Use every observed checkpoint as a marker rather
than smoothed or interpolated curves. Different shapes, sizes and colorblind-friendly
colors expose coincident seeds; constant panels are annotated so B/D zero sensitivity
cannot disappear on the axis. Random mean and **sample SD (ddof=1, n=3)** are shown
as checkpoint-wise error bars, not a confidence interval or superiority test. No
smoothing, jitter, favorable budget/seed selection or band interpolation. Full
source CSV plus endpoint summary CSV/Markdown make the graphics reproducible. Delta
is paired final minus initial within each seed; descriptive arithmetic uses 50-digit
Decimal precision. Main PDFs are vector with embedded TrueType fonts; PNGs are
300 dpi, 3000×2340 pixels, all using the same four-panel A/B/C/D layout.

**Exact scripts/commands and outputs.** New main script:
`scripts/plot_measured_pilot_results.py`. Optional plotting dependencies are pinned
separately in `requirements/figures.txt`; existing ML pins are unchanged.

```bash
uv pip install --python .venv/bin/python -r requirements/figures.txt
PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR=/tmp/measured-pilot-mpl .venv/bin/python scripts/plot_measured_pilot_results.py
PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR=/tmp/measured-pilot-mpl .venv/bin/python -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 /tmp/issue34-stdlib-env/bin/python -m unittest discover -s tests -v
git diff --check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python scripts/check_research_notebook.py
```

The plotting command exited 0 with the validated 16/208/624 counts and source hash.
Files in `docs/figures/measured_pilot/`:
`figure_1_balanced_accuracy.png`, `figure_1_balanced_accuracy.pdf`,
`figure_2_tfa_sensitivity.png`, `figure_2_tfa_sensitivity.pdf`,
`figure_3_specificity.png`, `figure_3_specificity.pdf`, and `manifest.json`.
Numerical archive: `docs/results/measured_pilot_plot_data.csv`,
`docs/results/measured_pilot_summary.csv`, `docs/results/measured_pilot_summary.md`.
The manifest records public input/output hashes, software versions and plotting
conventions, without private provenance. MEASURED_PILOT_FIGURE_NOTES.md verifies
the model/formulas against source and gives captions, observations and limitations.

**Verified configuration/preprocessing.** Binary TFA=1 vs other single PFAS=0;
70 Exp3 training / 18 conditions, 35 Exp5 acquisition / 12 conditions, 18 Exp5 fixed
evaluator / six conditions, three existing exclusions. L2 LR C=1, class_weight=None,
lbfgs, max_iter=5000, tol=1e-4, fit_intercept=True, random_state=0, warm_start=False.
Fresh StandardScaler and LR were fitted at every historical checkpoint with the
same recomputed condition-equal weights N/(G*n_group), training-only scaler fitting,
and native thread limit one. No fit is repeated for these figures. Spectral
representations are A Raw/Full, B Raw/Compact8, C Area/Full, D Area/Compact8; Area is
the positive 380–580 nm trapezoid applied to the full 350:2:700 grid. Compact8's exact
ordered amplitudes/ratio, discrete centroid/spread, absolute derivative area,
derivative at 450 and unsmoothed 440–480 slope formulas are recorded in the notes.
SG derivative is window15/poly2/deriv1/delta2 with interpolated edges. Feature
standardization is across training examples, **not** spectral baseline correction.
Source confirms no Ce–ARS blank subtraction or 650–700 nm offset correction.

**Observed retrospective results.** A and C differ and fluctuate by acquisition
order; BA changes from 0.933333→0.833333 (A) and 0.900000→0.600000 (C). B and D have
BA0.5, TFA sensitivity0 and specificity1 throughout every recorded trajectory.
A/C sensitivity declines to 0.666667/0.333333 from 1.0; specificity changes to
1.0/0.866667 from 0.866667/0.8. There is no consistent monotonic gain with
acquisition and no Random/DoE superiority claim. These are existing measured-spectra
model calculations, separate from synthetic test outcomes and not new wet-lab data.

**Saved supplementary diagnostics.** Existing local artifacts contain grouped
holdout predictions and saved model coefficients at 208 checkpoints. The optional
`scripts/inspect_measured_pilot_artifacts.py` read only those known files and generated
two **private-only** supplementary figures (condition-level correctness and existing
coefficient norms, PNG/PDF). It calls no fit, predict, transform or spectral routine.
Source pickles used a CLI `__main__` class name; a synthetic regression test reproduced
the loading failure and a narrow class-name compatibility mapping restores existing
state without rewriting artifacts. No new coefficients or predictions were computed.
No saved Compact8 training/holdout matrices were present; matrix diagnostics remain
unavailable, with no substitute feature computation from raw scenario records.
Original private input bytes remain unchanged; all sensitive diagnostic outputs
stay in ignored private storage and are excluded from GitHub.

Optional command (variables configured privately, never logged):

```bash
PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR=/tmp/measured-pilot-mpl .venv/bin/python -m scripts.inspect_measured_pilot_artifacts --source "$PRIVATE_RUN" --output "$PRIVATE_DIAGNOSTICS" --inspect-trusted-pickles
```

**Software/visual verification.** Initial missing-module tests preceded each new
implementation. Nine new reporting/diagnostic tests cover strict public schema,
16/208/624 retention, every budget, exact CSV round-trip, sample SD, generated PNG/PDF
files, axis/marker conventions, reporting's blocked learner imports, private output
restrictions and CLI-pickle compatibility without fit/predict. PDF inspection found
that save-time font settings had fallen outside the style context; a failing font
regression test preceded the fix, now requiring embedded TrueType and no raster
image objects. All three final PNGs and all three rendered PDFs were visually
inspected; zero-valued markers and all labels are visible. Final full-suite,
repeat-generation, privacy, append-only and CI observations follow after execution.

**Limits/next.** One positive fixed evaluator condition TFA_10, three related
technical wells, historical Exp5 exposure, provisional physical labels and proxy
whole-condition costs remain. Three Random seeds describe order variability, not
independent preparation/batch evidence. No chemistry or unseen-batch generalization
claim; saved coefficient norms cannot establish a causal Compact8 failure mechanism.
Reporting scripts performed zero model fit/refit/predict calls and accessed no Exp8.
The full existing test suite exercises synthetic fits only. No preprocessing,
labels, model settings or historical results changed; no alternate classifier or
new research phase. Open Draft PR and stop for ChatGPT scientific/code review,
without merge. Full publication captions are archived below as well as in the notes.

**Archived figure captions.**

Figure 1 — Balanced Accuracy Learning Curves. Retrospective measured Exp3→Exp5 condition-aware Balanced Accuracy
versus acquired experimental conditions for (a) A Raw/Full, (b) B Raw/Compact8,
(c) C Area/Full and (d) D Area/Compact8. Each marker is an observed checkpoint from
the frozen pilot: three Random acquisition seeds, their descriptive mean ± sample
SD (n=3, ddof=1), and deterministic nominal-coverage DoE. One proxy cost unit
acquires a complete condition; every run retains budgets 0–12. No interpolation,
smoothing or favorable-run selection is applied. Error bars are not confidence
intervals. The same fixed, historically exposed Exp5 evaluator and provisional
labels are used throughout; these results do not establish policy superiority.

Figure 2 — TFA Sensitivity Learning Curves. TFA sensitivity on the fixed Exp5 evaluator across the same complete
acquisition trajectories, panel order, markers, proxy costs and descriptive Random
mean ± sample SD as Figure 1. No new model calculations are performed for this
figure; it displays the recorded checkpoint sensitivities. Compact8 zero-sensitivity
panels retain the zero-valued markers and an explicit coincidence annotation.
The evaluator contains one positive prepared condition with three technical wells,
so these values provide limited independent positive-condition evidence.

Figure 3 — Specificity Learning Curves. Non-TFA specificity on the same five fixed negative Exp5 condition
groups across all 16 acquisition trajectories, with the same panels and plotting
conventions as Figures 1–2. Within-condition technical-well correctness is averaged
first, followed by the mean across negative conditions. Markers retain every
budget; black error bars describe variation among three Random seeds and are not
confidence intervals. DoE is deterministic nominal coverage, not active learning.

**Final local outcomes.** Full optional-ML/plotting suite: **136 tests in 20.525s,
OK, exit 0** (127 prior + nine reporting/diagnostic tests). Clean standard-library
suite: **136 tests in 1.559s, OK (skipped=18), exit 0** (16 optional ML tests and
two optional Matplotlib tests). A second full figure/table generation into temporary
public-only directories was byte-identical, including all PNGs/PDFs and manifest.
CSV equality tests checked all624 scores. Source JSON SHA and original private-run
file hashes are unchanged; notebook and HANDOFF retain the complete byte-prefix
from main. Poppler-rendered PDFs and PNGs passed visual review; `pdffonts` confirms
embedded CID TrueType, and tests reject Type3/raster-image PDF objects. Whitespace
and final staged privacy/notebook checks precede commit; CI outcomes will be posted
on the Draft after observation. No new measured model fit or Exp8 access.

**Post-staging format check.** Git whitespace validation exposed the CSV writer's
default CRLF terminators. A failing line-ending regression assertion preceded
switching both CSV writers to explicit LF; no numeric value changed. Regenerated
public figures/tables and their checksums, then repeated generation byte-identically.
Final full suite: **136 tests in 20.800s, OK**; clean stdlib: **136 in 1.539s,
OK (skipped=18)**. `git diff --check` now exits 0. Original public JSON/private
inputs remain unchanged. Publication remains limited to the 19-file reporting
allowlist, with final staged checks and Draft CI required before handoff.

## Entry 038 — 2026-11-10 — Current NES direction and README status correction

**Question.** How should the project-facing README and prior Issue #36 reflect the latest researcher-directed change after merged PR #37, without pretending a new algorithm or independent validation exists?

**Existing evidence reviewed.** The main branch at `97631dc8cf001a4a4b8a5624616a74fee8f85132` includes merged PRs #33/#35/#37. Current `selection.py` has Random, nominal-coverage and a rejecting UncertaintySelector stub. `measured_pilot.py` permits only frozen Random/coverage. Public `MEASURED_PILOT_RESULTS.md` and `MEASURED_PILOT_FIGURE_NOTES.md` report 16 trajectories, 208 fit checkpoints, 624 metric values, and B/D zero sensitivity. Exp5 has one positive evaluation condition; prior exposure and provisional labels remain limitations.

**Researcher direction / decision.** Continue with Logistic Regression as primary model family; defer the proposed Compact8 1-NN comparison. Preserve historical unfavorable results. Explain Random/coverage, budgets, leakage and possible adaptive algorithms before making another modeling decision. Correct outdated README's 'zero empirical results' claim. **Not approved:** fixing Raw/Full A as sole representation; starting uncertainty/EIG/RL/surrogate implementation; real-data refitting, new physical experiments, Exp5 test-driven tuning, or Exp8 access.

**Alternatives considered.** (1) Execute old Issue #36's LOGO 1-NN comparison (declined/deferred for the immediate phase); (2) directly implement adaptive acquisition (premature until inputs, information costs and evaluation protocol are approved); (3) document current capability and hold method choices for discussion (selected).

**Actions / exact scope.** Documentation-only README replacement and append-only decision/notebook/handoff updates on a separate branch for review. Issue #36 receives a current-priority update with original historical task text preserved. No new model calculation or dataset read. The previous aggregate results and private run artifacts remain unchanged.

**Observed results, tests and limits.** No Python training, plotting, test suite or CI execution claimed in this documentation task. Existing historical reports and code inspected read-only through the GitHub connector. Markdown/append-only consistency and PR checks to be reviewed separately after publication. New adaptive acquisition remains a proposed research milestone, not a demonstrated result.

**Next scientific decision.** Decide and record the primary representation and whether to begin with a screening-informed/conditional-surrogate experiment-selection benchmark, along with its acquisition information, costs and clean evaluation boundary. Discuss and approve before implementation.

## Entry 039 — 2026-12-01 — First model-adaptive selector: information-regime proposal

**Question.** How can a selection policy use the classifier's current knowledge to prioritize a new experimental condition without accessing the actual unmeasured spectrum?

**Evidence.** The frozen Exp3→Exp5 pilot has Random and nominal-coverage comparators only; the measured A/C learning curves are nonmonotonic, B/D have zero sensitivity, Exp5 is historically exposed, and Exp8 remains locked. The researcher resumed the project and requested that the issue/notebook/handoff workflow continue. Earlier baseline methodology and limitations were reviewed against the existing public reports.

**Alternatives and proposed rationale.** Actual-spectrum uncertainty sampling would require measurement or paid prescreening before selection. For the first no-prescreening benchmark, propose a simple source-condition-prototype surrogate predicting plausible candidate spectra under controlled synthetic batch shifts, with a model-aware score such as negative log probability of the known nominal class. This is a difficulty heuristic, not EIG, calibrated uncertainty or proof of improvement. A Raw/Full is proposed as a transparent initial control, not an approved sole representation. The exact surrogate, score, shift update, synthetic scenario generator and evaluation protocol remain open for review.

**Status / authorization.** Researcher authorized continuing the research discussion and its documentation, not a new fit, algorithm implementation or methodological freeze. Issue [#39](https://github.com/batuzunoglu/scientific-experiment-selection/issues/39) records the proposed scope and stop gate. No private files accessed, no measurements, simulations, code changes or tests run for this entry. Preserve all historical results and keep evaluator outcomes unavailable to selection.

**Next decision.** Confirm the proposed no-prescreening information regime and initial Raw/Full synthetic benchmark; define exact protocol and assign Codex only after approval. Bayesian EIG, RL and agent arms remain later research commitments.

## Entry 040 — 2026-12-01 — Approved first adaptive direction; proposed V1 protocol

**Question.** Can the learner prioritize experiments using only source and acquired observations, without actual unacquired spectra?
**Approval.** Researcher agreed to start with Raw/Full A, fixed Logistic Regression, a no-prescreening surrogate-based policy and synthetic-only initial benchmark. This approval is restricted to the first adaptive phase. D-022 records scope.
**Proposed exact method.** Source condition arithmetic-mean spectrum mu_c; at k=0 Delta=0, otherwise equal mean of acquired target-minus-source condition mean residuals; xhat_c=mu_c+Delta. Score candidate using negative log of current LR probability assigned to its nominal class (floor 1e-12); select largest score, exact ties by ascending group ID. Surrogate predictions are hypothetical inputs for scoring only, never added to training. Shared additive shift is an intentionally simple assumption, not a calibrated model.
**Alternatives and rationale.** Unlike actual-spectrum uncertainty sampling, no screening cost or unavailable spectrum is needed. More complex probabilistic surrogate/EIG/RL and multi-scenario independent positive-condition validation are later work. Reuse the existing synthetic fixture unchanged for integration verification; its single positive evaluator and simple shift cannot establish robust superiority.
**Evidence/limitations.** Reviewed existing selection engine, synthetic scenario, fixed LR adapter and measured reports. Existing selector interface exposes designs only; a separate restricted adaptive view and probability method are needed. Random/Coverage and rejecting UncertaintySelector remain unchanged. Exact protocol, acceptance tests and delegation gate recorded in Issue #39 comment 7334148712. No new fit, simulation, measurement, tests or code run in this session. 
**Next action.** Researcher reviews exact recipe and sends bounded Codex task; coordinate draft PR #38 before a new implementation branch to avoid notebook conflicts. Stop at draft PR with tests and complete synthetic results; no merge or measured access.

## Entry 041 — 2026-12-01 — Paper-ready mathematical specification of the proposed V1 adaptive selector

**Purpose and status.** Preserve the mathematical rationale, definitions, assumptions, and evaluation plan for eventual manuscript preparation. The researcher requested retention of important formulas and research notes. D-022 approves the first synthetic-only Raw/Full Logistic Regression surrogate direction; the precise V1 protocol below was proposed in Entry 040 and Issue #39. This entry is a mathematical expansion of that protocol, not a new experimental result, independent scientific validation, or authorization for real-data access.

### 1. Experimental conditions and spectral representation

A nominal condition is \(c=(a,m)\), with analyte identity \(a\) and concentration \(m\). The known nominal class is \(y_c=1\) for TFA and \(y_c=0\) otherwise. Let \(d=176\) and \(\lambda_j=350+2(j-1)\) nm for \(j=1,\ldots,176\). A raw absorbance spectrum is \(\mathbf{x}\in\mathbb{R}^{d}\). Raw/Full A retains the full wavelength vector without blank subtraction, spectral baseline correction, area normalization, or smoothing. This choice is limited to the first adaptive benchmark, not a claim of global optimality.

Let \(\mathbf{x}^{S}_{c,i}\) be source-batch technical replicate \(i\) of condition \(c\), and \(n_c^S\) its replicate count. Define the source-condition prototype:

$$
\boldsymbol{\mu}^{S}_{c}=\frac{1}{n_c^S}\sum_{i=1}^{n_c^S}\mathbf{x}^{S}_{c,i}.
$$

Require one source condition group matching each candidate's nominal analyte and concentration; fail on missing or ambiguous matches.

### 2. Sequential estimation of batch shift

Let \(\mathcal{A}_k\) be the set of \(k\) already acquired target conditions. For \(c\in\mathcal{A}_k\), the revealed target-condition mean and source-to-target residual are:

$$
\boldsymbol{\mu}^{T}_{c}=\frac{1}{n_c^T}\sum_{i=1}^{n_c^T}\mathbf{x}^{T}_{c,i},
\qquad
\boldsymbol{\delta}_c=\boldsymbol{\mu}^{T}_{c}-\boldsymbol{\mu}^{S}_{c}.
$$

Estimate the shared additive, wavelength-dependent shift using equal condition weights:

$$
\widehat{\boldsymbol{\Delta}}_0=\mathbf{0},
\qquad
\widehat{\boldsymbol{\Delta}}_k
=\frac{1}{k}\sum_{c\in\mathcal{A}_k}\boldsymbol{\delta}_c
\quad (k\geq 1).
$$

Equivalently, after acquiring \(c_{k+1}\),

$$
\widehat{\boldsymbol{\Delta}}_{k+1}
=\frac{k\widehat{\boldsymbol{\Delta}}_k+\boldsymbol{\delta}_{c_{k+1}}}{k+1}.
$$

This identity is recorded for reproducibility; it is not a new method. For an unacquired candidate \(c\), its hypothetical response is:

$$
\widehat{\mathbf{x}}_{c,k}
=\boldsymbol{\mu}^{S}_{c}+\widehat{\boldsymbol{\Delta}}_k.
$$

Only revealed source and acquired target observations may contribute. A surrogate prediction is not an observed spectrum and must never be added as an actual training sample. This is a deterministic empirical point predictor, not a calibrated probabilistic surrogate.

### 3. Fixed Logistic Regression and known-label difficulty

Use the existing fixed group-weighted StandardScaler and L2 Logistic Regression. For a training dataset with \(N_k\) wells and \(G_k\) preparation groups, each well in group \(g\) receives weight \(w_{g,i}=N_k/(G_k n_g)\). Thus every group has equal total weight. Fit both the scaler and classifier using source and acquired target training groups only. The standardized hypothetical spectrum is:

$$
\mathbf{z}_{c,k}=\operatorname{StandardScaler}_k(\widehat{\mathbf{x}}_{c,k}).
$$

With the fitted coefficient vector \(\boldsymbol{\beta}_k\) and intercept \(b_k\), the estimated TFA probability is:

$$
p_{c,k}=\sigma(\boldsymbol{\beta}_k^\top\mathbf{z}_{c,k}+b_k),
\qquad
\sigma(t)=\frac{1}{1+e^{-t}}.
$$

The probability assigned to the known nominal class is:

$$
q_{c,k}=
\begin{cases}
p_{c,k},&y_c=1,\\
1-p_{c,k},&y_c=0.
\end{cases}
$$

Define the acquisition score:

$$
s_{c,k}=-\ln\big(\max(q_{c,k},10^{-12})\big).
$$

Choose the candidate that maximizes this score:

$$
c_{k+1}=\arg\max_{c\in\mathcal{U}_k:\ \operatorname{cost}(c)\leq B_k}s_{c,k},
$$

where \(\mathcal{U}_k\) is the unacquired candidate pool and \(B_k\) is remaining budget. Break exact ties by ascending group ID. Unit proxy cost applies per acquired condition in V1. After one complete condition is revealed, deduct its cost, update the shift and refit a fresh scaler/classifier on the expanded observed training set.

**Interpretation.** Higher scores indicate greater predicted difficulty for the known nominal class. For example, correct-class probabilities 0.55 and 0.96 yield scores approximately 0.598 and 0.041, respectively. These are illustrative calculations, not benchmark observations. The score is a negative log-likelihood heuristic; it is neither label-entropy uncertainty sampling, expected information gain, expected model change, nor guaranteed expected improvement. Logistic Regression probabilities have not been independently calibrated for the shifted batch.

### 4. Evaluation and safeguards

Compare Random (seeds 7, 11, 19), nominal Coverage, and deterministic adaptive V1 on the unchanged synthetic toy fixture at each budget \(k=0,\ldots,12\). The existing split has 18 source groups, 12 acquisition groups and six evaluation groups; technical replicates remain grouped. For fixed evaluator group \(g\) with \(n_g\) replicates, its correctness is \(r_g=n_g^{-1}\sum_{i=1}^{n_g}\mathbf{1}[\widehat y_{g,i}=y_g]\). Let \(\mathcal{E}_+\) and \(\mathcal{E}_-\) denote positive and negative evaluator groups. Define:

$$
\mathrm{Sensitivity}_k=\frac{1}{|\mathcal{E}_+|}\sum_{g\in\mathcal{E}_+}r_g,\qquad
\mathrm{Specificity}_k=\frac{1}{|\mathcal{E}_-|}\sum_{g\in\mathcal{E}_-}r_g,
$$

$$
\mathrm{BA}_k=\frac{\mathrm{Sensitivity}_k+\mathrm{Specificity}_k}{2}.
$$

Optional descriptive budget-averaged BA is \(\overline{\mathrm{BA}}=\frac{1}{13}\sum_{k=0}^{12}\mathrm{BA}_k\). This is a discrete mean over the fixed checkpoints, not a trapezoidal area-under-curve statistic.

The evaluator's data, scores and unacquired true target spectra must never enter the selector. Preserve all existing measured results and restrictions. Exp5 is historically exposed, Exp8 remains locked. The toy fixture's single positive evaluator group is inadequate for general superiority claims; later validation should include multiple independently simulated positive preparations and varied shift regimes.

**Scientific assumptions and limitations.** A common additive wavelength-dependent shift can be inaccurate for analyte-specific, concentration-dependent or multiplicative changes. Technical replicates are not independent preparations. A deterministic mean does not represent predictive uncertainty. High nominal-class difficulty need not correspond to useful model improvement. No claim of novelty or validated superiority is made; manuscript literature review and method comparisons are still needed.

**Reproducibility and paper record.** Preserve notation, exact feature definition, data roles, fixed parameters, seeds, acquisition order, all budget-wise metrics, negative findings, test outputs, software versions and limitations. Distinguish illustrative calculations, simulation results and measured laboratory results in all future records. No new training, simulation, measured access, or code execution was performed for this documentation entry.

**Next action.** Review Draft PR #38 and integrate only with researcher approval. Then the researcher delegates the bounded synthetic implementation in Issue #39 to Codex; implementation and tests will receive a separate dated notebook entry and draft PR.

## Entry 042 — 2026-12-01 | Synthetic Adaptive Selection V1 implementation and benchmark

**Question and authority.** Can a classifier guide acquisition using only
nominal design, source spectra, and acquired target spectra? The researcher
authorized Codex to carry out the exact V1 implementation and synthetic
comparison in [Issue #39](https://github.com/batuzunoglu/scientific-experiment-selection/issues/39#issuecomment-7334148712),
with the Researcher and ChatGPT as reviewers at a draft PR. D-022 and Entries
039–041 supply the scientific rationale and equations. Work started from
`a99cf5f`, which already included PR #38. Review and any later phase require
separate authorization.

**Alternatives and implementation decisions.** Random and nominal factor
coverage remain comparators on the same fixture and budget. Ranking by actual
unacquired spectra would require prescreening. V1 uses the approved prototype
plus shared shift and scores the resulting hypothetical spectrum. Source keys
come from the existing `batch:analyte_concentration` IDs and match the candidate
design fields at the approved concentrations. The runner checks all matches
before fitting. At each step the policy recomputes fixed arithmetic source means
and the equal-condition mean of the residuals from revealed groups, with a
176-vector of zeros before any acquisition. This directly implements the
batch mean form of Entry 041. No clipping or spectral normalization is applied.

The adaptive view passes immutable source and acquired data with a read-only
probability operation. That operation uses copied numeric tuples for the
training-only scaler and binary Logistic Regression parameters and applies the
same affine transforms and sigmoid as the fitted pipeline. A snapshot test
compares its outputs with the existing scikit-learn pipeline and mutates the
live estimator afterwards to verify isolation. Nominal TFA uses probability
`p`, non-TFA uses `1 - p`, the floor is `1e-12`, and exact ties use ascending
group ID. The shared runner filters for affordability before choosing, charges
once per whole condition, and refits a fresh scaler and classifier on observed
groups only. Evaluation uses a separate scorer and cloned model. The restricted
view is an application-level separation within Python.

**Observed runs.** Executed the commands in the
[run record](EXPERIMENT_TEMPLATE.md#run-record--synthetic-adaptive-selection-v1-2026-12-01).
The new acceptance tests first failed at import with the implementation absent.
All 12 new tests and all 149 tests in the full suite then passed, including exact
surrogate and score calculations, equal group weighting, affordable one-shot
acquisition, fresh fits without hypothetical rows, and counterfactual changes
to hidden outcomes and evaluator data at matched visible histories. The
benchmark completed 65 converged fits/checkpoints and 60 acquisitions across
the five paired runs. The [JSON](results/adaptive-v1-synthetic.json) records
every acquisition and checkpoint. All trajectories attained balanced accuracy,
TFA sensitivity and specificity of 1.000 at budget zero and every subsequent
budget through 12. The adaptive policy acquired TFA_5 and TFA_20 first.
The policies differed in acquisition order, with zero observed performance
gain relative to either baseline and zero gain from additional acquisitions
on this toy evaluator. These values are observed program outputs for fabricated
spectra. A separate CLI run wrote the JSON and PNG to `/tmp`; both matched the
tracked artifacts byte for byte with `cmp`.

**Changed files.** `scientific_experiment_selection/adaptive_selection.py`
implements the surrogate and scoped view. `scientific_experiment_selection/selection.py`
shares the synthetic execution loop. `scientific_experiment_selection/adaptive_benchmark.py`
runs all comparators and generates the report and figure.
`tests/test_adaptive_selection.py` adds acceptance coverage. Tracked outputs
are `docs/results/adaptive-v1-synthetic.json` and
`docs/figures/adaptive_v1/performance-versus-budget.png`. The README,
Decision Register, Experiment Template, this notebook and HANDOFF record the
implementation, provenance and review gate.

**Assumptions and limitations.** The fixture is deterministic and combines a
target baseline shift with a TFA-specific peak-strength shift. A common additive
residual can average over such differences without modeling analyte-dependent,
concentration-dependent, or multiplicative shifts. Outlying acquired groups
can influence the mean. A point prediction does not quantify predictive
uncertainty, and class probability and its negative logarithm have no
independent calibration or established relationship to improvement from a
new measurement. Technical replicates do not supply independent preparations.
The single positive evaluation condition and the ceiling at budget zero make
this run inadequate for claims of policy superiority or external-batch
generalization. Proxy units have no physical cost calibration. No measured
dataset, Exp8, alternative protocol, or wet-lab experiment was used.

**Next decision.** The Researcher and ChatGPT review the draft PR, acceptance
evidence and scientific interpretation. The implementation session stops at
draft creation.

## Entry 043 — 2026-12-01 — Adaptive V1 integration and proposed multi-scenario benchmark

**Question and evidence.** Can the frozen adaptive selector improve model performance per acquired condition across synthetic shifts of different types and magnitudes? Reviewed PR #40 at 64908f8: source prototypes, equal-weight residuals, hypothetical spectra, immutable LR probability snapshots and nominal-class difficulty match Entry 041; no blocker found for the fixed fixture. All three GitHub CI workflows succeeded. The published JSON confirms 65 converged fits, five policies/trajectories, BA/sensitivity/specificity = 1 at every budget, and Adaptive V1's first two choices TFA_5/TFA_20. The 149 local tests and byte-reproduction are Codex-reported evidence, not independently rerun by ChatGPT. The researcher explicitly authorized merging PR #40; it was squash-merged at 156402ec093ac806d31c557e079e59c6c146b4a2, closing Issue #39. Preserve the ceiling-effect result as an implementation milestone, not evidence of superiority.

**Proposed experiment design (not yet approved for implementation).** [Issue #41](https://github.com/batuzunoglu/scientific-experiment-selection/issues/41) specifies a no-shift control plus six shift families (baseline offset/tilt, peak intensity gain, wavelength displacement, noise, TFA-specific peak changes, combined), three levels per family, five paired scenario seeds 101–105. Preserve V1, Raw/Full and fixed LR, with the original toy benchmark unchanged. The extended generator uses the legacy synthetic two-Gaussian template with centers 420/518 nm and widths 28/34 nm on the 176-channel grid. For nominal condition c=(a,m), preparation g, technical well r, let

$$
x_{c,g,r}(\lambda)=b(m)+h(m)(\lambda-350)+\beta_0+\beta_1 t(\lambda)+u_g+
e^{v_g+\gamma}\left[A_a e^{\alpha_a} e^{-((\lambda-420-\delta)/28)^2}+B_a e^{\zeta_a} e^{-((\lambda-518-\delta)/34)^2}\right]+\epsilon_{g,r,\lambda}.
$$

Here \(t(\lambda)=(\lambda-525)/175\), \(b(m)=0.12+0.0005m\), \(h(m)=0.00002m\). TFA uses A=0.70, B=0.22; other A values are 0.15+0.01 times the fixed SPECIES index, B=0.62. Independent preparation effects \(u_g\sim N(0,0.005^2)\) AU and \(v_g\sim N(0,0.02^2)\) are shared by technical wells. Independent channel/well noise has SD 0.003 AU, plus target noise in quadrature. Batch parameters are shared across target preparations, zero in source and control. Proposed mild/moderate/strong magnitudes: offset 0.02/0.08/0.16 AU, tilt 0.01/0.04/0.08 AU at t=1, log peak gain 0.10/0.30/0.60, wavelength displacement 2/6/12 nm, extra noise SD 0.005/0.020/0.050 AU, TFA-specific log peak shift 0.20/0.60/1.20 (alpha negative, zeta positive, others zero). Shared shift signs are seeded and paired across levels; inactive parameters zero. No clipping. These numbers are illustrative synthetic stress settings, not measured chemistry or independently validated ranges.

**Roles and evaluation.** 18 source preparations, 12 acquirable target preparations from the existing nominal pool, 36 evaluator preparations (two independent preparations per each of 18 nominal conditions, six TFA positives, 30 negatives); three technical wells per preparation. Acquisition and evaluator use separate preparation draws and IDs even for repeated nominal designs and share the target batch transformation. This assesses new preparation generalization within an adapted batch, not independent unseen-batch generalization. Equal whole-condition proxy cost 1, budgets 0–12. Proposed 19 regimes × 5 scenario seeds × 5 trajectories (Random 7/11/19, Coverage, Adaptive V1) = 475 trajectories and 6175 checkpoints/fits if completed. Report all condition-balanced metrics, discrete budget mean BA and paired differences versus Coverage and within-scenario Random mean; keep control and difficult cases. Reserve separate scenario/seed sets for future method development and evaluation; these proposed runs are development evidence, not a pristine final benchmark.

**Alternatives and limitations.** Reusing only the old fixture cannot distinguish policy benefit; directly changing the policy to fit it would be unjustified. Multiple independent synthetic preparations address its single positive group but do not substitute for physical validation. Shift magnitudes and family choices are proposed by ChatGPT for researcher review, not fitted to any PFAS data. Avoid tuning generator ranges on observed method scores. A shared additive surrogate may fail under these new regimes; failures are scientifically useful. No claims of novelty, physical calibration, or adaptive improvement.

**Exact scope and next gate.** Documentation only. No new code, synthetic fit, measured-data access, or experiment performed for this proposal. Review Issue #41 protocol (including seed derivation, levels, costs and independent preparations) and approve before Codex implementation. Keep Exp8 locked, all historical records unchanged, no EIG/RL/SLM training yet.

## Entry 044 — 2026-12-01 — Researcher approval of multi-scenario benchmark

**Approval and question.** Researcher approved the multi-scenario design in Entry 043 and Issue #41, to investigate budget-efficient adaptation with frozen Adaptive V1, Random and nominal Coverage. All mathematical definitions, parameter values, role assignments, paired seeds and reporting requirements in Entry 043/Issue #41 are retained. No numerical results have been generated.

**Documentation requirement.** Researcher explicitly requested that all scientifically important material be recorded with sufficient explanation for later manuscript drafting: mathematical derivations and definitions, assumptions and motivation, parameter selection, alternative methods considered, approvals, data and generator provenance, random streams and reproducibility, exact experimental protocol and implementation decisions, all results (including unfavorable, ceiling and null findings), limitations, and next steps. Record implementation-specific choices rather than silently backfilling approval. Preserve historical entries and prior results.

**Scope.** D-023 records approval of the proposed 19 regimes, five paired scenario seeds, independent evaluation preparations and matched 0–12 acquisition budget. Exact RNG implementation is to be fixed and documented before policy evaluation; preserve the published stress values and avoid post-outcome tuning. No measured-data access, Exp8 access, training, simulation or code execution performed by ChatGPT in this approval entry. Next: integrate documentation and send bounded Issue #41 task to Codex; stop at draft PR for review.

## Entry 045 — 2026-12-01 — Issue #41 implementation and pre-evaluation freeze

**Question, authority and hypothesis.** Under the design approved in D-023 and Entries 043–044, does frozen Adaptive Selection V1 yield higher condition-balanced classification accuracy per unit of acquisition than random or nominal coverage? The researcher authorized implementing and running the entire synthetic matrix and publishing it on a feature-branch draft PR. The working hypothesis is that V1 can prioritize influential conditions when shifts are reasonably represented by a shared additive residual. A ceiling in the easy regimes leaves little room for improvement. Multiplicative, wavelength-dependent or TFA-specific changes can violate that approximation, and a high nominal-label difficulty score need not identify the acquisition most useful for the evaluator. These are mechanistic expectations, with regime-specific scores to be determined by the run.

**Frozen generator.** For analyte \(a\), concentration \(m\) in ppm, preparation \(g\), technical well \(r\), and wavelength \(\lambda \in \{350,352,\ldots,700\}\) nm, define

$$
\begin{aligned}
b(m)&=0.12+0.0005m,\quad h(m)=0.00002m,\quad t(\lambda)=(\lambda-525)/175,\\
P(\lambda;\mu,w)&=\exp[-((\lambda-\mu)/w)^2],\\
x_{a,m,g,r}(\lambda)&= b(m)+h(m)(\lambda-350)+\beta_0+\beta_1t(\lambda)+u_g\\
&\quad+\exp(v_g+\gamma)\{A_a\exp(\alpha_a)P(\lambda;420+\delta,28)
+B_a\exp(\zeta_a)P(\lambda;518+\delta,34)\}+\epsilon_{g,r,\lambda}.
\end{aligned}
$$

The widths 28 and 34 nm are the denominators in \(P\), equivalent to Gaussian standard deviations of width divided by \(\sqrt{2}\). The base spectrum \(x_0\) sets preparation effects, batch terms and technical noise to zero. \(A_a,B_a\) are peak amplitudes in absorbance units (AU). TFA uses \((0.70,0.22)\). Other analytes use \((0.15+0.01\,i_a,0.62)\), where \(i_a\) is the zero-based index in TFA, PFPA, PFBA, PFHxA, PFOA, PFNA. Concentrations are 5, 10 and 20 ppm. \(u_g=0.005 Z_{g,0}\) AU and \(v_g=0.02 Z_{g,1}\) are independent normal effects shared by all three wells in preparation \(g\). Technical noise \(\epsilon_{g,r,\lambda}=\sqrt{0.003^2+\sigma_{\mathrm{extra}}^2}\,Z_{g,r,\lambda}\) uses independent standard normals by well and channel, also independent of the preparation effects. This uses one scaled normal draw for the approved quadrature variance. No clipping is applied.

| Parameter | Interpretation | Mild | Moderate | Strong |
| --- | --- | ---: | ---: | ---: |
| \(\lvert\beta_0\rvert\) | Baseline offset (AU) | 0.02 | 0.08 | 0.16 |
| \(\lvert\beta_1\rvert\) | Baseline tilt (AU at \(t=1\)) | 0.01 | 0.04 | 0.08 |
| \(\lvert\gamma\rvert\) | Shared log gain applied to peaks | 0.10 | 0.30 | 0.60 |
| \(\lvert\delta\rvert\) | Shared center displacement (nm) | 2 | 6 | 12 |
| \(\sigma_{\mathrm{extra}}\) | Extra technical noise (AU SD) | 0.005 | 0.020 | 0.050 |
| \(q\) | TFA log-peak shift amplitude | 0.20 | 0.60 | 1.20 |

Baseline enables \(\beta_0,\beta_1\). Intensity enables \(\gamma\). Wavelength enables \(\delta\). Noise enables \(\sigma_{\mathrm{extra}}\). Analyte-dependent applies \(\alpha_{\mathrm{TFA}}=-q\) and \(\zeta_{\mathrm{TFA}}=q\), with other analytes' log shifts zero. Combined activates all five families with their same-level parameters. All inactive components are zero. Source and control use zero batch terms and separately drawn preparations. The six families retain the approved ranges as illustrative stresses. They put perturbations at three preselected magnitudes and allow the combined regime to probe interactions. No range is calibrated to measured chemistry, and equal severity labels across families do not imply equal difficulty.

**Random stream derivation fixed before fitting.** Use NumPy 2.2.6 `Generator(PCG64(SeedSequence(entropy)))` with default `SeedSequence` pool size 4. For each scenario seed \(s\in\{101,102,103,104,105\}\), use entropy `[s, 0]` for four consecutive draws from `integers(0, 2, 4)`, mapping each to \(2d-1\) in offset, tilt, gain, displacement order. Preserve the realized signs across severities and in combined. Each preparation gets a fresh stream with entropy `[s, role, condition, preparation]`. Roles are source=1, acquisition=2, evaluation=3. The condition index is zero-based, analyte-major in the species order above and ascending 5, 10, 20 ppm within analyte. The preparation index is zero for source/acquisition and 0 or 1 for evaluation. Per stream draw `standard_normal(2)` for \(u_g,v_g\), then a row-major `standard_normal((3, 176))` for the three sequential wells and ascending wavelengths. The regime is absent from the entropy. Thus each seed pairs the source, preparation effects, technical deviates and applicable signs across regimes. This common-random-number design reduces unrelated variation in regime comparisons. A global sequential stream would make the draws depend on generation order. Separate keyed streams also give disjoint acquisition and evaluation draws for matching nominal recipes. The preparation IDs are unique within each scenario and are scoped in the reports by regime and seed.

**Roles and cost.** Enumerate 18 source preparations, the 12 original candidate conditions in the fixed acquisition order in `nes_protocol.ACQUISITION` and two independent evaluation preparations for every one of the 18 conditions, including the acquisition conditions. There are respectively 54, 36 and 108 wells. The evaluator's 36 preparations consist of six positives (TFA) and 30 negatives. Acquisition and evaluation share one target transformation, and each preparation has its own draws and ID. Unit cost purchases one whole preparation, yielding checkpoints \(k=0,\ldots,12\) under each fresh policy. The unchanged engine reveals outcomes only after selection. The selector has access to nominal designs and acquired history, and V1 additionally uses source observations, revealed spectra and the current training-only classifier. The copied evaluator model produces scores on disjoint preparation IDs, and neither predictions nor scores enter the selector. The estimand is performance on new preparations within the target batch for known nominal conditions. The unit cost is a proxy and does not measure time or money.

**Fixed learner and policies.** Raw/Full uses all 176 channels. At each budget a fresh StandardScaler and L2 Logistic Regression are fitted on source plus the acquired whole groups. The sample weight for a well in group \(g\) is \(N/(G n_g)\), where \(N\) is the training well count, \(G\) the number of training preparations and \(n_g\) the wells in \(g\). Here it equals one because all groups have three wells. The scaler and classifier use training weights. LR uses \(C=1\), L-BFGS, tolerance \(10^{-4}\), at most 5000 iterations, intercept, no class weighting and no warm start. Random uses the existing seeded Python RNG over lexically sorted available IDs, with fresh seeds 7, 11 and 19 in each scenario. Coverage greedily maximizes novel analyte and concentration factor-level coverage with lexical tie resolution. For V1, \(p_c\) is the mean source spectrum at nominal condition \(c\). Using already acquired target group means \(q_i\), the shared residual is \(d_k=k^{-1}\sum_{i=1}^k(q_i-p_{c_i})\) for \(k>0\) and zero for \(k=0\). The selector scores \(p_c+d_k\) with the fitted LR, using \(-\log\max[P_{\mathrm{LR}}(y_c\mid p_c+d_k),10^{-12}]\) for the nominal class \(y_c\), choosing the largest score and resolving exact ties lexically. This acquisition heuristic leaves the evaluation protocol fixed. Entry 041 gives the complete V1 derivation.

**Analysis fixed before fitting.** For preparation \(g\), let \(R_g=\sum_r\mathbf{1}(\hat y_{g,r}=y_g)/3\). Sensitivity is the mean of \(R_g\) over six TFA preparations and specificity over 30 non-TFA preparations. Balanced accuracy (BA) is half their sum. Budget-average BA is the arithmetic mean of 13 equal-weight checkpoints. For early performance, report checkpoints 0, 1, 2 and 3 and their arithmetic mean, fixed here as the first quarter of the 12-unit acquisition budget including budget zero. Within each scenario first average the three Random orderings at each checkpoint, then subtract that comparator and Coverage separately from Adaptive V1. Summarize each regime over five paired scenario seeds with means, sample SD and valid denominators. A missing constituent leaves its comparison undefined. Preserve the failed slot and error, with the completed fit count if execution stops partway. The existing runner returns its curve only on completion. Do not interpolate, tune, add optional diagnostic losses, drop a regime, or compute p-values. Report ceiling cases (BA exactly 1) and difficult cases. For descriptive win/tie/loss counts, treat signed BA differences within \(10^{-12}\) of zero as ties for floating-point roundoff.

**Freeze evidence and exact pre-fit execution.** Base `2e332851f933aefcc7849ee4579b6104f0a2c58a`. Before any new protocol policy evaluation, ran `.venv/bin/python -m scientific_experiment_selection.multi_scenario_benchmark --protocol > /tmp/nes-41-protocol.json` with Python 3.12.14. The canonical compact, key-sorted UTF-8 JSON SHA-256 is `9fff7601c57b57497809505b25e233380f492af58dc9e101c2ef63ea760956fe`; the generator source SHA-256 is `895e2d0fe9a6f2819a232e7e766e4077c297896c9329ae1d05087eae54edc858`. Neither depends on policy outcomes. The 149 baseline software tests ran against the original code. The new test module was then verified to fail at import before the implementation existed. At this freeze, no Issue #41 policy metrics had been computed. The next step is one full synthetic benchmark plus verification, then scientific review by the Researcher and ChatGPT. No measured exports or Exp8 are inputs.

## Entry 046 — 2026-12-01 — Issue #41 full synthetic benchmark and interpretation

**Question and execution.** The approved comparison was run under Entry 045's pre-evaluation freeze. All 19 regimes and five seeds were retained. The run completed 95 scenarios, 475 trajectories and 6,175 fitted and scored checkpoints. All fits converged (maximum 38 reported optimizer iterations). The trajectory log recorded zero execution failures. Each scenario used the same immutable source, acquisition pool and evaluator for all policies. These are observed computational results on fabricated spectra. No physical experiments, measured exports or protected data were used.

**All regimes.** BA at budgets 0 and 12 is the mean over the five seeds and was identical across policies at those endpoints. The next three columns are budget-averaged BA over checkpoints 0–12. The last four columns give Adaptive V1 minus the comparator in percentage points, as mean ± sample SD across the five seed-paired differences. Random averages the three orderings within a scenario before comparison. All the checkpoints 0–3 are also available separately in the [checkpoint and paired files](results/multi_scenario/).

| Regime | BA 0 | BA 12 | Random | Coverage | V1 | Δ Random 0–12 | Δ Coverage 0–12 | Δ Random 0–3 | Δ Coverage 0–3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| control | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| baseline-mild | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| baseline-moderate | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| baseline-strong | 0.800 | 1.000 | 0.985 | 0.985 | 0.985 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| intensity-mild | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| intensity-moderate | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| intensity-strong | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| wavelength-mild | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| wavelength-moderate | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| wavelength-strong | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| noise-mild | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| noise-moderate | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| noise-strong | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| analyte-dependent-mild | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| analyte-dependent-moderate | 0.500 | 1.000 | 0.847 | 0.769 | 0.960 | +11.30 ± 0.76 | +19.10 ± 0.29 | +24.72 ± 0.62 | +37.08 ± 0.93 |
| analyte-dependent-strong | 0.500 | 0.994 | 0.726 | 0.626 | 0.934 | +20.79 ± 1.29 | +30.83 ± 1.62 | +24.97 ± 0.06 | +29.50 ± 1.40 |
| combined-mild | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| combined-moderate | 0.678 | 1.000 | 0.867 | 0.781 | 0.957 | +8.94 ± 1.81 | +17.58 ± 2.49 | +19.60 ± 7.64 | +31.44 ± 8.57 |
| combined-strong | 0.492 | 0.731 | 0.590 | 0.541 | 0.692 | +10.28 ± 7.66 | +15.13 ± 11.38 | +4.38 ± 4.23 | +6.69 ± 5.54 |

**Early-budget performance.** The table below averages the seed-paired BA differences in percentage points equally over the 95 predeclared scenarios. It is a descriptive summary of this grid, including the many ceiling cases. Every scenario's early BA, sensitivity and specificity is available in the checkpoint export. A zero at budget 0 follows from the shared source, classifier and evaluator. The five policies gave identical classification metrics at budget 12 in every scenario after acquiring the same pool.

| Adaptive V1 minus | Budget 0 | Budget 1 | Budget 2 | Budget 3 | Mean 0–3 | Mean 0–12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Random mean | 0.00 | +3.81 | +4.99 | +6.72 | +3.88 | +2.70 |
| Coverage | 0.00 | +5.71 | +7.35 | +8.99 | +5.51 | +4.35 |

For budget-averaged BA over 0–12, V1 won in 20 scenarios and tied in 75 against each comparator. For mean BA over 0–3, it won/tied/lost in 19/75/1 versus Random and 20/75/0 versus Coverage. The early-window loss versus Random was −0.83 points in combined-strong, seed 104. At individual checkpoints there were 158/1,069/8 wins/ties/losses versus Random and 153/1,081/1 versus Coverage over 1,235 matched checkpoints per comparator. The largest checkpoint deficit versus Random was −15.56 points at budget 2 in combined-moderate, seed 103. The deficit versus Coverage was −0.56 points at budget 6 in combined-strong, seed 103. These counts describe correlated checkpoints and paired realizations.

**Ceiling and null outcomes.** Fourteen regimes were perfect across every policy, seed and budget. In baseline-strong, three seeds were perfect, and seeds 101 and 105 had initial BA 0.5 with every policy reaching 1.0 after a single acquisition. Across the full grid, 74/95 scenarios started at BA 1.0 and remained there for all policies. In all, 5,406/6,175 checkpoints were perfect. The results show the fixed toy classes frequently remain linearly separable under the stated synthetic shifts. In these cases the classifier supplies little or no headroom for a policy comparison. Retain these cases when reporting the benchmark.

**Where order mattered.** V1 improved mean budget-averaged BA in the moderate and strong analyte-dependent and combined regimes, where the synthetic TFA peaks were weakened at the first band and strengthened at the second. In analyte-dependent-strong, all policies began at sensitivity 0 and specificity 1. V1 acquired TFA 20 ppm then TFA 5 ppm in all five seeds, reaching both sensitivity and specificity 1.0 at budget 2. Random's mean BA there was 0.560 (sensitivity 0.122, specificity 0.998), and Coverage was at BA 0.500 (sensitivity 0, specificity 1). V1 always chose TFA 20 ppm first because its budget-zero view only uses source and nominal designs. With this generator and source seeds it therefore made the same first choice in all 95 scenarios. Random seed 19 also started with TFA 20 ppm. The observed advantage is consistent with early access to shifted positive preparations and subsequent refitting. This design cannot isolate the value of the residual approximation from the value of prioritizing TFA. A fixed positive-first comparator would help distinguish those mechanisms in a separately approved experiment.

**Strong combined stress and nonmonotonicity.** Under combined-strong, V1 went from average sensitivity/specificity 0.200/0.784 at budget 0 to 1.000/0.000 at budget 1, a switch to predicting all positives. At budget 3 its mean BA was 0.709 with sensitivity 0.978 and specificity 0.440. At budget 12 every policy averaged BA 0.731 (sensitivity 0.467, specificity 0.996), with seed 103 ending at BA 0.494. In combined-moderate the V1 mean BA fell from 0.921 to 0.837 between budgets 1 and 2, due to lower specificity at full mean sensitivity. These are classification failures despite successful optimization. The data support a budget-dependent trade-off, with some acquisitions temporarily worsening evaluation. A shared additive residual can summarize only an average spectral change when class, peak position and gain interact. Distinguishing this surrogate error from the fixed linear learner's limitations would require additional controlled comparisons.

**Limitations and next gate.** These five seeds share random draws across regimes, and the three Random orderings share a scenario. Technical wells share preparation effects. Across-seed SD describes the realized spread on a small predeclared design. The 36 evaluator preparations are independent draws within the target transformation, with the same nominal conditions used by the design. The study establishes neither out-of-batch nor novel-condition performance. The sparse five-seed sign realization, simple two-peak shape, independent Gaussian channel noise and arbitrary synthetic magnitudes limit generalization. The full matrix is development evidence for the frozen selector. No scenario, parameter, policy or budget window was changed after inspecting these scores. Reserve separate scenarios and seeds for any future policy development and evaluation if authorized. The next gate is scientific review by the Researcher and ChatGPT.

**Run provenance and evidence.** Python 3.12.14 on Linux x86_64. ML dependencies are NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2, joblib 1.5.2 and threadpoolctl 3.6.0. Matplotlib 3.10.7 and the pinned figure dependencies produced the plots. Exact commands, files and reproduction checks are in the [computational run record](EXPERIMENT_TEMPLATE.md#run-record--multi-scenario-synthetic-benchmark-issue-41-2026-12-01). The [summary JSON](results/multi_scenario/summary.json) contains the signed transformations, role fingerprints, exact protocol, denominators and per-regime metrics and paired differences. The [trajectories](results/multi_scenario/trajectories.csv), [checkpoints](results/multi_scenario/checkpoints.csv) and [paired differences](results/multi_scenario/paired_differences.csv) expose each planned run, checkpoint and comparison. The [overview](figures/multi_scenario/balanced-accuracy-by-regime.pdf), [paired differences figure](figures/multi_scenario/paired-balanced-accuracy.pdf) and [19-page individual curves](figures/multi_scenario/individual-policy-curves.pdf) show the complete grid.

## Entry 047 — 2026-12-02 — Context-efficient access to durable research records

**Question and evidence.** The researcher emphasized that every significant scientific stage must be documented, and asked whether repeated full-notebook reads waste Codex context. The researcher supplied a local JSONL session audit from Issue #41. The first script missed custom tool calls; the second found custom tool calls mentioning the notebook, including a command starting with a full-file cat (the printed command was truncated), a targeted sed read beginning at Entry 043, and append commands for Entries 045–046. The logs establish attempted access and append operations, not the exact number of notebook tokens delivered to the model. The session reported cumulative input 4,100,895, cached input 3,982,080, output 32,404 and total 4,133,299 tokens; these are cumulative usage counters, not one context window or isolated notebook cost. At merged PR #43, the notebook contained 1,671 lines and 187,862 JavaScript string code units. No local session data, raw spectra or log files are copied into the repository.

**Workflow change and rationale.** Retain the complete append-only scientific archive. A short CURRENT_STATE snapshot and NOTEBOOK_INDEX topic map/live heading lookup allow progressive retrieval: read task-specific Issue, relevant complete entries and applicable decisions (including later corrections), then expand only as needed. Keep latest handoff retrieval bounded; use exact sections rather than large result dumps. Prefer deterministic text search over introducing a vector database or duplicated summaries at this project scale. A live index avoids requiring a manually enumerated full entry list after every update. Update the compact snapshot in the same PR when research state changes. AGENTS.md and AGENT_WORKFLOW.md state that reduced reads never reduce scientific recording or evidence verification; all prior safeguards and the existing notebook gate remain. Full reads are appropriate for manuscript reconstruction or audits when justified.

**Status and limitations.** Documentation-only proposed workflow PR for researcher review. No scientific method, dataset, metric, code, CI gate or previous notebook entry is changed. No new model fits, simulations or token-efficiency measurements were performed. Actual token savings must be evaluated on comparable subsequent tasks; aggregate cached input is not a direct billing estimate. Next scientific work: after workflow review, design a separately approved TFA-first/source-only ablation; do not start it under this documentation scope.

## Entry 048 — 2026-12-02 — Workflow approval and source provenance

**Decision and approval.** Researcher explicitly approved the progressive-context workflow and merging PR #44, provided complete recording behavior remains intact. Researcher requested source-linked decision records. Preserve all previous entries and add provenance to substantive future decisions: identify consulted sources and the specific claim/design choice each supports, separate literature guidance from project hypotheses and observed outcomes. Do not manufacture a citation for an original decision.

**Consulted sources (verified 2026-12-02).**
- Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), sections Context retrieval and agentic search / Structured note-taking: just-in-time retrieval using file references and bounded shell queries, progressive disclosure, durable notes outside the context window; also warns of retrieval overhead and missed context. This motivated CURRENT_STATE and targeted retrieval without deleting the archive.
- OpenAI, [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra), section Up-to-date AGENTS.md: recommends task-dependent documentation reads instead of a mandatory full-project read before every edit. This motivated replacing unconditional full-document reads in AGENTS.md.
- OpenAI, [Iterating Development Workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex), Build phase files: describes source inputs, bounded objectives, approval gates, verification and evidence records within version-controlled workflows. This informed our handoff and provenance practice.
These are engineering guidance, not peer-reviewed validation of token savings or of our scientific method. The selected implementation remains our project-specific design; actual context/cost benefits require comparable future measurements.

**Evidence and limits.** Entry 047 records local session-log evidence and the context design. Internal evidence includes the Issue #41 session audit supplied by the researcher, PR #43, Entries 045–047, and AGENTS.md. No new scientific experiment or token-efficiency measurement. The new workflow is not a scientific policy change. Next: design a separately approved ablation study; no automatic implementation authorization.

## Entry 049 — 2026-12-02 — Proposed mechanism-focused ablation of Adaptive V1

**Research question and evidence.** Why did frozen Adaptive V1 improve mean budget-averaged balanced accuracy in four of the 19 synthetic regimes? Entry 046 and the Issue #41 summary at PR #43 merge 179316be establish that V1 selected TFA_20 first in all 95 scenarios and selected TFA_5 next in all five strong analyte-dependent scenarios, reaching mean BA 1.000 at k=2 versus Random mean 0.560 and Coverage 0.500. Strong combined shift caused V1 specificity 0 at k=1, and all five policy trajectories had equal final metrics within each scenario. Early positive acquisition is therefore a plausible alternative explanation to the benefit of shift estimation. We must distinguish a useful acquisition rule from evidence that its specific surrogate mechanism matters. The researcher agreed to continue discussing the mathematical design; the exact implementation and execution protocol below is proposed, not yet explicitly approved.

**Mathematical specification.** Reuse Entry 041 notation: c is a nominal candidate condition, y_c its known nominal binary label, \(\boldsymbol{\mu}_c^S\) its Raw/Full 176-channel source-condition mean, \(\mathcal{U}_k\) the remaining affordable unacquired candidates at budget k, and \(f_k(y\mid \mathbf{x})\) the probability assigned to class y by the current fixed-recipe training-only StandardScaler and Logistic Regression, fitted afresh on source and acquired complete preparations. Define
\[
L_k(c,\mathbf{d})=-\ln\max\{f_k(y_c\mid\boldsymbol{\mu}_c^S+\mathbf{d}),10^{-12}\}.
\]
The hypothetical spectrum is for acquisition scoring only, not training. All policies use the same unit cost, available pool, refit recipe and disjoint preparation evaluator. Exact score ties resolve by ascending group ID.

- **TFA-first + Coverage:** while an affordable unacquired TFA candidate exists, choose the smallest group ID among those candidates. Thereafter apply existing nominal Coverage to the complete acquisition history. Formally choose by lexicographic priority \((-y_c,\mathrm{id}(c))\) while positive candidates remain. The two TFA candidates in the original pool have lexical order TFA_20 then TFA_5 (not ascending concentration). This is a deliberately simple nominal positive-class priority baseline, not a model-based policy.
- **Frozen source difficulty:** calculate \(s_0(c)=L_0(c,\mathbf{0})\) once using the source-only fitted learner, retain a fixed ranking by decreasing score and ascending ID, and select its highest-ranked affordable remaining candidate at every k. The evaluator's learner still refits at every acquisition. Only the selection ranking is frozen.
- **Updated LR / zero shift:** choose \(\arg\max_{c\in\mathcal U_k} L_k(c,\mathbf{0})\), recomputing using the current fitted learner but never adjusting source prototypes. This isolates the policy change of disabling the residual estimate while retaining adaptive learner-based ranking.
- **Full V1:** choose \(\arg\max_{c\in\mathcal U_k}L_k(c,\widehat{\boldsymbol\Delta}_k)\), where \(\widehat{\boldsymbol\Delta}_0=\mathbf0\) and \(\widehat{\boldsymbol\Delta}_k=k^{-1}\sum_{i=1}^k(\boldsymbol\mu_{c_i}^T-\boldsymbol\mu_{c_i}^S)\) for k>0. No changes to existing V1.

**Contrasts and hypotheses.** Compare TFA-first versus Coverage (value of forcing early nominal positives relative to the same coverage continuation); dynamic zero-shift versus frozen difficulty (value of updating ranking with the fitted learner); V1 versus dynamic zero-shift (incremental value of the shared residual estimate in the decision rule); V1 versus TFA-first (practical incremental value over simple known-class priority). Also retain Random and Coverage comparisons. These policy-level interventions can yield divergent acquisition histories; they do not prove additive component attribution at identical states or justify a universal causal claim. Equal curves do not imply equivalent decisions, especially under ceiling effects. An optional descriptive check, proposed before execution: log realized acquisition orders, the first divergence budget for paired policies (or none), and count TFA acquisitions by budget. No additional selector feedback.

**Proposed run and analysis.** Reuse the exposed Issue #41 generator unchanged, 19 regimes and paired seeds 101–105, Random seeds 7/11/19, Coverage, three new controls and V1. Total 95 scenarios × 8 trajectories = 760 trajectories; 13 checkpoints per trajectory = 9,880 planned fits/checkpoints. Freeze this protocol before executing. Verify the five original trajectories per scenario reproduce their previous action orders and metrics, keeping historical artifacts untouched. Report each trajectory and each budget k=0..12, BA, sensitivity, specificity, means over k=0..3 and k=0..12, and paired scenario differences with per-regime descriptive mean/sample SD/denominators and failures. For policy a versus b let \(d_{a,b}(k)=\mathrm{BA}_{a}(k)-\mathrm{BA}_{b}(k)\) within a shared scenario and \(\bar d_{a,b}=(1/13)\sum_{k=0}^{12}d_{a,b}(k)\); use analogous four-checkpoint early mean. Preserve the existing 1e-12 tie tolerance and failure/undefined-comparison rules. Include all regimes. New control definitions and comparison choices are project-specific, motivated by Entry 046; do not tune them on observed scores. This is explicitly exploratory mechanism diagnosis on already exposed scenarios, not fresh confirmation. Later independent evaluation needs reserved new scenarios/seeds specified and approved separately.

**Consulted sources and provenance (2026-12-02).** Internal: [Issue #45](https://github.com/batuzunoglu/scientific-experiment-selection/issues/45), Entries 041–042 and 045–046, D-022/D-023, PR #43 and docs/results/multi_scenario/summary.json at 179316be. External: Sheikholeslami, Meister, Wang, Payberah, Vlassov & Dowling (2021), *AutoAblation: Automated Parallel Ablation Studies for Deep Learning*, EuroMLSys, pp. 55–61, DOI [10.1145/3437984.3458834](https://doi.org/10.1145/3437984.3458834). Its abstract/introduction supports systematic component removal and relative-performance comparisons; our specific policy controls, spectral surrogate and paired budget protocol are not taken from or validated by that paper. Settles (2009), *Active Learning Literature Survey*, University of Wisconsin–Madison Technical Report 1648, [repository record](https://minds.wisc.edu/items/37538f44-36ae-413e-8967-e6c831e17a8e), provides context for data selection to reduce labeling burden. Unlike classic label-query pool active learning, here the nominal experimental class is known by design but the response spectrum is unobserved; the score remains a known-class hypothetical difficulty heuristic, not conventional uncertainty sampling or EIG.

**Status and next gate.** No new code, fits, simulations or measured-data access; no outcome claimed for ablations. PR #44 merged at 39cc9643; both sets of three CI checks now report success. The source-linked and targeted-reading workflow is active. Record proposal in a documentation PR; researcher reviews exact definitions and analysis before any implementation delegation. Exp8 remains locked. No V2, EIG, RL/SLM or wet-lab execution authorized.

## Entry 050 — 2026-12-02 — Researcher approval of the ablation protocol

**Approval.** The researcher explicitly approved the proposed protocol in Entry 049 and [Issue #45](https://github.com/batuzunoglu/scientific-experiment-selection/issues/45), including the three new selection rules, unchanged V1, Random and Coverage, four primary contrasts, paired seed/budget analysis, original-trajectory reproduction check and descriptive acquisition-order/nominal-positive diagnostics. D-025 records the decision. The 760 trajectories and 9,880 checkpoints remain planned counts. The exact formulas, assumptions, motivations and consulted sources in Entry 049 remain authoritative; no additional external source or new scientific premise was used for this approval entry.

**Scope and next gate.** Researcher approved integration of the documentation proposal PR #46. Codex is the implementation owner only after the researcher sends the bounded task prompt. Freeze exact protocol and comparison reporting before evaluating, preserve original results and log every implementation decision, source, assumption, parameter, command, test, outcome and limitation with manuscript-ready detail. Keep progressive context loading and full append-only records. The exposed synthetic grid is development evidence, not an independent test. No measured-data or Exp8 access, change to frozen policy/model/generator, V2, EIG, RL or SLM work. No new simulations, fits or code implementation performed by ChatGPT at this gate. Stop subsequent implementation at a draft PR for scientific review.

## Entry 051 — 2026-12-02 — Issue #45 pre-evaluation implementation and reporting freeze

**Question and authority.** Does the advantage observed for V1 in Entry 046 persist after controlling for early access to TFA, source difficulty, or updating the classifier without the shared shift? This is the bounded implementation delegated by the researcher to Codex in the task prompt and approved by [Issue #45's researcher approval](https://github.com/batuzunoglu/scientific-experiment-selection/issues/45#issuecomment-7367942558), D-025 and Entries 049–050, committed in documentation PR #46 (base `f927a38`). The scientific gate is a draft PR for the Researcher and ChatGPT. Evidence from this previously exposed grid is exploratory.

**Frozen inputs and learner.** Copy the *protocol*, by reusing the original generator, preparation roles, acquisition loop, learner, and baseline runner from Issue #41 (PR #43, `179316be`). Entry 045 specifies the complete two-peak spectral equation, magnitudes and keyed PCG64 streams. There are 19 regimes, paired seeds 101–105, 18 source, 12 candidate and 36 independent evaluator preparations (six TFA), and three technical wells per preparation. Candidate and evaluator draws differ, with a common synthetic target transformation. Raw/Full is the 176-channel vector on 350–700 nm at 2 nm spacing. Use a fresh weighted StandardScaler and L2 binary Logistic Regression at every checkpoint. Each training well in group \(g\) receives \(N/(G n_g)\), with \(N\) training wells across \(G\) preparations and \(n_g\) wells in the preparation. The unchanged recipe uses \(C=1\), L-BFGS, tolerance \(10^{-4}\), at most 5000 iterations, random state 0, an intercept, fresh fits and no class weighting. All acquisition costs are one proxy unit per complete preparation. Random uses the original seeds 7, 11, 19. A scenario is one regime and seed. The fixed denominator is 95 scenarios × 8 trajectories = 760 trajectories, each with checkpoints 0–12, for 9,880 planned checkpoints.

**Selection equations.** Write \(y_c=1\) for nominal TFA and zero otherwise, \(U_k\) for affordable unselected conditions after budget \(k\), and \(A_k\) for the ordered acquired conditions. \(\mu_c^S\) and \(\mu_c^T\) are arithmetic means over the source and revealed target wells for condition \(c\), respectively. With fresh training-only scaler \(z_k\), LR weights \(\beta_k\) and intercept \(b_k\), let \(p_k(x)=1/(1+\exp[-(\beta_k^\top z_k(x)+b_k)])\). Define \(q_{c,k}(x)=p_k(x)\) if \(y_c=1\), otherwise \(1-p_k(x)\), and \(L_k(c,d)=-\ln\max[q_{c,k}(\mu_c^S+d),10^{-12}]\). Full V1 maximizes \(L_k(c,\Delta_k)\) over \(U_k\), where \(\Delta_0=0\) and \(\Delta_k=k^{-1}\sum_{c\in A_k}(\mu_c^T-\mu_c^S)\) for positive \(k\).

- TFA-first + Coverage chooses the lexically least affordable nominal TFA, TFA_20 before TFA_5 in this pool. Once no affordable TFA remains it calls Coverage with all acquired designs. Coverage maximizes the number of analyte and concentration factor levels absent from the acquisition history. No model or spectra enter the TFA-first decision.
- Frozen Source Difficulty calculates \(L_0(c,0)\) once using the source-only fitted model and stores ranks over the original pool, in decreasing score and then ascending group ID. It selects the best stored rank in \(U_k\) at every step. Refitting after acquisition remains part of evaluation.
- Updated LR / Zero Shift maximizes \(L_k(c,0)\) over \(U_k\) using the current scaler and LR. The probabilities change after refit. It uses source prototype spectra and no residual estimate. All exact score ties go to the lexically least ID. Hypothetical spectra serve only to rank candidates. The learner fits exclusively on observed source and acquired groups. The evaluator runs on a clone, and its data, predictions and scores are absent from selectors.

**Frozen analysis.** For each held-out preparation \(g\), correctness \(r_g\) is the fraction of its three wells classified correctly. Sensitivity and specificity are the means of \(r_g\) over the positive and negative evaluator preparations. BA is their arithmetic mean. Record all three metrics at every budget and their early (0–3) and full (0–12) arithmetic checkpoint means. For each metric \(M\) use signed paired differences \(d_{a,b,M}(k)=M_a(k)-M_b(k)\) within a scenario and window mean \(\bar d_{a,b,M}=|W|^{-1}\sum_{k\in W}d_{a,b,M}(k)\). The four primary contrasts in order are TFA-first minus Coverage, Updated LR / Zero Shift minus Frozen Source Difficulty, V1 minus Updated LR / Zero Shift, and V1 minus TFA-first. Keep V1 minus Frozen Source Difficulty and the original V1 minus Random and Coverage as descriptive secondary comparisons. Random first averages the three complete orderings per scenario. Report descriptive means, sample SD \(\sqrt{\sum_i(x_i-\bar x)^2/(n-1)}\) when \(n>1\), and valid \(n\) by regime. Report grid summaries as equally weighted valid scenarios and BA win/tie/loss counts with tolerance \(10^{-12}\). Mark any comparison with an incomplete constituent undefined, including a missing Random seed. Retain every trajectory and checkpoint slot with an error or unavailable status where applicable. Retain ceiling checkpoints (BA exactly 1) and classification failures (including zero sensitivity or specificity) in the exports. No interpolation or inferential tests.

**Acquisition diagnostics and reproduction.** For each order record \(\sum_{i=1}^k y_{c_i}\) by budget (zero at budget zero); the first divergence is the smallest positive budget at which the acquisition IDs differ, or blank for identical complete orders. Undefined pairs are flagged separately. Random's pooled curve has no single acquisition order. Check exact acquisition IDs, costs and all three metrics at each of 6,175 historical checkpoints, and compare role fingerprints for all 95 scenarios. The reproduction source is the pinned Issue #41 checkpoint CSV and summary JSON below. A mismatch is a failed verification, never a reason to tune. Verify before analysis interpretation and report independent code/artifact reproduction. Output tabular metrics, trajectory and pair status, per-scenario reproduction, and regime summaries. Plan a figure for primary signed BA contrasts across all regimes and one for all three classification metrics and cumulative TFA acquisition by regime and budget.

**Alternatives, sources and limitations.** Entry 046 motivates early positive acquisition as an alternative to beneficial shift estimation. Following researcher approval, use these rule-level interventions on their realized histories rather than an unapproved synchronized-history or factorial design. The ranking controls are original project decisions. The abstract and introduction of Sheikholeslami, Meister, Wang, Payberah, Vlassov and Dowling (2021), *AutoAblation: Automated Parallel Ablation Studies for Deep Learning*, support controlled removal and comparative measurement as a general approach. [Author PDF](https://dcatkth.github.io/papers/autoablation.pdf) · [DOI](https://doi.org/10.1145/3437984.3458834)
Settles (2009), *Active Learning Literature Survey*, UW–Madison TR1648, frames data selection in the classic unknown-label setting. Here the nominal class is known and the response is unobserved. Relative differences between policies can depend on diverging training histories and do not identify additive causal contributions. Calibration, future batches, unseen nominal conditions and physical cost are outside the estimand. [University archive](https://minds.wisc.edu/items/37538f44-36ae-413e-8967-e6c831e17a8e)

**Pre-fit evidence.** Before ablation policy evaluation, pinned the generator SHA-256 `895e2d0fe9a6f2819a232e7e766e4077c297896c9329ae1d05087eae54edc858`, historical checkpoint CSV `aea24b1876f8282562adb4306d3737aeba954f21cbd5b872816c6523dc8de710`, and historical summary JSON `39eb2c4ef670b4e01ad57ca6d226e5ebb5f5d87eeee226c91a05e2fe2e3ba2ea` from `docs/results/multi_scenario/`. Python 3.12.14 and the existing exact dependency pins are available. No ablation results at this freeze. Next execute the frozen benchmark and append outcomes in a separate entry.

**Machine-readable freeze.** Ran `.venv/bin/python -m scientific_experiment_selection.ablation_benchmark --protocol > docs/results/adaptive_ablation/protocol.json` before the first full-matrix evaluation. The ablation protocol's canonical JSON SHA-256 is `e25f09dae0c7bd40170cd5816636158408bcd1945780f632c187bc138f62afe2`. The embedded original protocol hashes to `9fff7601c57b57497809505b25e233380f492af58dc9e101c2ef63ea760956fe`, exactly as recorded in Entry 045. The 160 baseline tests and 12 targeted implementation tests passed before the full run. Those tests exercised small fixture fits and synthetic reporting values without examining ablation performance on the grid.

## Entry 052 — 2026-12-02 — Issue #45 full ablation results and review handoff

**Question, authority and provenance.** What part of V1's previously observed budget efficiency is reproduced by early TFA acquisition, by a frozen source ranking, or by current LR probabilities with a zero shift? Codex ran the researcher-approved Issue #45 / D-025 study using Entry 051's freeze commit `e91decc`. Entries 041–042 provide the score and information boundaries. Entry 045 provides all generator parameters, seed derivation, concentration and species levels, preparation roles, learner settings and metric formulas. Entries 046 and 049–050 give the prior evidence, alternatives, scientific rationale and approval. The externally supported framing is controlled component comparison and learning from chosen training cases, as documented and sourced in Entry 051. The precise rules, windows, contrasts, assumptions and observed effects are project-specific.

**Implementation.** `adaptive_ablation.py` reuses the nominal Coverage selector and the Raw/Full source prototype and nominal-class loss utilities. TFA-first receives the prospective design and full acquisition-design history through the unchanged engine. Frozen Difficulty initializes an immutable ranking on the first decision after the source-only fit. Its subsequent selection calls receive only the ranked IDs and currently affordable candidates. Updated LR / Zero Shift passes immutable source prototypes and a numeric probability snapshot of the current fitted scaler and LR for each decision. Both difficulty controls use the same 176-element zero vector, probability floor and lexical tie resolution as V1 at budget zero. Candidate costs, whole-preparation reveals, observed-only fits and fixed-evaluator scoring use the unchanged engine. The full V1 selector and originals run from the existing Issue #41 entry point. The new benchmark writes separate exports and checks the checksums of its historical references and generator before fitting. Cross-file tests independently reconstruct paired values, windows and order diagnostics. The plain Python runner uses scope-limited data interfaces within one process.

**Execution and peer-checkable evidence.** All 95 scenarios, 760 trajectories, 9,880 checkpoint fits and scores completed. Every fit converged (maximum 38 L-BFGS iterations); zero execution failures. The 475 original trajectories matched every published action ID, acquisition cost, BA, sensitivity and specificity at 6,175 checkpoints. All 95 source/acquisition/evaluator fingerprint triples matched. All eight policies shared identical metrics at budget zero and budget 12 within each scenario. These are observed outputs for fabricated spectra. The [protocol](results/adaptive_ablation/protocol.json), [summary](results/adaptive_ablation/summary.json), [checkpoints](results/adaptive_ablation/checkpoints.csv), [trajectory status](results/adaptive_ablation/trajectories.csv), [paired checkpoints](results/adaptive_ablation/paired_differences.csv), [paired windows and orders](results/adaptive_ablation/paired_windows.csv) and [reproduction checks](results/adaptive_ablation/reproduction.csv) record the complete evidence.

**Primary BA contrasts.** Signed differences are in percentage points. Estimates are means ± descriptive sample SD across the 95 matched scenarios. Win/tie/loss uses the frozen tolerance \(10^{-12}\) on the unit BA scale. Every window below has 95 valid pairs. The rightmost column counts all 1,235 matched checkpoints per contrast. Scenario seeds share random draws across regimes, and budgets share acquisition histories.

| Left minus right | Early mean BA Δ (0–3) | Early W/T/L | Full mean BA Δ (0–12) | Full W/T/L | Checkpoint W/T/L |
| --- | ---: | :---: | ---: | :---: | :---: |
| TFA-first + Coverage − Coverage | +5.365 ± 12.140 | 20/75/0 | +4.350 ± 9.198 | 20/75/0 | 153/1082/0 |
| Updated LR / Zero Shift − Frozen Source Difficulty | −0.523 ± 3.364 | 5/85/5 | −0.187 ± 1.235 | 4/84/7 | 22/1190/23 |
| Adaptive V1 − Updated LR / Zero Shift | +0.620 ± 3.235 | 5/89/1 | +0.220 ± 1.156 | 6/88/1 | 11/1222/2 |
| Adaptive V1 − TFA-first + Coverage | +0.146 ± 0.970 | 5/89/1 | −0.00090 ± 0.531 | 3/89/3 | 20/1188/27 |

**Regime variation.** Each cell gives early and full signed BA differences in percentage points as mean ± SD of five paired seeds. The other 15 regimes have zero BA difference at every primary contrast checkpoint. Exact outcomes for every seed and metric are in the exports. [Primary contrast figure](figures/adaptive_ablation/primary-paired-contrasts.pdf)

| Regime | TFA-first − Coverage, early / full | Updated − Frozen, early / full | V1 − Updated, early / full | V1 − TFA-first, early / full |
| --- | --- | --- | --- | --- |
| Analyte-dependent moderate | +37.083 ± 0.932 / +19.103 ± 0.287 | 0 / −0.043 ± 0.096 | 0 / +0.043 ± 0.096 | 0 / 0 |
| Analyte-dependent strong | +29.361 ± 1.627 / +30.744 ± 1.552 | −13.000 ± 5.872 / −4.556 ± 2.512 | +13.000 ± 5.872 / +4.513 ± 2.488 | +0.139 ± 0.311 / +0.085 ± 0.191 |
| Combined moderate | +31.444 ± 8.569 / +17.581 ± 2.488 | 0 / 0 | 0 / 0 | 0 / 0 |
| Combined strong | +4.056 ± 4.133 / +15.231 ± 10.732 | +3.056 ± 3.869 / +1.051 ± 1.741 | −1.222 ± 2.733 / −0.376 ± 0.841 | +2.639 ± 3.713 / −0.103 ± 2.565 |

The secondary V1 minus Frozen mean BA differences were +0.096 points early and +0.033 full (5/90/0 and 4/89/2). The historical V1 minus Random comparisons were +3.878 and +2.700 points (19/75/1 and 20/75/0). The historical V1 minus Coverage comparisons were +5.512 and +4.350 points (20/75/0 in both windows).

**Absolute performance and TFA acquisition.** Each metric triplet is BA, sensitivity, specificity. Values are mean window scores across the 95 scenarios. The Random row first averages all three sequences within a scenario. The cumulative TFA count of two at budget 12 follows from acquiring the complete candidate pool.

| Policy | Early 0–3 (BA, Sens., Spec.) | Full 0–12 (BA, Sens., Spec.) | Mean TFA count at budgets 1, 2, 3 |
| --- | --- | --- | --- |
| Random mean | .9107, .8304, .9910 | .9482, .8993, .9971 | .333, .333, .333 |
| Coverage | .8943, .7915, .9972 | .9317, .8643, .9991 | 0, 0, 0 |
| Adaptive V1 | .9495, .9396, .9593 | .9752, .9651, .9852 | 1, 1.768, 2 |
| TFA-first + Coverage | .9480, .9404, .9556 | .9752, .9666, .9837 | 1, 2, 2 |
| Frozen Source Difficulty | .9485, .9401, .9569 | .9748, .9664, .9833 | 1, 2, 2 |
| Updated LR / Zero Shift | .9433, .9247, .9618 | .9730, .9600, .9860 | 1, 1.821, 1.895 |

Full V1, all three new controls and Random seed 19 selected TFA_20 first in all 95 scenarios. Coverage, Random 7 and Random 11 first selected PFBA_10, PFNA_5 and PFOA_20, respectively. TFA-first and Frozen acquired both TFA candidates by budget 2 in all 95 scenarios. V1 did so in 73, and Updated LR / Zero Shift in 78. TFA-first diverged from Coverage at budget 1 in every scenario. Updated vs Frozen first diverged at budget 2 in 17 scenarios, at budgets 3–9 in 76, and had identical orders in two. V1 vs Updated first diverged at budget 2 in 37 scenarios and had identical full orders in 58. V1 vs TFA-first diverged at budgets 2, 3 and 4 in 22, 70 and three cases, respectively. V1 and TFA-first had the same full-window mean BA within tolerance in 89 scenarios despite order differences in all 95. [Metrics and acquisition curves by regime](figures/adaptive_ablation/metrics-and-tfa-by-regime.pdf)

**Null and negative evidence.** Fourteen regimes were all-ceiling across seeds, policies and budgets. In total 8,809 of 9,880 checkpoints had BA 1, with 73 always-perfect scenarios and 74 perfect at budget zero. This also corrects the prose count in Entry 046. Direct recalculation of the pinned Issue #41 CSV gives 74 baseline-perfect and 73 always-perfect historical scenarios. Combined moderate, seed 103 started perfect and V1 fell to BA 0.511 at budget 2 (sensitivity 1, specificity 0.022). The old CSV and the 5,406 historical ceiling checkpoints remain intact.

There were 461 checkpoints at zero sensitivity and 50 at zero specificity. The latter all occurred in combined-strong. All four targeted policies had sensitivity 1 and specificity 0 at budget 1 in all five combined-strong seeds. At budget 2, TFA-first and Frozen still averaged sensitivity 1 and specificity 0. V1 averaged 0.944 and 0.173, and Updated averaged 0.844 and 0.371. All policies ended in that regime at mean BA 0.731, sensitivity 0.467 and specificity 0.996. The largest V1 checkpoint deficit versus Updated was −24.44 BA points in combined-strong, seed 101, budget 2 (sensitivity +50.00 points, specificity −98.89). The largest V1 deficit versus TFA-first was −13.89 points in combined-strong, seed 103, budget 6. The largest checkpoint loss of Updated versus Frozen was −36.11 points in analyte-dependent-strong, seed 101, budget 2. These classification failures and reversals coexist with successful optimization.

**Interpretation.** Early TFA acquisition reproduced most of V1's advantage over Coverage on this exposed grid. In analyte-dependent-strong, Frozen, TFA-first and full V1 purchased both TFA candidates by budget 2, yielding mean BA 1.000 with sensitivity and specificity 1.000. Updated LR / Zero Shift had acquired just one in each seed and averaged BA 0.686 (sensitivity 0.378, specificity 0.993). Across these five seeds its early mean BA trailed both Frozen and V1 by 13.0 points. The shared shift benefited that comparison in this regime and changed the route by which V1 reached a ranking also attainable with static controls. Under combined-strong shifts the direction of the mean contrast reversed. Relative to TFA-first the full V1 rule had a negligible grid-average full-window difference and mixed signs at individual checkpoints. None of the contrasts assigns additive causal fractions, and the simple positive-priority rule uses a nominal class prior supplied by the design.

**Limitations and decision gate.** Five paired seeds, shared across regimes, describe the fixed generator only. The many ceilings reduce discrimination between rules. The independent evaluator preparations share each synthetic target transformation and use the original set of nominal recipes. Technical wells do not supply independent batches. The synthetic shift ranges, simple spectral shapes, costs and binary labels do not establish physical portability or future generalization. No new measured data, Exp8 outcomes, or physical measurements entered the study, and no development beyond the approved V1 ablation was performed. Full commands, dependency pins, figure render and checksum evidence belong to the [run record](EXPERIMENT_TEMPLATE.md#run-record--adaptive-v1-ablation-issue-45-2026-12-02). Next decision belongs to the Researcher and ChatGPT at the draft PR. A fresh confirmatory evaluation would require separate approval and a new preregistered grid.

**Verification and correction during execution.** The first full run and an independent run completed all fits and matched each other's artifacts. Audit found that the summary's pair-status counter read the adjacent primary-contrast flag from the export tuple. It recorded 380/285 by flag instead of 665 defined and zero undefined by pair status. The paired rows and scores were correct. A regression test failed against that initial summary. The implementation now counts actual defined pairs in the scenario results. With the same frozen policies, seeds and protocol, two full re-executions produced byte-identical numerical tables, summaries and PDFs. All five checkpoint, trajectory, paired and reproduction CSVs are byte-identical to the first run. Parsing the first and final summary confirms that only the pair-status total changed. Earlier unit-test checks exposed an incorrect tie fixture and a missing-checkpoint serialization error under injected failure; both were corrected before matrix execution. Full verification on Python 3.12.14 passed 175 tests with pinned NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2, joblib 1.5.2 and threadpoolctl 3.6.0. The base Python suite reported 175 collected and 38 optional-ML skips. Matplotlib 3.10.7 rendered two vector PDFs, and Poppler rendering enabled visual review of all 20 pages. Exact commands and checksums are in the run record.

## Entry 053 — 2026-12-03 — Ablation scientific review and integration

The researcher authorized merge of PR #47 after the scientific review. PR #47 was squash-merged to main at 770dd123. The review at head 036f836 inspected the selector implementation, runner, tests, pre-evaluation freeze commit e91decc, D-025, Entries 051–052 and numerical exports. ChatGPT recomputed all seven contrasts from the 665 paired-window rows, including the four primary means and win/tie/loss counts, and confirmed the historical ceiling correction (74 perfect at budget zero, 73 always-perfect, 5,406 ceiling checkpoints) against the original 6,175-row CSV. The 475 archived reproduction rows report exact matches. Original notebook text was preserved. All three CI workflows passed before the ready-for-review transition. Local 175 tests and byte-identical reruns are Codex-reported, not independently executed by ChatGPT. See PR #47 review 6163950061 and Entry 052.

The full-window mean advantage of V1 over TFA-first + Coverage was approximately -0.00090 percentage points; early-window +0.146 pp. V1 minus Updated LR / Zero Shift was +0.620 pp early and +0.220 pp full, with regime-dependent reversals. This is exploratory evidence on the exposed grid, not proof of equivalence, additive causal attribution, or physical validation. TFA-first is a required comparator in subsequent studies. No new fit, dataset access or scientific method was authorized by the merge. Exp8 remains locked. The researcher agreed to continue scientific design of a broader simulation study, not yet to execute a specific new protocol.

## Entry 054 — 2026-12-03 — Proposed broader synthetic benchmark and reserved evaluation

**Question and motivation.** Does frozen Adaptive V1 improve cost-aware classification under a broader set of spectral separation and target-batch perturbations compared with the strong simple controls identified by D-025? The prior 73 always-perfect scenarios out of 95 and TFA-specific stress limit discrimination. We seek a broader challenge, not a generator tuned to favor our own algorithm. The full proposal is [Issue #48](https://github.com/batuzunoglu/scientific-experiment-selection/issues/48); it is not approved for implementation or execution.

**Exact proposed generator.** Retain the original nominal design, wavelength grid, baseline and preparation structure of Entry 045. For analyte a at concentration m, original peak amplitudes (A_a,B_a) are (.70,.22) for TFA and (.15+.01*j,.62) for other species with j=1..5 in SPECIES order. The common anchor (.44,.42) is the equal-class midpoint of TFA and mean non-TFA amplitudes. In source and target use A'_a=.44+rho(A_a-.44), B'_a=.42+rho(B_a-.42), rho in {1,.5,.25}. Define t_lambda=(lambda-525)/175. The proposed spectrum for one well is
\[
x(\lambda)=.12+.0005m+.00002m(\lambda-350)+\beta_0+\beta_1 t_\lambda+.005 U_g
+\exp(.02 V_g+\gamma)\left[A'_a\exp(-h_{a,m})\exp(-((\lambda-420-\delta)/28)^2)+B'_a\exp(h_{a,m})\exp(-((\lambda-518-\delta)/34)^2)\right]+\sqrt{.003^2+\sigma_{\rm extra}^2}\,Z_{g,w,\lambda}.
\]
Here U_g,V_g and Z are independent standard normals (the first two shared by three wells of one preparation); beta_0 and beta_1 are offset and tilt (AU), gamma log gain, delta wavelength displacement (nm), sigma_extra technical noise SD (AU). Source transformation is zero; all terms and no clipping follow the historical generator except separation and h. No claim that this is a physical chemistry model. All target mechanisms and exact proposed draws below use the same independent preparation roles, and the evaluator shares the target transformation but not preparations.

**Proposed protocol (Issue #48 snapshot).** The following preserves the design, parameters, analysis, sources and review boundary as proposed:

## Aim and status
**Proposal, not approved for implementation or execution.** Researcher + ChatGPT design; Codex only after explicit task delegation. Extend the synthetic benchmark in a new module/version without editing Issue #41 or #45 code, artifacts, frozen policies, learner, or data. PR #47 merged at 770dd123; Entry 052 shows TFA-first nearly matches V1 overall, V1's residual estimate has conditional benefits, and 73/95 scenarios are always perfect. Test the frozen policies under broader mechanisms, not tune a simulator to make V1 win.

## Proposed data-generating mechanisms
Retain the Issue #41 grid (350–700 nm, 2 nm), six nominal species and 5/10/20 ppm, 18 source preparations, 12 acquisition preparations, 36 independent evaluator preparations, three wells each, labels and unit costs. Reuse the original two-Gaussian equation, baseline and noise terms and role design from Entry 045. Let A_a,B_a be the original peak amplitudes. Replace them in both source and target by A'_a=.44+rho(A_a-.44), B'_a=.42+rho(B_a-.42), rho in {1,.5,.25}. The common anchor is the equal-class midpoint of the original TFA peak pair (.70,.22) and mean non-TFA pair (.18,.62). rho=1 preserves original nominal separation, while smaller rho reduces peak-amplitude separation without asserting a particular accuracy or physical calibration.

Use two target severity levels, moderate and strong, with existing global shift tuples (offset magnitude .08/.16 AU, tilt .04/.08 AU, log gain .30/.60, wavelength displacement 6/12 nm, extra noise SD .020/.050 AU), and analyte-specific log ratio magnitude q=.60/1.20. Global offset/tilt/gain/displacement receive independent signs, noise remains positive. For condition a,m replace the old TFA-only h by h(a,m) in the same exp(-h) and exp(h) peak factors. Source has zero target transformation. Families:
- control: all target shifts zero.
- common: global tuple only, h=0.
- TFA-only: h=q*s_TFA on TFA only, global zero.
- single-other: one non-TFA species, h=q*s_a there only, global zero; select index (seed-201) mod 5 from PFPA/PFBA/PFHxA/PFOA/PFNA for development and (seed-301) mod 5 for reserved evaluation. Each species represented equally within each set.
- all-other: h=q*s_all for all five non-TFA species only, global zero.
- heterogeneous: h=q*(u_a+v_a*(m-10)/10)/2 for all species, u_a,v_a independent Uniform[-1,1]; global zero. Bounded |h|<=q.
- combined: common global tuple plus heterogeneous h.
Use the full factorial crossing of three rho levels and control plus six families at two magnitudes: 39 regimes. Both directions of signed analyte changes are possible. No assumption that this eliminates ceiling or that all settings are physically plausible. No new concentration-dependent source chemistry or measured calibration.

## Randomness, isolation and budgets
Development seeds 201–205; reserve 301–310 for a later separately approved evaluation after policies/protocol freeze. Do not generate, inspect, score or tune on reserved seeds during development; public seed IDs are a procedural lock, not secret data. New PCG64/SeedSequence namespace prefix 20261203. Batch draws entropy [20261203, seed, 0]: in fixed order four global signs (offset, tilt, gain, displacement), six species signs (SPECIES order), one all-other sign (integer 0/1 mapped to -1/+1), six u then six v uniform [-1,1]. Preparation keys [20261203,seed,role_index,condition_index,preparation_index], roles 1 source,2 acquisition,3 evaluation, original condition order, original preparation-normal and well/channel-normal draw shapes. Pair draws across all regimes and rho within each seed; use independent role streams. Same target transformation for acquisition and evaluation within a scenario; evaluator data and scores hidden from selectors. Preserve original source/evaluation group definitions. The new seed namespace and mechanisms are fresh synthetic evidence, not independent physical batches; shared seeds across regimes are not independent replicates.

## Methods and analysis
Keep six policies exactly as PR #47, Random 7/11/19 (mean within scenario), eight trajectories per scenario, budgets 0–12. Development 39*5=195 scenarios, 1,560 trajectories, 20,280 checkpoints planned. Reserve 39*10=390 later scenarios, not authorized to execute. Primary descriptive contrast V1 minus TFA-first + Coverage, early mean BA k=0..3; retain full-window means and all D-025 contrasts, BA/sensitivity/specificity, ties, per-budget curves, failures, TFA counts, order divergence and ceiling counts. Report by source separation/family/severity/seed, paired mean and sample SD across five seeds, and descriptive Monte Carlo SE (SD/sqrt(5)); for whole-grid summaries use each seed's equally weighted mean over all regimes before computing SD/MCSE across five seed means, not treating 195 correlated scenarios as independent. Report valid denominators and undefined incomplete pairs; do not impute. Five seeds are a bounded development diagnostic, not a precision/power justification; future independent replication size separately reviewed. No policy changes or scenario tuning after viewing development outcomes; proposed future changes are new decisions. Record all cases, even all-ceiling or chance-level regimes, with separate artifacts.

## Sources and gate
Morris, White & Crowther (2019), Using simulation studies to evaluate statistical methods, Statistics in Medicine 38:2074–2102, DOI 10.1002/sim.8086 (https://doi.org/10.1002/sim.8086): ADEMP structure, controlled mechanisms and Monte Carlo uncertainty. Our rho anchors, shift families, magnitudes, seed allocation and fixed policies are original illustrative design choices motivated by Entries 045–046, 051–052 and PR #47, not literature-calibrated PFAS response models. Before coding, review and approve the exact design, document approval, freeze manifest and test generator determinism, independence, legacy preservation and no evaluator leakage. Stop at draft PR after bounded authorized development run. No reserved-seed runs, measured data, Exp8, V2 policy, RL or SLM work.

**Clarifications and limitations.** For each metric/contrast, calculate a whole-grid seed mean only if all 39 regime pairs for that seed are defined; otherwise the macro mean for that seed is undefined. Report valid seed counts, use SD/sqrt(n_valid) only with at least two independent seeds, and do not present these descriptive Monte Carlo errors as confidence about real experiments. The single-other balanced assignment confounds individual non-TFA identity with seed in the five-seed development set; no species-specific superiority estimate is intended. Reserved seed IDs are public and protected by process, not secret. The locked set is held back for a future separately approved frozen-policy evaluation; development results cannot establish confirmatory superiority. No runs, new model fits, data access, or code implementation occurred for this proposal.

## Entry 055 — 2026-12-03 — Reassessment of research direction and approval of feasibility audit

**Question and alternatives.** Before approving Issue #48, the researcher proposed using the existing six individual PFAS identities, mixtures and batch blanks rather than generating more artificial difficulty for the binary task. We independently reassessed continuity: PROJECT_CHARTER.md and D-010/D-012 originally define six-class identity and known-identity concentration regression as coequal initial analytical tasks. D-022 specifically scoped binary Raw/Full LR and V1 to the first synthetic benchmark, not the entire project. The core NES research question (improving predictive performance under laboratory change with fewer/cost-aware acquisitions) remains unchanged. Binary results are historical evidence, not multiclass claims. Existing random/coverage and grouped acquisition mechanics can be reused; a multiclass learner/score and evaluation must be separately designed. TFA-first's near-tie with V1 and 73 always-perfect scenarios motivate reconsidering testbed informativeness, not selecting a task to favor our policy.

**Evidence and rationale.** EXP3_ELIGIBILITY_AUDIT.md, PHASE_B_LOGO_PLAN.md and RAW_LABEL_JOIN_AUDIT.md record 70 Exp3 wells in 18 nominal preparation groups (six species × 5/10/20 ppm), 35 Exp5 acquisition wells in 12 groups and 18 fixed evaluation wells in six groups; technical wells are not independent preparations. MEASURED_PILOT_RESULTS.md records exposed retrospective binary results, not multiclass separability. DATASET_RECONCILIATION_REVIEW.md records unresolved All6_QC recipe conflicts, QC conflicts and missing-versus-zero mixture components. EXPERIMENT_LABEL_MASTER_REGISTER.md records private source provenance and does not itself grant access. Spectral overlap could expose a meaningful classification challenge or an analytical identifiability limit; distinguish these empirically. Mixtures require multilabel or composition regression and may have non-additive chemical responses; blanks may provide batch information but are not automatically a valid correction for analyte-specific changes. No conclusion of suitability follows from metadata counts alone.

**Researcher approval and bounds.** Researcher agreed to the feasibility-audit-first direction. Defer Issue #48 and preserve Entry 054 and all earlier evidence, rather than approve broader synthetic execution. Issue #50 defines the next bounded task: local read-only metadata audit of Exp3–Exp7, preserving original roles, exclusions, uncertain labels, and QC flags; Exp1/2 out of scope; Exp8 locked. Single-analyte/mixture/blank/QC coverage, preparation evidence, recipe gaps, and batch comparability are assessed with aggregates only. Exp6 historically external-test and Exp7 mixture-development role preserved. No model fit, new split, policy modification, raw-spectrum inspection, simulation, chemistry verification, or publication of private records authorized. A later spectrum-QC phase needs its own explicit scope approval; multiclass, concentration, mixture and blank-informed model protocols remain decisions after feasibility review. Codex audit owner after bounded task prompt; researcher + ChatGPT review. No new raw data or private records accessed for this proposal.

**Sources.** Internal project sources above, D-010/D-012/D-022/D-025, Entries 045–046/051–054, PR #47 and Issue #50 at main 770dd123. No additional external literature was consulted for this project-scope and inventory decision; no physical or ML outcome inferred. Preserve previously recorded ADEMP source for the deferred simulation design.

## Entry 056 — 2026-12-03 — Stage A dataset feasibility audit

**Question, authority and status.** Can the current Ce–ARS records support
six-class single-analyte identity, known-identity concentration regression,
multilabel mixture identity, multi-output mixture concentration regression,
or blank-informed experiment selection? Codex executed the bounded Stage A
metadata audit assigned by the researcher under Issue #50 (no comments at
execution), D-026 and Entry 055. Researcher and ChatGPT own scientific review.
Base `b36ec0d`, branch `analysis/dataset-feasibility-audit`. The user-authorized
publication consists of an aggregate report, reproducible audit script and
research records in a Draft PR. Exp8 remains locked. No raw data read, new model
fit, new synthetic data, new split, policy change, chemical adjudication or
additional research approval is associated with this run.

**Evidence and rationale.** The private label master registered in Entry 033
(commit `8c62774`) supplies nominal sample type, code, plate, component fields,
QC/action and technical replicate indices. The October reconciliation and
execution review at `55a4119` supply the tracked condition/presence reference
and separately documented plan-vs-execution, recipe and QC conflicts. D-016–020,
Entries 017–026 and the LOGO plan (`4bcf509`) prescribe Exp3 exclusions,
shared-solution grouping and provisional-label handling. Entry 032 and
`8beacea` supply the historical exclusions reused by the script. Entry 034,
the fixed split constants and the retrospective pilot report (`cf0084f`)
supply the Exp3/5 historical roles and exposure. D-010/D-012, D-021/D-022 and
the charter supply continuity with the separate analytical objectives and the
Raw control. [Complete sources and audit tables](DATASET_FEASIBILITY_AUDIT.md).
No external literature was consulted. The proposed QC metrics and thresholds
for file integrity are project choices based on the historical export contract,
rather than evidence of Ce–ARS performance.

**Counting rules, alternatives and safeguards.** Opening the combined sheet
or repeating the raw-column audit would exceed the bounded scope. The reader
opens five named worksheet members (Exp3–Exp7) from the registered metadata
package and reads inline cell text. It stops on shared-string references, so the
workbook-wide shared-string table stays unread. No combined or locked sheet is
read. The October CSV parser selects allowed experiment prefixes
before parsing records. The counted coordinates are 96 per plate. The primary
sample category comes from source type, with blanks counted as blanks even
when their partition is QC and pure standards in mixture workflows counted in
their original role. Within each category a distinct (experiment, condition
code) is one grouping proxy. Keep the master QC and historical review flags
as potentially overlapping evidence. Alternatives rejected were counting wells
as independent preparations, moving controls between roles on chemistry alone,
and taking model-use flags as sufficient eligibility. Six component fields
form the nominal ppm vector. We count positives, explicit zeros and missing
cells separately and test the reported total against the sum only for complete
vectors. Internal agreement establishes documentary consistency. No source
label or missing value is revised. The original workbook fingerprint in the
register is historical. This run computes a local SHA-256 of the canonical
JSON serialization of the decoded allowlisted records, preserving source row
order and sorting object keys. No entire workbook or raw file was rehashed.

**Observed metadata.** Master and October records agreed on recorded presence
and nominal condition code in all **480** locations, with **396** recorded
populated and **84** unused. Individual/mixture-role/blank/other-QC counts were
72/0/10/14 (Exp3), 0/72/4/8 (Exp4), 54/3/6/9 (Exp5), 0/48/6/12 (Exp6) and
0/72/6/0 (Exp7). There were no unclassified records. Group proxies for those
four categories totaled 36/61/6/11. D-016 removes two primary Exp3 individuals
with the parent condition retained, and the historical Exp5 exclusion leaves
53 from 54 nominal individuals. Existing source/acquisition/evaluation
70/35/18 wells in 18/12/6 groups are reproduced. Both historical Exp5 roles
cover six classes, with one evaluator group and concentration per class.
Only the Exp3 within-condition shared-solution relationship has researcher
confirmation. Repeat preparation identities, stock/batch dependencies and
blank matching by lot or time remain unverified. Five nominal reagent blank
groups cover 28 wells. One nominal water group supplies four wells; one
has an exclusion and a historical QC-action conflict. The master records
two reagent-blank review flags, one each in Exp5 and Exp7. Exp7's blank
location is supported more strongly than its reagent formulation. Same-plate
matching is the only established grouping for all five.

**Mixture evidence and uncertainty.** Exp4's 24 nominal groups (23 with
historical use retained) have complete fields and all total 10 ppm. Six
controls in that workflow are single-component. The excluded three-component
recipe has a three-well Exp5 replacement, with no independent preparation
confirmation. Historical Exp6 mixture external-test metadata have 12 complete
groups (two pure TFA groups), 5 or 15 ppm totals and 46/48 source-use wells.
Moving its samples into development would change their role. Exp7 remains
mixture development. Its 24 groups have one complete all-six group. The other
23 groups carry 201 blank fields across 69 wells where the plan records zero.
Six blank rows also have incomplete component fields. The audit preserves
missing values, despite any arithmetic consistency with the reported total.
Eleven All6 QC wells carry the two documented competing recipes (2.5+1.5
versus 5+1 ppm, both 10 ppm total) and remain QC-only. The historical sources
disagree on QC action for three Exp3 records and one Exp4 record. Compare
the complete per-species concentrations, support counts, role tallies and
flag tables using the report. Historical axes support a common 176-point
export grid from 350 to 700 nm at 2 nm spacing. Plate-specific instrument,
acquisition timing, pH, matrix, lot and preparation genealogy were not
established from the reviewed records. Composition and concentration differ
between mixture plates, confounding a batch-effect interpretation.

**Task judgments, alternatives and next decision.** Provisional six-class
development has structural coverage under the existing Exp3 LOGO plan.
Exp5 is retrospective. Known-identity regression is exploratory, with only
two concentration levels within class after a LOGO holdout. Partial mixture
classification development can use the complete nominal recipes for review,
with an explicit distinction between supported presence and uncertain
absence. Quantitative mixture benchmarking lacks independently varied and
matched concentration/preparation coverage. Total-only and per-component
questions should be reviewed separately. Blank-informed selection requires
a valid matched reagent blank and credible acquisition timing. Raw/no-blank
information is the comparison proposed for later review. These statements
are Stage A assessments, not approvals or measured separability or
predictive outcomes. A new prospective evaluation requires fresh,
independently prepared samples of all classes, group-disjoint acquisition
and test, verified stocks and a frozen protocol. Issue #48 remains deferred.

**Proposed spectrum QC (not run).** The [Stage B proposal](DATASET_FEASIBILITY_AUDIT.md#proposed-stage-b-spectrum-qc-for-separate-approval)
defines 205 eligible development well records on Exp3/4/5/7 and retains
Exp5 fixed evaluation and Exp6 external-test protection. Preregister exact
private well/file selections, then check the 176-point finite grid and
use pairwise raw spectral RMS distance, wavelength-wise group medians,
raw trapezoidal area and the 650–700 nm mean. Compare raw matched-condition
differences with within-group technical spread and, only with adequate
blank provenance, compare sample and reagent-blank change vectors.
Report group counts and ranges, including review-status sensitivity, without
treating related technical wells as independent. The report fixes the proposed
diagnostic definitions, record counts, controls and limitations. No automatic
threshold for separability, new transform, QC exclusion, performance metric
or adaptation policy has been chosen. Explicit researcher approval is
required before raw-spectrum access.

**Commands and verification.** Ran the exact [metadata command](DATASET_FEASIBILITY_AUDIT.md#sources-and-reproducibility)
on the controlled local copy and tracked reconciliation CSV under Python 3.13.13
with the standard library, without a seed. Two final runs with the local digest
produced byte-identical aggregate JSON with unchanged input sizes and modification
times. A wrong-format source invocation (use the reconciliation CSV as
`--master`) returned exit 1, no stdout and a redacted error. Auxiliary aggregate
assertions checked allowlisted plate keys, populated counts, Exp5 allocation,
the 11 All6 QC wells and Exp7's 201 missing cells and three complete wells.
ZIP read instrumentation confirmed five worksheet reads and two routing reads.
The initial scope assertion expected a shared-string read, then inspection
confirmed that the allowed sheets use inline text. The reader consequently
refuses shared-string access. A table check initially expected a trailing
space after each Markdown row. Comparing parsed cells confirmed the counts,
and byte-prefix checks confirmed the notebook, handoff and run-record history.
The first exploratory worksheet read assumed the first nonempty row was the
column header and stopped with a missing-column error. The final reader
requires the expected header fields and verified all five 96-location sheets.
The sandboxed CLI could not reach GitHub for Issue #50. The GitHub connector
supplied the issue and verified its empty comment thread.
`python3 -m unittest discover -s tests -p test_research_notebook_gate.py -v`
passed all 15 notebook workflow tests. No full local scientific suite was
run under the no-new-data and no-fitting scope.

**Files and handoff.** Added `scripts/audit_dataset_feasibility.py` and
`docs/DATASET_FEASIBILITY_AUDIT.md`. Appended the notebook, handoff and
experiment run record, and updated current state and notebook index.
The local optional provenance digest, source workbook, paths and per-well
mappings stay outside the commit. Existing scientific code, raw sources,
QC flags, labels, roles and archive entries remain intact. Next owner is
the Researcher with ChatGPT for review of the Stage A judgments and a
separate Stage B access decision. Stop at draft review.

## Entry 057 — 2026-12-03 — Controlled archive, evidence reconciliation and independent literature handoff

**Purpose and scope.** Researcher requested durable continuity before starting a new conversation. The code repository is public; raw research materials must remain in the separate verified private archive. Issue #52 records the separation. The researcher confirmed authorized archive sharing and a separate recoverable backup. Codex reported preservation of the in-scope source files with matching historical checksums; ChatGPT verified destination visibility, original archive commit, inventory tree and documentation, not raw bytes or independent backup recovery. Restricted holdout remains outside both working scopes. Original metadata, disagreements and historical QC roles remain intact.

**Scientific follow-up.** Stage A is still under review (Issue #50, PR #51, Entry 056). ChatGPT review 6182558464 requests dedicated synthetic parser regression tests and a precise, tested Stage B record allowlist and diagnostic definitions. Historical plan/label reconciliation may explain missing mixture component values; plan agreement does not establish execution. Researcher cannot independently recall additional preparation details. Prefer contemporaneous records and source-linked proposed corrections over retrospective guessing; keep unresolved claims explicit. Consider eligible QC standards separately as potential matched controls or additional development data only after scientific approval, preserving all original roles, exclusions and evaluation isolation. No new wet-lab work, spectral reads, fit, relabeling, split or selection policy approved.

**Independent literature work.** Researcher assigned Antigravity a public-literature-only task in an isolated workspace. The agent reported completing a review of PFAS optical discrimination, spectral mixture analysis, calibration transfer, blank-related adaptation and active learning under shift using OpenAlex, PubMed and Europe PMC. The complete report and licenses must be archived in controlled storage and independently checked before citing results or claiming novelty. Agent-reported citation verification is not independent validation. Record model/effort, version, sources, prompts, commands, usage where available, limitations and human verification. Detailed private handoff preserves the supplied completion summary and configuration evidence. ChatGPT has not read the full local report or independently verified its references. No scientific conclusions derived from the summary alone. Preserve the existing multi-agent rules; no concurrent writing agents, no private-data disclosure and no agent-granted scientific approval.

**Next gate.** Recover full literature report and source notices, reconcile metadata/QC eligibility using allowed historical evidence, address PR #51 review, then obtain separate researcher approval for any amended Stage B. Do not execute deferred Issue #48. No merge or scientific changes performed in this handoff.


## Entry 058 — 2026-12-03 — Literature Review 001 archival handoff and cross-agent notebook continuity

**Question and authority.** Researcher requested that ChatGPT, Codex and Antigravity maintain manuscript-ready records of substantive research, decisions, negative results and provenance, and specifically assigned Antigravity to archive its independent literature work before Codex resumes Issue #50. D-027 remains in force; D-028 records this operational continuation only. ChatGPT is the authorized documentation owner for this checkpoint, after Antigravity stopped at its private PR review gate and before the next Codex task. No scientific method or data-access approval is implied.

**Evidence and observed repository status.** Antigravity opened private archive PR #1, branch `literature/archive-review-001`, base `883064f8d53a43a426f82e742856378c6d1e3782`, head `cef9122f6be388dd0be69404005f498a5f59c85f`. The public [Issue #52 completion comment](https://github.com/batuzunoglu/scientific-experiment-selection/issues/52#issuecomment-7400795119) is the non-sensitive handoff. ChatGPT independently retrieved GitHub PR metadata, changed-file names (20 files, all under `literature/`), archive index, governance, original task prompt, search methods, environment/provenance, citation audit, limitations, verification checklist, original report heading inventory and checksum manifest at that commit. PR is open and unmerged. The original report and corrected structured bibliography are separate; the archive contains source notices, a reusable template and an index. Antigravity reports 14/14 checksum passes, 52 API-matched DOI records and 13 locally consulted OA full texts. The report checksum recorded in the manifest is `28cf7fbf92f2a7c3ee8e71e4d06e6a2de4f7596c642f7299401eff05f8a32f40`. ChatGPT did not independently rerun the checksum check, inspect the local original bytes, reproduce the search or verify all bibliographic/primary-source claims. No experimental data read.

**Agent-reported findings and defects (not independently established scientific evidence).** The review addresses PFAS optical discrimination, spectral mixture analysis, calibration transfer, blank-related adaptation and shift-aware active learning. The archived audit identifies 8 incorrect co-author assignments, 6 additional author omissions/order/truncation issues, one incorrectly labeled full-text evidence record (R38), five abstract-missing API records and two conference records with arXiv DOI identifiers requiring primary-source checks. The original is preserved unchanged; corrections are in the structured bibliography and audit. Search limits and evidence depth are recorded. Missing exact phrase matches do not establish novelty. Numerical literature claims, publication status, methodological comparability and applicability to Ce–ARS remain pending independent source review. The agent reports Neon High planning and Hydrogen Medium execution with CLI 1.5.23; software versions, search window and token sums are recorded in the private provenance file. Post-run quota delta is unavailable. No invented telemetry, and no claims of agent efficiency or empirical validation follow.

**Rationale and alternatives.** Keeping literature reports only in a local workspace or an unlinked private archive would lose manuscript traceability; publishing the entire private archive would exceed the authorization. Use the private immutable evidence archive plus a non-sensitive cross-referenced code notebook and Issue handoff. All agents must read the current canonical rules and acknowledge scope; no duplicate agent policy or concurrent notebook edits. Store primary-source verification results separately, including source identifiers, evidence location, exact claim/units and limits. The archive review is not a scientific endorsement. The researcher chooses scientific and merge gates.

**Continuity and limitations.** Previous Stage A findings and negative results remain unchanged. Historical Exp7/All6 preparation statements in Entry 057/private handoff are recovered summaries rather than independently verified source messages or executed chemistry. No new corrections, QC eligibility changes, raw spectra, models, simulations, experiments or evaluation changes are authorized. Exp8 stays locked; Exp6 external-test and Exp5 fixed evaluation remain protected; Issue #48 deferred. Next: independent literature verification with evidence-level records; Codex after explicit delegated task on Issue #50, synthetic parser tests, allowed metadata reconciliation and a proposed (not executed) Stage B protocol. No merge performed. Documentation only; no scientific runs/tests performed by ChatGPT in this checkpoint.


## Entry 059 — 2026-12-03 — GitHub-first task delegation and progressive context loading

**Question and researcher decision.** Researcher noted that duplicating a long Codex task prompt in chat is inefficient and requested a GitHub-first task brief and a persistent shared rule for future conversations. This extends D-024 (Entries 047–048) and D-028; no scientific objective, method or approval changes. Alternatives: repeat full prompts (high duplication/stale context risk), point only to an Issue without explicit scope (ambiguous assignment), or store a scoped task with linked authoritative records and short start instruction. Researcher favored the last approach. Reading GitHub still consumes tokens; actual savings depend on selective retrieval and avoiding duplication. No token experiment or measured savings claimed.

**Evidence and work performed.** Antigravity explicitly acknowledged canonical rules at prior head `ca49950b5dd5db21be99b3dc12c66a8fee4af6b6` and stopped at review (private archive PR #1 comment 7400886827); ChatGPT independently confirmed comment and three successful CI checks at that prior head. ChatGPT, as documentation owner before Codex starts, posted the [scoped Stage A follow-up task](https://github.com/batuzunoglu/scientific-experiment-selection/issues/50#issuecomment-7400958885) to Issue #50, retaining four tasks: synthetic parser tests, Exp7 metadata reconciliation, QC eligibility, and proposed Stage B protocol. Scope is metadata-only and synthetic fixtures; results stay local pending review and commit/push authorization. The brief replaces repeated chat instructions but not historical decisions. Appended Rule 20 and workflow guidance, notebook, D-029, Handoff 057; updated current state/index. No source data access, models, simulations, wet-lab work or scientific tests executed for this documentation checkpoint. No primary-source literature claims independently verified.

**Next gate and limitations.** Researcher sends a short start instruction pointing to the Issue brief and current draft PR #51 branch. Codex fetches current head and latest task comment, acknowledges scope and reads targeted complete records; expand only for relevant evidence and conflicts. Preserve all manuscript-ready detail, original sources, negative outcomes and approvals. Antigravity remains stopped; no concurrent notebook edits. Exp8 locked, Exp6 external-test and Exp5 fixed evaluation protected, Stage B unapproved, Issue #48 deferred, neither PR merged. No automatic scientific or publication authorization follows from the task link. No new telemetry collected.

## Entry 060 — 2026-12-05 — Stage A follow-up

**Question and authority.** Can the Stage A infrastructure be regression-tested,
the Exp7 blanks in the component table be reconciled to the original plan, and
QC and spectral-access proposals be made specific enough for separate review?
Codex owns the bounded follow-up under Issue #50 comment 7400958885 and the
researcher's start instruction. ChatGPT and the Researcher review. Fetched and
fast-forwarded the local draft PR #51 branch to `b99ee4b`, the canonical
AGENTS.md/D-029 rules commit. Read the targeted Entries 055–059, D-026–029,
Handoff 054–057, applicable D-010/D-012/D-016–020/D-024 and PR review
6182558464. Read the December 3 private continuity handoff from archive commit
`883064f8` only for applicable access and evidence. The earlier archive source
inventory is at `5032168`. Entry 059 supplies delegation, D-026–028 supply
scientific/access bounds, and the review defines the testing and protocol gaps.
Only local metadata and fabricated software fixtures were authorized. No
commit, push, merge, new modeling, simulation, wet-lab work, Stage B raw access,
or change to labels, roles or splits was authorized for this follow-up.

**Evidence and alternatives.** Reopened the archived Exp7 plan and reconstructed
Exp5 metadata only after checking their archived SHA-256 entries. Used the in-scope
rows of the reproducible October reconciliation CSV and narrative at `55a4119`,
with experiment-prefix selection before CSV record parsing. They link the
historical master and derived labels, raw presence already recorded in October,
and retrospective execution notes with evidence scope. The original combined
private master, raw exports of all experiments and Exp8 stayed unopened.
Comparing worksheet plan positions and values directly tests documentary agreement.
A proposed representation layer preserves the contradictory source states and
avoids making the planned recipe a physical label. The alternatives of treating
missing as absent in the master or soliciting guessed historical execution
would manufacture certainty. Original preparation/dispensing records remain
unavailable. The source-linked operator report is relevant to the Exp7 blank
layout and fresh-solution account, and the isolated mixture review note supports
retaining a review flag. Neither resolves a recipe. No external literature or
unverified Antigravity result was used.

**Exp7 observations.** The original plan and October master claim agree for all
72 mixture positions across all 24 nominal groups. The 432 component fields
comprise 231 recorded positive values (all agree with plan), zero explicit
historical zeros and 201 missing values. All 201 missing fields match
explicit plan zeros in 69 wells and 23 groups. The recorded positive sum equals
the planned total for all 72 wells. One group of three wells is complete.
A source-linked note supports the six blank locations and 18 unused
reserve positions. One mixture record has an execution/QC annotation with no
executed component recipe. No contemporary recipe verification supports any
of the 201 planned zeros as executed zeros. Generated a separate private
201-row layer recording source missingness, plan value/reference, original
partition/role/QC, group dependency and unresolved execution status. It
supplies no current classifier or regressor targets and does not alter
preparation flags. Nominal-label sensitivity remains a proposal.

**QC observations and interpretation.** The 32 single-PFAS QC records are
17 nominal TFA 10 ppm and 15 nominal PFOA 10 ppm. Master QC action is 27
include, three review and two exclude. The two TFA exclusions are in Exp3.
The review flags are one Exp4 TFA and two Exp6 TFA. The master and intermediate
metadata disagree on the Exp3 pair and on the Exp4 review record.
Exp3/4 have nominal 10 ppm counterparts for both standards. Exp5 TFA 10 ppm
coincides with the fixed evaluator condition. Exp5 PFOA has a nominal
acquisition counterpart. Shared preparation dependencies are unknown.
Any transfer comparison requires evidence and separate scope, including
evaluator isolation and explicit accounting for costs and information.
Exp6 QC remains tied to the external-test plate and contributes no
development data. Two species at one level cannot establish a calibration
curve or six-class transfer.

The remaining 11 QC wells (Exp3/5/6 = 4/3/4) are All6. Claim A in the
master is TFA 2.5 ppm and five others at 1.5 ppm each. Claim B is TFA 5 ppm
and five at 1 ppm each. At 100 ppm stock, reported mixture fractions
50/100 for TFA and 10/100 for each other, and 20/200 dilution into assay,
claim B follows by multiplication. Both totals are 10 ppm. October
derived variants carry B for all 11 and the separately read Exp5 CSV
carries B for all three reconstructed records there. The reported
July recipe does not establish its applicability on any plate. M24 is
a distinct mixture condition. Retain both QC claims and all exclusions,
with no automatic QC or training promotion.

**Stage B proposal, not run.** Froze the exact proposed local 205-record
allowlist. Plate counts Exp3 70+9, Exp4 69+4, Exp5 38+6, Exp7 3+6 total
180 samples plus 25 blanks. Member paths and historical digests matched
the preserved archive checksum records. Count/exact membership checks
use documented raw presence and columns, historical roles/statuses,
frozen acquisition conditions and existing exclusions. Exp6, the Exp5
fixed evaluator, Exp8, other QC and incomplete Exp7 mixtures are outside
scope. The synthetic-tested decoder routes workbook sheet and then physical
columns before numeric decoding and rejects aliased sheet members. It is
not exposed as a raw-file CLI. For separate approval, the report defines
the 176 finite values over the 350:2:700 nm grid, pairwise raw RMS distances,
wavelength-wise group medians, 350–700 nm signed trapezoidal area, and
650–700 nm arithmetic mean. Exact nominal denominators are 45 same-level
different-species and 18 same-species different-level Exp3 group pairs,
12 Exp3/5 acquisition matches and six Exp3/4 10 ppm single-component
matches. Exp4/5/7 have zero exact cross-plate matches within the eligible
mixture roles. The report includes technical pairs per group/category and
include-only sensitivity totals. Raw no-transform and no-blank controls
remain. Zero of 12 Exp3/5 sample pairs currently support a matched reagent
blank contrast requiring formulation, lot, preparation and timing evidence on
both plates. Blanks therefore remain descriptive. Interpretation would be
exploratory and pair reuse, technical aliquots, unknown instrument settings
and unverified preparation independence limit generalization.

**Files, commands and results.** Modified `scripts/audit_dataset_feasibility.py`
for fail-closed alias routing and required technical replicate indices.
Added `scripts/reconcile_stage_a_followup.py`, `scripts/stage_b_qc_scope.py`
and the three corresponding targeted test modules. Updated the audit report,
current state and notebook index, and appended this entry, Handoff 058 and a
runnable experiment record. All code is standard library under Python
3.13.13 with no random seed. The exact [commands](DATASET_FEASIBILITY_AUDIT.md#follow-up-reproduction)
record the metadata inputs, output variables and four targeted test invocations.
Two fresh reruns using `--verify-frozen` reproduced byte-identical aggregate
and private outputs. Source metadata modification times were unchanged.
Both private files were created with mode 0600 in an ignored mode 0700 directory.
Left both files outside the proposed diff.

The first GitHub review retrieval hit an argument-schema mismatch, then
succeeded using the connector's accepted argument names. The initial audit
regression test exposed an accepted protected-sheet alias and an accepted
malformed technical replicate index. Package routing and index validation
fixed both. Stage B tests initially observed the new module absent and,
after implementation, showed that a relative dot-segment alias was accepted.
Normalized package targets and reran the guard. Targeted runs passed 6 audit,
8 scope and 1 reconciliation tests, plus 15 existing notebook tests. The
full modeling/benchmark suite was outside the assigned verification scope.
No new measurements, raw-spectrum results or simulated research results
were produced. This is local, review-needed work. Next owner is the Researcher
with ChatGPT for evidence review, then a separate commit/push decision and
separate explicit approval for any Stage B execution. Issue #48 remains deferred.

## Entry 061 — 2026-12-05 — Stage A integration preflight for scientific review

The Researcher authorized commit and push of the public-safe Stage A follow-up
only to draft PR #51 under [Issue #50 comment 7432941707](https://github.com/batuzunoglu/scientific-experiment-selection/issues/50#issuecomment-7432941707).
Codex owns integration from `b99ee4b` under the canonical D-029 rules.
ChatGPT and the Researcher own scientific review. The fetched head matched
the local base. This authority follows the local-only checkpoint in Entry 060.
It leaves D-026–029 and all scientific decisions in force.

Before publication, removed fixed archive-relative source locations from the
public code. The runner resolves documented source filenames from the local
checksum index and refuses missing, ambiguous, absolute or parent-relative
entries. Raw file references are resolved from the same index without opening
raw files. The alternative of embedding the controlled archive's directory
structure would expose details unnecessary for reproduction. The command,
record selection, digest comparison and scientific interpretations remain
as documented in [the audit report](DATASET_FEASIBILITY_AUDIT.md#follow-up-reproduction).
Reading the index and the scoped historical metadata regenerated the same
frozen 205-record proposal. The comparison did not reopen the archived
plan, Exp5 reconstruction or any raw export. The earlier two documentary
reruns remain the evidence for the observed Exp7 and QC results.

The new path tests initially failed because the path resolver was absent.
After implementation, the three targeted fixture suites passed 6, 8 and 3
tests respectively. The notebook workflow suite passed 15 tests. Commands
are in the report. A PR status query initially requested an unsupported
CLI field. The corrected `gh pr view 51 --json number,state,isDraft,headRefName,headRefOid,baseRefName,url,statusCheckRollup`
returned the expected open draft and branch. The staged disclosure preflight
is limited to aggregate documentation, public code and fabricated fixtures.
Keep the proposed values and frozen allowlist in owner-only local storage.
Preserve notebook, decisions, handoff and run-record history. No new
research measurements, label or role changes, fitting, raw spectrum access,
Exp8 access or Stage B execution. No merge is authorized.


## Entry 062 — 2026-12-05 — Stage A scientific acceptance and integration decision

**Authority and evidence.** Researcher explicitly approved ChatGPT's proposed sequence: accept Stage A with its documented limitations, record the decision, merge PR #51 after checks, then open separate Stage B implementation-preparation and independent literature-verification tasks. Private literature PR #1 remains open. This is acceptance of documentary feasibility work and public-safe infrastructure, not confirmation of executed chemistry or authorization to read spectra. ChatGPT reviewed the tracked aggregate report, parser/reconciliation/scope code, fixture tests, Entries 060–061, Handoffs 058–059 and prior-record prefixes at `b671409`; all three GitHub CI checks were independently observed successful there. See [review 6200948884](https://github.com/batuzunoglu/scientific-experiment-selection/pull/51#pullrequestreview-6200948884). Private source records, local exact allowlist, private checksums and reported targeted test reruns were not independently inspected or repeated by ChatGPT.

**Accepted interpretation.** The reported 72 Exp7 mixture positions and 231 positive fields agree with the plan; 201 missing values correspond to explicit plan zeros, not execution-confirmed zeros. Retain originals, proposed-value provenance and uncertainty. All 32 single-PFAS and 11 All6 QC records retain their original roles, exclusions and competing composition claims. No supported matched reagent blank contrasts (0/12); paired blank residuals remain undefined. Accept the qualified five-task feasibility judgments and descriptive Stage B protocol as a proposal, not measured discrimination, model performance or new scientific targets. Preserve all earlier negative findings and the fixed evaluation design.

**Alternatives and rationale.** Keeping Stage A open until spectral execution would mix the accepted metadata audit with a new authorization and risk scope creep. Merge the completed bounded audit, preserving commit history, and assign the remaining authorization-wrapper work in a separate branch/Issue. Use fabricated fixtures only to prove that the execution boundary binds exact private manifest membership, archive root, file digest, worksheet and selected columns; fail closed before raw decoding on mismatches. Explicit researcher review must distinguish whole authorized workbook byte access/hash and XML traversal from selected-well numerical decoding, particularly for excluded evaluator columns. The proposed 205-record limit remains unapproved for execution. Literature verification in the private archive is separate from bibliography checking and cannot establish novelty by itself. Use separate owners/worktrees and no concurrent public notebook edits.

**Actions and limits.** This documentation checkpoint records approval before merge, not a claim of completed merge. GitHub merge and successor Issue links will be recorded in PR/Issue handoffs after verification. No scientific test, source read, model fit, simulation or experiment performed in this checkpoint. Exp8 locked; Exp6 external-test and Exp5 fixed evaluator protected; no label, QC, role or split change; Issue #48 deferred. Stage B raw access and execution require a separate explicit researcher decision after technical review. D-030 records the integration decision.

## Entry 063 — 2026-12-05 — Synthetic-only Stage B QC guard preparation

**Question, authority and sources.** Can the proposed QC execution boundary
fail closed before selected-well decoding and reproduce the frozen diagnostic
definitions without accessing an actual archive? Issue #53 was assigned to
Codex, with the Researcher and ChatGPT reviewing. The canonical rules and
isolated local branch `feature/stage-b-qc-guard` start at fetched main
`9cefe634df221850425caffa0961a9ba07342c88`. D-026 and D-030, Entries 056
and 060–062, Handoff 060, and PR #51 review 6200948884 establish scientific
limits, proposed denominators and access requirements. The Stage A report
establishes the expected groups, pair counts and blank-evidence gap. No
external scientific literature or actual private sources were used.

**Alternatives and rationale.** Count-only equality permits same-count
substitution. Exact-byte SHA-256 pins for the manifest and provenance instead
bind membership, worksheet/columns, workbook path and digest references,
reconciliation identity and each evidence-based match to the Researcher's
claim. No configured authorizer or real proof is shipped. A separate trusted
verifier must authenticate the versioned purpose, access model, approved root
and pins. Source provenance includes reviewed Exp4 nominal group links because
the Stage A manifest has no recipe vectors. Conditional blank links require
references for formulation, lot, timing and preparation on both plates. The
wrapper authenticates claims and does not adjudicate physical evidence.
The current documented blank evidence remains 0/12.

Using a lexical path check alone would follow symlinks. The boundary instead
opens the absolute root and descendants with no-follow, descriptor-relative
traversal, checks regular files and verifies all workbook digests before
worksheet parsing. It parses the same immutable byte snapshots that were
hashed. All selected workbook structures and wavelength grids are checked
before any well is numerically decoded. Excluded column tags and values may
exist in the whole workbook bytes and structural XML. Their numeric payloads
are never extracted into arrays. This access distinction still needs separate
researcher approval. Exp8 stays locked, Exp6 stays external-test, Exp5 fixed
evaluation stays excluded and the 205-record scope is unapproved for real
execution.

**Frozen proposal and interpretation.** Reused the 176-point grid
350–700 nm at 2 nm increments. Raw RMS compares all 176 values, the
wavelength-wise median supplies each nominal group's center, signed
trapezoidal area spans 350–700 nm in recorded absorbance units × nm,
and the baseline summary averages the 26 channels at 650–700 nm. Use
within-group technical-pair counts `C(n,2)`, equal weight per definable
group median, and between-group expected denominators 45/18/12/6/253
for the predeclared contrasts. The full and include-only diagnostics preserve
review flags and compare jointly valid groups/pairs. Blank matched residuals
compare the sample shift to the include-status reagent-blank median shift
only on explicitly evidenced pairs. The same-pairs raw shift is a comparison
control. The [implementation record](STAGE_B_QC_GUARD.md) specifies formulas,
input schemas, assumptions and redaction. Technical replicates, reused
group pairs and shared blanks do not supply independent observations.

**Observed software verification.** Python 3.13.13 with the standard library.
All test inputs are deterministic fabricated fixtures with no random seed.
Initial targeted discovery failed on the missing guard/diagnostics modules.
After the first implementation, two adversarial fixture cases showed that a
boolean-typed header was accepted and a missing selected value was detected
after wavelength decoding began. Hardened eligible header typing and separated
structural preflight, grid checking and numeric well decoding. The final
Stage B targeted command passed 25 tests, including malformed/missing/duplicate
cells, wrong grid/digest, symlink and traversal denials, equivocal approvals and
membership, synthetic positive shared-header support and negative blank evidence.
The audit parser (6), reconciliation (3) and notebook workflow (15) tests
also passed, giving 49 targeted tests. Whitespace, disclosure, exact changed
paths and byte-prefix history checks passed. Exact commands and code scope
are in the implementation record and run template.

Historical run 47486852913 showed a failed synthetic-logistic first attempt
and later success in GitHub run metadata. Issue #53 reports the failure was
an intermittent ablation reproduction assertion. The filtered failed-log
query did not recover the assertion text. No recurrence was tested locally
because the broad fitting/benchmark suite was outside this assignment. The
ablation assertion, benchmarks and CI workflows remain intact.

**Files, limitations and next decision.** Added guard and diagnostics
modules, two synthetic test modules and the implementation record. Updated
the worksheet scope parser and its synthetic tests, and appended notebook,
handoff, experiment run record and state/index updates. The verified
properties are software fixture results only. Actual archive files,
private metadata, the real manifest and real approvals were not opened,
hashed or created. No real spectral result, preprocessing choice, exclusion,
fit, simulation or experiment was produced. No code is committed or pushed.
ChatGPT and the Researcher review the boundary and scientific diagnostics.
Any public integration and any real execution require their separate gates.

## Entry 064 — 2026-12-05 — Issue #53 integration preflight for review

The Researcher authorized public-safe integration for review under
[Issue #53 comment 7450914330](https://github.com/batuzunoglu/scientific-experiment-selection/issues/53#issuecomment-7450914330).
Codex remains the writing owner on `feature/stage-b-qc-guard`, at canonical
rules head `9cefe634df221850425caffa0961a9ba07342c88` before integration.
Fetched main matched that base. ChatGPT and the Researcher own the technical
and scientific review. This authorization follows the local-only checkpoint
in Entry 063 and covers a feature-branch commit and draft PR for review.
D-026 and D-030 still govern the data and scientific scope.

Reviewed the complete proposed diff: the guard, two diagnostic/scope modules,
three fabricated-fixture test modules and six documentation files. The approval
boundary requires a trusted verifier, matching exact-byte pins and approved
archive semantics. The code contains synthetic claims and fixtures only,
with no real approval, keys, inputs, manifests, private paths or source digests.
Selected-well decoding and the frozen descriptive metrics remain as recorded
in Entry 063. The [implementation record](STAGE_B_QC_GUARD.md) lists the
changed files, formulas, reference sources, limitations and runnable commands.
Private literature and research records outside the scoped code worktree
were not accessed.

On Python 3.13.13 the four targeted commands passed 25 Stage B, six audit
parser, three metadata reconciliation and fifteen notebook tests. The earlier
failed fixture checks remain recorded in Entry 063. Historical PR #51
synthetic-logistic CI run 47486852913 failed on its first attempt and passed
on rerun. Issue #53 attributes the first failure to an intermittent ablation
reproduction assertion. The failed-log query did not independently retrieve
the assertion text. Integration performed no local ablation rerun or benchmark
change. Existing CI remains in place. No scientific simulations, measurements,
model fits, actual archive access, or Stage B execution took place during
local integration checks.

Publication is limited to public-safe code, fixtures and records. Preserve
previous notebook, handoff, decisions and run-record bytes. The 205-record
proposal and the whole-workbook access model still require explicit approval
before real execution. Exp8 remains locked. Stop at ChatGPT and Researcher
review. No merge authorization.

## Entry 065 — 2026-12-05 — Issue #55 ablation reproducibility investigation

**Question and authority.** Why does the exact historical ablation comparison
intermittently fail in CI? The Researcher delegated the local-only
[Issue #55 investigation](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55)
to Codex under D-025 and D-030. ChatGPT and the Researcher are the reviewers.
Work used an isolated local tree at PR #54 head
`2d51e53c42a1f9749dac3cb22f76f5778702f540` and a detached comparison tree
at merged main `9cefe634df221850425caffa0961a9ba07342c88`. AGENTS.md at the
pinned head and the GitHub-first workflow apply. Inputs were the existing
frozen synthetic test fixture and the checksum-verified Issue #41 reference.
The
[run record](ABLATION_REPRODUCIBILITY_INVESTIGATION.md)
lists exact commands, path variables, source and replay provenance, the
full attempt log including failures, package and runtime versions,
mismatched digests, unchanged fields, local artifacts and verification.
No external literature was used.

**CI evidence and earlier record.** The public job logs for PR #51 run
47486852913 show two failed attempts at the same head `27fa671`
(192 tests, 1 failure and 2 skips in each), followed by a third passing
attempt (192 tests, 2 skips). The failed attempts and PR #54 run
47604817291 attempt 1 fail at the same original line 84 and generic
assertion. PR #54 executed 209 tests, with 1 failure and 2 skips. Direct
REST job log retrieval recovered the evidence missing from the historical
queries in Entries 063–064. The hosted jobs identify Ubuntu 26.04 image
20261129.15.1, CPython 3.12.16 and the pinned ML package versions. Their
NumPy CPU dispatch, BLAS runtime and role fingerprints were unobserved.

**Alternatives and experiment.** Considered policy divergence, exceptions
in the original trajectories, checkpoint comparison and ordering,
RNG variation, hash environment, BLAS thread counts, suite ordering and
CPU-dependent generator numerics. In the pinned CPython 3.12.14 environment
with NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2, joblib 1.5.2 and
threadpoolctl 3.6.0, reproduced the exact failed assertion by selecting
AVX2 for float64 `exp` through a CPU-feature mask. The native AVX512_SKX
path gave three matching role hashes. The AVX2 path changed all three.
Both gave 65/65 identical checkpoints, including acquisition ID, action
cost, balanced accuracy, sensitivity and specificity at all budgets
0–12 for three seeded Random runs, Coverage and V1. There were no
unexpected errors in those policies. The role-only failure persisted
without the two injected failures, in the full suite and on merged
main. Native default, one-thread cap and alternate hash seed passed.
The full native suite at the original head passed all 209. The masked
suite executed 209 with exactly the original assertion failure.

**Causality and interpretation.** All 66 preparation RNG draw hashes and
330 NumPy exponential input arrays matched across dispatch paths. Of
330 calls, 139 differed in output, covering 667 elements. The final
spectral values changed by at most two representable float steps in each
role. Replaying only native `exp` outputs under AVX2, while checking the
same dtype, shape and input bytes at each call, restored all three
pinned role hashes. Replaying only AVX2 outputs under native dispatch
changed all three to the AVX2 values. This proves a dispatch-dependent
generator fingerprint failure locally. It is consistent with the
historical CI symptom. The exact CI dispatch remains unverified. No
changed scientific conclusion follows for the inspected control fixture.
Other scenarios and machines were outside this investigation.

**Local proposal, tests and decision.** The test-only draft reports
expected/actual digests and original reproduction rows when the
existing exact assertion fails. The added fixture test was first red
with the missing helper and then passed. The ablation module passed
9 tests and notebook workflow passed 15. The native strict assertion
still passes and the masked failure remains visible with context.
A separately reviewed runner with verified reference-matching numerical
behavior could make exact reproduction reliable. Validate the candidate
against preserved references before relying on it. No runner repair or
protocol change was approved here. The pinned artifacts, archived
results, production code, comparator and historical entries were
preserved. No measured-data access, reserved Exp8 access, Stage B
execution, wet-lab work or broad benchmark run took place. The public
handoff belongs in Issue #55. Local changes await review and separate
integration authorization. PR #54 remains blocked at the review gate.

**Integration for review.** The researcher delegated the
[Issue #55 follow-up](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451221965).
Fetched `main` ended at Entry 062. Draft PR #54 already held Entry 063
(the local Stage B preparation) and Entry 064 (its authorized integration
preflight). The retained local investigation was already numbered 065
and is appended in that position. No historical entry was replaced and
no number was skipped. Handoff 063 follows the existing Handoff 062.
The report now ships runnable synthetic probes under
`scripts/ablation_reproducibility/`. Commands use configurable paths and
a new scratch directory. Original local logs and traces were preserved
and checksum-verified. The diagnostic predicate remains strict.
The separate runtime assessment remains local for reviewer approval.
Integration verification on the same pinned local interpreter exercised all
210 synthetic tests, including the added diagnostic regression. The published
probe commands reproduced the strict native pass and expected masked failure,
and the four fresh traces yielded the same comparison output as the local
investigation. No new benchmark grid was fitted.

## Entry 066 — 2026-12-05 — Issue #55 canonical runtime assessment at review

**Question, authority and provenance.** Can a provisioned local runtime
generate the exact archived synthetic inputs for the complete exposed
Issue #41 grid before strict reproduction tests? Under the Researcher's
[Issue #55 delegation](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451221965),
Codex integrated prior local causal diagnosis as Entry 065 in draft PR #54
at `ffe9291bb82af7596fb009b3d505747c1c4268a1`. This subsequent assessment is
local only. The same AGENTS.md rules at the pinned PR head apply. D-025
and D-030, the generator and Issue #41 reference hashes in the ablation
module, and Entry 065 constrain the comparison. The
[runtime assessment](ABLATION_RUNTIME_ASSESSMENT.md) records exact commands,
settings, interpreter and NumPy binary hashes, package/wheel metadata,
observed runtime, primary technical documentation sources, positive and
negative attempts, and alternatives. There was no external scientific
literature or measured data.

**Frozen comparison and alternatives.** Compare all three fingerprints
for each of the existing 19 regimes and frozen seeds 101–105 using the
existing generator, serialization and checksum-verified reference.
The endpoint criterion is exact equality for every archived role hash.
No fitting in the matrix preflight. The existing `control`/101 regression
test is the downstream strict checkpoint control. A model name, package
version or dispatch label alone cannot establish exact compatibility.
The evaluated candidate is native dispatch in a fresh CPython 3.12.14
Linux x86-64 environment with the existing five binary package version
pins and one-thread settings. Disabling only the available features that
selected AVX2 supplied the planned negative control.

**Observed.** Native float64 NumPy `exp` reported AVX512_SKX. Two independent
native processes had identical report bytes and matched 285/285 hashes
across 95/95 scenarios. AVX2 matched 0/285 across 0/95 scenarios. The
preflight fails on a mismatch and records the expected and observed
digest for every role. Both targeted native tests passed. The original
strict negative test still failed once under AVX2 with three role digest
differences and zero checkpoint field differences among 65 comparisons.
The initial absent-script check, exact masked mismatch, and network
metadata retry are documented in the separate run record. The
investigation commit's hosted checks were green on the first attempt.
Hosted synthetic-logistic executed 210 tests with two skips. It did not
run the prototype or identify NumPy CPU dispatch.

**Decision and limits.** This verifies a local reference-matching runtime
for archived inputs. No broad grid of trajectories was re-evaluated.
A controlled compatible runner is a candidate for later workflow
configuration, with verified interpreter/wheel artifacts, explicit
numerical settings and exact preflight in the same environment as the
required test. A canonical digest-verified input artifact or a separately
reviewed portability check is an alternate path if hosting cannot
reliably supply that runner. Hosted compatibility and the historical
hosted root cause remain unverified. The local prototype and this entry
await ChatGPT and Researcher review. No CI or scientific protocol change,
reference regeneration, real data access, Exp8 access, Stage B execution
or merge.

**Authorized integration and hosted comparison.** In the final
[Issue #55 brief](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451368026)
the researcher authorized the preflight and Entry 066 integration into
draft PR #54 plus one hosted validation attempt. Verified PR #54 at
`ffe9291bb82af7596fb009b3d505747c1c4268a1` and main at
`9cefe634df221850425caffa0961a9ba07342c88`. Entry 065 and all earlier
notebook, handoff and run-record bytes remain intact. The only workflow
change is in `.github/workflows/synthetic-logistic.yml`: pin Ubuntu release
label, CPython 3.12.16, existing dependency versions from binary wheels
and numerical settings, and require the generation-only exact preflight
before the existing strict test. No unsupported CPU features are requested.
The report records the observed CPU, actual NumPy dispatch when available,
all role digest pairs and provenance. Local integration verification
reproduced 285/285 with native AVX512_SKX and 0/285 with masked AVX2,
with three digest differences and all 65 checkpoints still matching in
the standalone negative test. Exact commands, the local workflow-parse
correction and the difference between documented pins and runtime
observations are in the runtime assessment. The one hosted attempt is
separate from the prior local experiments and the prior successful
run 47606921939. Review gate remains in force.
The local full suite exercised 210 tests with zero failures and two
optional plotting skips under the candidate numerical settings.

## Entry 067 — 2026-12-05 — Issue #55 hosted runtime verification

**Question and authority.** Can the pinned hosted job supply the exact
archived synthetic inputs and then pass the existing strict suite?
The Researcher authorized one hosted attempt in
[Issue #55](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451368026).
Codex integrated Entry 066 and the preflight in draft PR #54, commit
`bee4e61cb5529396dfafa49fe856323fb1c8c849`, directly after `ffe9291`.
D-025 and D-030 and prior notebook entries constrain the work. The
workflow pinned the Ubuntu release label, CPython version, existing
five dependency versions, and numerical environment without forcing
hardware features. Read-only logs and generation-only synthetic inputs
were the evidence. No external scientific literature was used.

**Observed run.** [Run 47607809173 attempt 1](https://github.com/batuzunoglu/scientific-experiment-selection/actions/runs/47607809173/attempts/1)
matched all 285 fingerprints across the 95 existing scenarios. Each of
source, acquisition and evaluator matched 95/95. The full logs and
extracted JSON were retained and verified against the local pinned
reference digest map. Hosted runtime reported Intel Xeon Platinum 8573C,
Ubuntu 26.04 image 20261129.15.1, CPython 3.12.16 and the pinned ML
dependencies. NumPy's runtime API directly reported AVX512_SKX for
float64 `exp`. The unchanged strict suite ran 210 tests, with zero
failures and two optional plotting skips. The fixed B-arm smoke check
and other two PR checks passed. See the
[hosted result record](ABLATION_RUNTIME_ASSESSMENT.md#hosted-result--attempt-1-at-bee4e61)
for exact commands, artifact SHA-256, numerical environment and log
retrieval details.

**Decision and limits.** The tested runner supplied exact compatible
inputs and passed the existing tests. Its image label does not pin
hardware. Keep fail-closed verification for future runs. A verified
runner or separately approved canonical synthetic artifact remains
an alternative if supported hosted hardware fails preflight. The
historical failed attempts' dispatch and full-grid checkpoint equality
remain unmeasured. No new benchmark grid was fitted and there was no
data, archive or Exp8 access or Stage B execution. No rerun or merge
occurred. This observed-result entry is local to preserve the tested
remote head and single-run boundary. Review by ChatGPT and the
Researcher is pending.

## Entry 068 — 2026-12-06 — Stage B software acceptance and Issue #56 continuity

**Question, authority and evidence.** Which Stage B preparation and
runtime results were accepted, and how should public-safe literature
join the canonical research record? The Researcher delegated the local
documentation assignment in
[Issue #56](https://github.com/batuzunoglu/scientific-experiment-selection/issues/56).
Codex is the sole public documentation writer for this task, with
ChatGPT and the Researcher reviewing. The isolated branch uses verified
merged main `86e922577d42314841d937effef46a77700d84a3` and canonical
AGENTS.md and AGENT_WORKFLOW.md at that head. D-028–030 and Entries
058–059 and 062–066 govern the documentation and scientific boundaries.
The [anchored technical review](https://github.com/batuzunoglu/scientific-experiment-selection/pull/54#pullrequestreview-6208374027)
applies to tested head `bee4e61cb5529396dfafa49fe856323fb1c8c849`.

**Bounded software acceptance.** The Researcher approved integration.
GitHub records [PR #54](https://github.com/batuzunoglu/scientific-experiment-selection/pull/54)
merged into main at `86e922577d42314841d937effef46a77700d84a3` on
2026-12-06 04:27:50 UTC. [Issue #53](https://github.com/batuzunoglu/scientific-experiment-selection/issues/53)
closed at 04:28:10 UTC and [Issue #55](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55)
at 04:28:15 UTC. The [closure handoff](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451519952)
limits acceptance to software preparation and the exact reproducibility
gate. Hosted run 47607809173, job 145950326036, attempt 1 matched 285/285
archived role hashes across 95 scenarios. Source, acquisition and
evaluator roles each matched 95/95. The hosted NumPy runtime API reported
AVX512_SKX for float64 `exp`. The unchanged suite ran 210 tests, with two
optional skips and zero failures. The fixed budget smoke step and all
three PR checks passed. This establishes exact input identity on that
runner. Future hardware must pass the same preflight. Historical failed
runner dispatch and equality for all 6,175 archived checkpoint outputs
remain unverified. Real archive compatibility and authentication of a
real verifier were outside the accepted software scope.

**Recovery and provenance.** Entry 067, the hosted follow-up, Handoff
065 and the hosted run record were transcribed verbatim from the
recorded writes in the prior Codex session after its temporary checkout
and evidence directory disappeared. No original on-disk copy of the
draft text was available for a separate byte comparison. These sections
retain their original date and review-era wording. The
[Issue #55 result handoff](https://github.com/batuzunoglu/scientific-experiment-selection/issues/55#issuecomment-7451476236)
preserves source identities and the original log hash. The
[recovery note](ABLATION_RUNTIME_ASSESSMENT.md#issue-56-evidence-recovery-and-merged-status)
records both empty CLI log retrievals, the recovered API log and the
byte-identical preflight JSON. Codex decoded the retrieved log and
checked its 285 expected and observed keys against the checksum-verified
Issue #41 summary at merged main. That was a documentary check of the
existing run. No CI rerun, model fit, new computation of spectra or
external literature retrieval took place.

**Private literature review and governance proposal.** The read-only
archive PR metadata and review 6208192500 confirm that open private
archive PR #1 is at `5cc04c0d6eab07b138f189df1df67a1f2c3e998d`.
The review records nine added verification files and one index change,
an unchanged original report blob, and consistent inventories of 47
claims and 52 references. This is structural verification by the
reviewer. It does not establish independent primary-source acceptance
or public disclosure approval. Evidence depth and uncertainty remain
explicit, including abstract-only or metadata-only support, secondary
citations, mismatches and unresolved proceedings. Exact retrieval
commands and the generation script had reproducibility gaps in the
reviewed archive. The next public-safe package must retain a clearly
identified historical or redacted original, separate corrections,
verification matrix, reference register and reproducibility record.
Antigravity owns that package in a separate worktree. No publication-safe
package approval was present in the scoped Issue and private review
records. Under proposed D-031, shareable software and literature use
distinct paths in the canonical public repository, with isolated branch
work and one documentation/integration draft PR after approval. The
private repository retains restricted evidence and archival provenance.
Combining all archive contents into the public repository would exceed
the data boundary. Maintaining two public research repositories would
split the shared notebook. No raw files or private archive contents
were accessed for this documentation task.

**Next decision and execution lock.** Actual Stage B spectral QC remains
a proposed 205-record operation. Before any actual archive read, the
Researcher must review the exact private manifest and provenance, a real
trusted verifier and authenticated approval, and the explicit access
model. Whole authorized workbook bytes would be read and hashed, and
worksheet XML and wavelength grid traversed before decoding only
selected well values. Unselected cell payloads can be present in
the validated workbook/XML bytes. Exp6 and Exp8 remain outside the
proposed read/decoding scope and the Exp5 fixed evaluator remains
excluded from numeric decoding. No changes to roles, labels, splits,
exclusions or modeling are approved. Stop at the local documentation
and disclosure-review gate. A single combined draft PR can follow
Researcher approval of the public-safe literature. No public artifact
push or merge at this checkpoint.

**Documentation checks.** `git diff --check` passed. Byte-prefix checks
against merged main verified the notebook, decisions, handoff, run
template and runtime report. The four restored sections matched their
recorded text and numbering, and the seven changed paths were scoped
documentation. `env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_research_notebook_gate.py -v`
passed 15 tests. These checks ran no runtime preflight or scientific
experiment.

## Entry 069 — 2026-12-06 — Issue #56 combined literature integration for review

**Authority and scope.** The Researcher approved the public integration
subject to the corrections in the
[Issue #56 integration brief](https://github.com/batuzunoglu/scientific-experiment-selection/issues/56#issuecomment-7467077072).
Codex is the sole public integration and notebook owner. ChatGPT and the
Researcher review the combined draft. D-028–031, Entries 058–059 and
062–068, and AGENTS.md at `86e922577d42314841d937effef46a77700d84a3`
bound the work. The seven-file continuity draft, Entry 067 and its
hosted-evidence recovery note, Entry 068, Handoff 065/066 and the D-031
proposal were retained. Entry 068 and the runtime report keep the
unavailable original CLI log distinct from the recovered API log and
checksum-matched preflight JSON. No investigation or experiment was rerun
for this integration.

**Staging and evidence.** Verified that the reviewed private staging
snapshot `b33c0d3` has the expected sole parent `86e9225` and 26 regular
file additions exclusively in `literature/`. Verified source and
destination visibility and fetched only the staging ref into a local
ref. Copied only `literature/` from the verified tree into the public
integration draft. Private commit history and unrelated files were
excluded from the public branch. The controlled archive verification
snapshot is `5cc04c0`. The private disclosure review is 7467071411,
as referenced by the public brief. The historical report's SHA-256
is `28cf7fbf92f2a7c3ee8e71e4d06e6a2de4f7596c642f7299401eff05f8a32f40`,
with byte-identical content in the reviewed staging and public copies.
The [literature index](../literature/INDEX.md), [handoff](../literature/review-001/PUBLIC_HANDOFF_RECORD.md)
and [provenance record](../literature/review-001/REPRODUCIBILITY_AND_PROVENANCE.md)
link the distinct original, corrections, claim matrix, reference register,
and runnable retrieval instructions. The original report is historical
and superseded. The original package builder and prior raw API snapshots
are unavailable in the public package.

**Disclosure corrections and verification.** Replaced a literal internal
identifier with a generic UUID-like pattern, made the verifier scan its
own source without flagging its own regex syntax, and stopped printing
matched values. The verifier requires exact manifest coverage, rejects
duplicates and unsafe paths, and checks each digest. Corrected stale
handoff and index status and unnecessary private-only locators. The
notices describe the limits of the pattern scan and the status of
historical claims. Regenerated the seven manifest entries for changed
package files. Preserved the other manifest lines and the historical
report. Added six regression tests using only fabricated fixtures. The
initial regression run rejected the old verifier and then caught a
self-match in the first generic implementation. The corrected tests
and package verification passed. The limited disclosure scan cannot
certify copyright compliance. Original reviewed evidence files and
structured counts were preserved.

**Evidence depth and scientific limits.** The package records 52 unique
references (49 primary and three secondary) and 47 unique claims.
Antigravity reported 16 full-text, 34 abstract-only and two metadata-only
references. The independent structural review checked counts, historical
report identity and disclosure concerns, without deciding every scientific
claim. The report retains the mismatch, attribution and evidence-depth
corrections, bibliographic errata and unresolved proceedings. Absence of
an exact search phrase or RL papers within this review cannot establish
novelty. No new literature search, claim validation, spectral work,
runtime research or model fitting was performed.

**Decision and gate.** D-031 now records the authorized canonical workflow
for shareable materials, with restricted evidence kept private, distinct
worktrees and one shared notebook writer. The result is a single combined
draft for review, without merge authority. The next scientific decision
is actual Stage B authorization on the exact private 205-record manifest
and provenance, trusted authentication and explicit workbook byte/hash/XML
versus selected-value access approval. Exp6 and Exp8 remain protected,
and the Exp5 fixed evaluator remains excluded from numeric decoding.

**Local verification commands.** From the repository root, run:

```bash
python3 literature/review-001/scripts/verify_public_package.py
python3 -m unittest discover -s tests -p test_literature_public_package.py -v
python3 -m unittest discover -s tests -p test_research_notebook_gate.py -v
git diff --check
```

The verifier checked 23 manifest entries and the immutable report. Six
literature-verifier and 15 notebook-gate tests passed. The comparison
against the staging tree confirmed 26 literature paths, preserved the
historical bytes and bibliographic and claim evidence files, and verified
all observed counts. Compared byte prefixes with merged main and the
local continuity draft. Used the existing checks as software verification,
with no new scientific runs.

Staged whitespace verification passed for the documentation and tests
outside `literature/` and for the public-copy changes relative to the
reviewed staging tree. The default full staged check flagged inherited
CSV CRLF line endings and Markdown hard breaks in four byte-identical
archive files. Those bytes and checksums were preserved. Staged
disclosure checks found neither the removed literal identifier nor
the private-only locators.

## Entry 070 — 2026-12-07 — Stage B preparation, procedural authorization and private archival completion

**Question, scope and authority.** This entry records the progression
from preparation to completed private QC, then to a public-safe review
record. The Researcher launched the
[Issue #58 documentation milestone](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7503044157).
Codex is the sole documentation owner, with ChatGPT and the Researcher
reviewing. Canonical rules and frozen code are at public main
`39d88cc02768bcb0a7450fe935b8dd978e4359b1`. PR #57 merged and
Issue #56 closed. The original Literature Review 001 and its separate
verification records merged in the controlled literature archive.
The public-safe version remains in public main. Archival and disclosure
approval remain distinct from scientific claim acceptance.
[Integration](https://github.com/batuzunoglu/scientific-experiment-selection/pull/57) ·
[Controlled archival milestone](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7467427537)

**Preparation and exact scope.** Antigravity regenerated the Stage A
proposal from the authorized metadata and prepared the private packet.
Before any raw access, Codex verified packet checksums, independently
regenerated the exact candidate and checked historical role, worksheet,
QC and workbook registration metadata. This established byte equality
to the reviewed candidate, with the original independent Stage A
frozen bytes unavailable. The append-only private addendum distinguished
the fixed Exp5 evaluator from separate All6 QC, within-group pair totals
from between-group denominators, and the specific acquisition contrast
to which the documentary blank support applies. It narrowed figures
to the frozen returned aggregates. It implemented an offline verifier
whose fixture tests exercised fail-closed OpenSSH rejection and a
mocked success. Later Antigravity reported a real positive disposable
OpenSSH fixture test under the then-applicable plan. No real researcher
signature was created or claimed. The explicit Researcher decision
approved the regenerated 205-record candidate, including 180 sample and
25 blank records and retention of all four review flags. It approved
full and include-only descriptive analysis, exactly four registered
workbooks and aggregate-only figures. These counts specify the approved
scope. The Researcher authorized whole-workbook bytes and hashing,
structural XML including excluded-column structure/text, and numeric
decoding only of the wavelength column and selected wells. Exp6 and
Exp8 remained outside access, and both Exp5 excluded sets stayed
outside numeric decoding.
[Preparation handoff](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7468665513) ·
[Exact scope approval](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7468863255)

**Revision and execution.** D-032 records the Researcher-approved
replacement of SSH signing with procedural approval for one run.
Alternatives considered were the historical signed adapter and a
minimal trusted procedural caller under recorded approval. The
Researcher chose the latter to proceed directly with the science.
Antigravity owned execution. The original signed path remains
default-deny, and no always-true verifier or simulated signature was
used on real inputs. The procedural runner depends on the trusted
caller and researcher-recorded scope. It retains exact candidate
digests and the validated read/diagnostic core, including path checks,
no-follow descriptor-relative reads, all workbook checksums,
worksheet/header/grid checks and selected decoding. It has no
cryptographic approval authentication or OS sandbox guarantee. When
the workbooks were absent from the metadata sparse checkout, the
Researcher specifically approved retrieval of the four exact registered
paths. Antigravity reported that the targeted fabricated tests passed,
the scoped retrieval was used and the authorized QC ran once. The
execution report, aggregate JSON/CSV, figure code and four aggregate
figure families remain in the controlled archive. The exact invocation
transcript was unavailable in the reviewed run record. No later model,
threshold, relabeling, outlier decision or blank correction was approved.
[Procedural authority](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7470665917) ·
[Exact retrieval authority](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7470862511) ·
[Execution handoff](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7470941639)

**Independent review, private errata and release boundary.** The
independent reviewer verified aggregate/export consistency and reviewed
the frozen scope and interpretation. The Researcher gave conditional
private archival approval. Private result PR #3 merged into its reviewed
private base. In this documentation task Codex verified the merged
result-only scope and all 20 archived checksum entries using
`sha256sum --check --strict --quiet SHA256SUMS` in the result directory.
A first checksum attempt from the parent resolved paths incorrectly.
From the result directory it passed. A read-only aggregate JSON check
independently confirmed the two paired-change versus maximum
interpretations, distinct group-median versus individual technical-pair
spread, and undefined matched residual status. The private errata were
appended without altering original results. They also clarify the
validated recorded wavelength spacing and the distinction between
reported environment/fixture commands and missing exact invocation.
No measured workbook, raw array, evaluator, fixture suite, figure
render or QC rerun was accessed or executed in this task. Preserved
agent-reported checks and the earlier independent review are attributed
as such. Min–max ranges are descriptive. Technical dependence,
provisional chemistry and nominal matches limit interpretation. Raw
RMS does not establish batch equivalence. Keep measured values,
aggregate sources, figure files and restricted identifiers private.
[Private archive status and disclosure gate](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7470991240)

**Publication record and next gate.** The archived figure families
cover repeatability and review-flag sensitivity, raw nominal contrast
distances, signed area and long-wavelength baseline summaries, and
blank support. The Researcher targets Nature as an aspirational venue.
Keep evidence as part of each substantive milestone: informative
nonredundant figures, aggregate CSV/JSON, plotting code and versions,
vector PDF and high-resolution PNG, English captions, units,
denominators, correctly described spread or approved uncertainty,
negative results and limitations. Figures from sensitive data stay
private until separately disclosure-approved. The next scientific
decision is the bounded proposal in Entry 071. No further QC or
infrastructure work is authorized.

## Entry 071 — 2026-12-07 — Proposed Exp3 source-only representation comparison

**Question, evidence and alternatives.** Can a fixed tail-offset or
historical area transform change held-out nominal TFA discrimination
within Exp3 under the established binary learner? Reviewed private
Stage B repeatability, contrast and scale diagnostics and their
independent review. They motivate tests of additive offset and
amplitude sensitivity, without demonstrating predictive benefit or
external transfer. The baseline window and signed QC area are
distinct summaries. D-012 and the versioned implementation define
the historical 380–580 nm Area/Full normalizer. The per-spectrum
650–700 nm offset is an original hypothesis proposed here. Raw/Full
remains the fixed comparator and there is no supported matched-blank
arm. Alternatives of a combined transform, fitted spectral
references, or evaluator-based selection would obscure interpretation
or expose the held-out data. No external literature search or new
measured analysis was performed.

**Protocol and rationale.** D-033 and the
[complete proposal](EXP3_SOURCE_ONLY_PREPROCESSING_PROPOSAL.md) specify
one Exp3 workbook, private source-only eligibility, 70 previously
eligible provisional-label wells in 18 shared-solution groups,
existing exclusions and verification before any data access or fit.
The 18 folds hold out one whole condition each and use identical
members across three Full-spectrum arms. The training-only weighted
scaler and fixed L2 logistic classifier retain the binary benchmark
configuration. Each training condition contributes the same weight.
Pool out-of-fold correctness within condition and then within class
before balanced accuracy. Keep paired changes, valid denominators,
incomplete arms and non-improvement. Technical wells and overlapping
fits do not furnish independent uncertainty estimates. A separately
authorized prospective route uses documented independent preparations
in new batches and a sealed evaluator. Later adaptive selection would
use disjoint acquisition and evaluator preparations under matched
budgets. Fixed Exp5 evaluator, Exp6 and Exp8 stay protected.
Six-class identity, concentration, numerical RL, tool-using and
RL-trained SLM and hybrid arms remain in the approved D-008 roadmap.

**Status and verification.** This is a design record, before
preregistration approval. No new measured sample access, estimator fit, score, transformation
choice or prospective lab action was authorized or performed here. Review the exact manifest, decision
rules and approval scope before proceeding. Publication evidence
and stop criteria are specified in the proposal.

Documentation verification used `git diff --check` and
`env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_research_notebook_gate.py -q`
(15 tests passed). Checked scope, dated entry numbering, prior record
byte prefixes, public disclosure exclusions and proposal links.

## Entry 072 — 2026-12-08 — Scientific continuity audit and coordinator correction

Researcher requested a full historical review and prevention of repeated errors.
ChatGPT reviewed Entries 001–071, D-001–033, charter, key Issues/PRs, relevant
methods/source modules, Stage A/B records and PR #59 at 35b6e66. The
[audit](https://github.com/batuzunoglu/scientific-experiment-selection/pull/59#pullrequestreview-6233402673)
documents the coordinator's mistake: D-008/010/012 established coequal initial
identity and concentration tasks; November 9 binary pilot and D-022 were scoped,
not replacements. D-026/Entry 055 deferred further binary simulation for
feasibility assessment. ChatGPT's Issue #58 brief 7503044157 prematurely returned
to binary optimization after Stage A/B. Codex followed that brief; responsibility
is the coordinator's. Stale CURRENT_STATE framing and inadequate retrieval of
controlling decisions contributed. CI checks documentation structure, not
scientific alignment.

Preserve prior binary results, Compact8 failures, exposed Exp5, one positive
evaluator condition, nonmonotone performance, synthetic ceilings, TFA-first
near-tie and V1 limitations; 475 original trajectories are included in 760
ablation trajectories. Entry 052 already corrects Entry 046 ceiling count.
Nominal Coverage is not optimized DoE; V1 is not RL/EIG; cost proxies not real
cost. Raw RMS does not establish batch equivalence. Matched blank residuals
undefined; mixtures have limited recipe/preparation evidence. Keep missing
original Stage A manifest, exact Stage B invocation, literature errors/errata
and limitations visible. SSH signing overhead was disproportionate and removed
by D-032. Audit was not exhaustive code/test or primary-paper revalidation.
No new raw access, models, experiments, simulations, external search or tests.

Researcher asked December 8 to make necessary prevention changes and return
promptly to science. D-034 updates the existing workflow, not infrastructure:
full charter/decisions before substantive task, evidence-linked alignment
check, targeted historical reads and accurate current state. Preserve Entry
071 and prior history; D-033 deferred, not approved or run. Return to Phase 1
coequal individual-PFAS tasks using existing Issue #21 and LOGO infrastructure.
Exact baseline protocol and measured access/fitting need one scoped approval.
No new data disclosure or merge authorization inferred.

## Entry 073 — 2026-12-08 — Exp3 coequal baseline approval and pre-fit freeze

**Question and authority.** In charter Phase 1, compare the same historical
2 × 2 preprocessing/feature design for six-class nominal identity and
separate known-identity concentration regression. Absolute amplitude can
carry concentration information, and neither area normalization nor
Compact8 is presumed beneficial for either task. D-008/D-010/D-012,
Entry 005 and the feasibility reassessment D-026/Entries 055–056 control.
D-034/Entry 072 defer D-033 and return to these coequal objectives.
The Researcher explicitly approved the exact [Issue #21 protocol](https://github.com/batuzunoglu/scientific-experiment-selection/issues/21#issuecomment-7533705431),
one measured execution, and aggregate-only public reporting in existing
draft PR #59. Codex owns this execution from reviewed head `49fba50`.
ChatGPT and the Researcher review. Earlier binary and Stage B work and
the remaining charter phases are preserved.

**Pinned inputs and procedural scope.** Used the original local Phase A
candidate metadata and the existing eligibility validator. It found
70 primary candidates and 18 intact nominal groups. Compared the
exact eligible records with the reviewed Exp3 source registration,
matching well/column, condition, historical role/partition, source use
and QC. Workbook digest references agreed across the Phase A metadata,
reviewed registration and controlled archive checksum index. Preserve
the two D-016 exclusions, the D-017 shared-solution grouping and false
physical verification, preparation independence and source training
authorization flags. D-020 governs provisional label use. The researcher
approved this execution separately. The exact registered Exp3 path was
present locally. The pre-fit metadata check did not read the workbook.
The runner reuses descriptor-relative no-symlink reads and hashes the
single approved workbook before Sheet1 structure and recorded
350–700 nm, 2 nm grid verification, followed by numeric decoding of
wavelength and exactly the 70 selected wells. No other workbook or
protected evaluator is in scope. Exact hashes and host paths stay private.

**Frozen design.** A Raw/Full, B Raw/Compact8, C Area/Full and D
Area/Compact8 reuse the versioned implementation: 176 channels for
Full, historical eight features for Compact8, and per-spectrum signed
380–580 nm trapezoid normalization with the existing validity checks
for C/D. Alternative arms remain separate, with no offset, blank
subtraction or parameter search. D-019 uses the same existing 18
deterministic LOGO folds for all arms and both tasks. With `N`
training wells in `G` training groups, well weight is `N/(G*n_g)`.
StandardScaler fits only on the weighted training rows. For identity,
use all 17 groups and the pinned six-class multinomial L2 logistic
model (`C=1`, lbfgs, `tol=1e-4`, `max_iter=5000`, intercept,
`class_weight=None`, `random_state=0`, no warm start). Pool OOF
predictions with one unit of total weight per held-out group. Primary
balanced accuracy averages six class recalls. Also report macro-F1,
recall, weighted confusion and condition accuracy. Uniform chance
`1/6` is descriptive.

For known-identity concentration each fold trains a weighted Ridge
(`alpha=1`, SVD, intercept) only on the held-out analyte's other
two conditions, with the same train-only scaler and a fold-local
condition-weighted mean comparator. Primary MAE averages
within-condition absolute errors over 18 conditions. RMSE is the square
root of the mean of their mean squared errors. Signed error is
prediction minus nominal ppm. Report species and level summaries,
distinguishing 10 ppm interpolation from 5/20 ppm extrapolation.
No clipping. This is a two-calibration-level exploratory comparison.
There are 72 planned logistic and 72 Ridge fits. A failed arm/task is
incomplete, with explicit error and fit coverage. No group is dropped
for comparative scoring. No independent-well or overlapping-fold
intervals, model selection or beyond-Exp3 claim.

**Implementation and pre-run verification.** Added
`scientific_experiment_selection/exp3_coequal.py`,
`scripts/plot_exp3_coequal.py` and `tests/test_exp3_coequal.py`.
Reused existing eligibility, scoped workbook reader, LOGO,
representation implementation and numeric model settings. The first
fabricated-fixture run failed because the new module was absent.
After implementation, the seven focused tests passed, including
exact roster rejections, group isolation, weighted scaler, pooled
metrics, and invalid-arm handling. The existing eligibility (11),
LOGO (14) and scoped worksheet (11) tests passed. The aggregate
reporting command generated both figure families and source tables
from fabricated fixture outputs. The interpreter was Python 3.12.14
with the five exact logistic package pins and matplotlib 3.10.7.
The measured command, full provenance and observed outcomes are
recorded separately after execution. The implementation and numerical
choices are frozen before the first measured fit. No external
literature was consulted for this protocol execution.


## Entry 074 — 2026-12-08 — Observed Exp3 coequal baseline at scientific review

**Question, alternatives and approval.** Would removing absorbance scale
with area normalization or using Compact8 in place of Full change the
descriptive results for six-class identity and separate known-identity
concentration regression? The four arms retain the Raw/Full reference and
cross preprocessing and representation under the same held-out conditions.
Entry 073 details the design under D-008/D-010/D-012, D-016/017/019/020 and
D-035. Code froze before fitting at `8eb0303ac8c78d15a8b1ece84a05b9cfe5273f03`.
D-026 and Entries 055–056 support an exploratory within-Exp3 scope.
Stage B Entry 070 supplies the source registration and workbook provenance.
No external literature was used for this execution. The Researcher approved
the exact protocol, one measured fit execution and this aggregate report.
Codex executed the run. Researcher and ChatGPT review.
[Issue #21 protocol](https://github.com/batuzunoglu/scientific-experiment-selection/issues/21#issuecomment-7533705431)

**Run and provenance.** The measured invocation began at 22:59:53 UTC on
2026-12-08 and exited 0. The runner verified the registered Exp3 workbook
digest and workbook/grid contract, then decoded wavelength and the 70
eligible numeric spectra. The eligible records matched the reviewed
registration at exact well and column level. The 18 nominal shared-solution
conditions, two primary exclusions and historical roles and provisional
flags were carried forward. No other raw workbook or protected evaluator
was accessed. Python 3.12.14 ran NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2,
joblib 1.5.2 and threadpoolctl 3.6.0. The numerical thread limit was 1.
Logistic seed and process hash seed were 0. Ridge and the mean reference
are deterministic in this protocol. Fully resolved arguments, input
hashes, environment, exact fold assignments, fit diagnostics, detailed
outputs and the checksum manifest are in the controlled data archive.
The public command shape below substitutes the restricted values.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 \
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "$PYTHON" \
  -m scientific_experiment_selection.exp3_coequal \
  --archive "$EXP3_ARCHIVE" --candidate "$EXP3_CANDIDATE" \
  --candidate-sha256 "$EXP3_CANDIDATE_SHA256" \
  --registration "$EXP3_REGISTRATION" --registration-sha256 "$EXP3_REGISTRATION_SHA256" \
  --workbook-sha256 "$EXP3_WORKBOOK_SHA256" --output "$PRIVATE_OUTPUT" --approved
python -m scripts.plot_exp3_coequal \
  docs/results/exp3-coequal-2026-12-08/aggregate.json "$REPORT_OUTPUT"
```

**Measured results.** All 72 logistic and 72 Ridge fits completed.
Each arm/task scored 70 technical wells across 18 held-out conditions
with no preprocessing or fit failures. The pooled metrics weight the
18 conditions equally. The mean reference signed error is zero after
pooling, with large opposite signed errors at the endpoints.

| Representation | Identity balanced accuracy | Macro-F1 | Ridge MAE (ppm) | RMSE (ppm) | Signed error (ppm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| A Raw/Full | 0.069444 | 0.066349 | 2.102302 | 4.080258 | −0.368989 |
| B Raw/Compact8 | 0.000000 | 0.000000 | 2.471044 | 3.322722 | −1.142737 |
| C Area/Full | 0.236111 | 0.234657 | 1.778170 | 3.790065 | −0.030304 |
| D Area/Compact8 | 0.000000 | 0.000000 | 3.064543 | 4.325795 | −1.654194 |
| Fold-local mean | — | — | 8.333333 | 9.354143 | 0.000000 |

Area/Full had the highest identity balanced accuracy and lowest
concentration MAE, including at each nominal level. Both Compact8 arms
made zero correct identity predictions. Raw/Compact8 had the lowest
concentration RMSE. Every Ridge arm beat the training mean on pooled
MAE and RMSE, had its largest level-specific MAE at 20 ppm and
underpredicted 20 ppm on average. The 10 ppm folds interpolate and
5/20 ppm folds extrapolate. [Figures, captions and numerical tables](EXP3_COEQUAL_BASELINE_RESULTS.md)

**Verification and attempts.** Before measuring, the test for the missing
runner failed as expected and all seven focused tests then passed on fabricated
fixtures. The eligibility (11), LOGO (14) and scoped worksheet (11) tests and
fabricated reporting smoke test passed. An independent post-run calculation
checked exact validation and training membership, weight sums, one
score per held-out well per arm/task, the confusion matrix, balanced accuracy,
macro-F1, concentration metrics and mean reference using the 144 saved folds.
It verified the four CSV table counts without opening the workbook or refitting.
The initial `python -m unittest discover -s tests -q` process exited with status
143 without test output. A verbose retry, `python -m unittest discover -s tests -v`
under the same pinned environment and single-thread settings, passed all
223 tests. The source of the first interruption was undetermined. No code or
measured fit changed for the retry. After plot inspection, the reporting script
adjusted the zero score markers and the concentration legend position.
Replotting with matplotlib 3.10.7 reproduced all four source CSVs byte for byte.
Both final one-page PDFs were rendered using `pdftoppm -png -singlefile
-scale-to 1250` and visually checked. Both figure families include 300 dpi PNGs.
The 15 notebook-gate tests also passed via
`python3 -m unittest discover -s tests -p test_research_notebook_gate.py -q`.
Public artifact checks matched the archived aggregate bytes and excluded
private input locations, digests and per-well fields. A prefix check verified
that prior notebook, decision, run, handoff and claims records were preserved.

**Limitations and next decision.** Class recalls combine three conditions per
species. Overlapping training folds and shared-solution replicates do not
support independent-well or overlapping-fold confidence intervals. The uniform
1/6 identity reference is descriptive. Concentration uses supplied nominal identity
and two calibration levels per fold. Joint identification and quantification,
independent-batch transfer and mixtures remain untested. The Researcher and
ChatGPT review the observed results and claim limits in draft PR #59. Further
measured work or merge requires separate approval.

## Entry 075 — 2026-12-09 — Independent midpoint review and Antigravity archive integration

**Historical events (December 8–9, 2026).** At the Researcher's request ChatGPT reviewed the entire project, the frozen D-035 baseline and its scientific viability; the review is PR #59 review 6251323076. ChatGPT checked the public aggregate arithmetic, 144 saved folds and membership/weights, 1,060 fields and actual PNGs; no new fits or complete private checksum/PDF/test rerun at that review. Independent Antigravity assignment Issue #60 asked for a skeptical fresh-session audit of the scientific premise, testbed, comparator novelty, prior failures, latest results and figures. Antigravity reported a read-only review, froze original report before consulting ChatGPT's PR review and appended a comparison addendum. The frozen primary a1608b3 and addendum e02b936 are retained in the private archive. At the Researcher's request all nine original review files were integrated via private PR #7 (merge 6acc0941690e46f8250aac375cc5afe53c3ce8aa); verified all six original Git blob identities match the frozen commit, with only nine new archive paths. See the [public-safe independent review and coordinator disposition](reviews/ISSUE60_MIDPOINT_REVIEW.md), which maps every finding F-01–F-14, sources, evidence depth, limitations and alternatives.

**Scientific findings and disagreement.** Both reviewers retain D-035 as executed, recognize technical grouping, limited six-class performance, no valid matched-blank correction, weak synthetic evidence and need for classical comparators. Antigravity recommended narrower calibration transfer, testbed redesign and stopping policy work pending a short diagnostic; it highlighted 72.22%/68.06% adjacent ranked class errors and PFPA20's 71.38% contribution to C MSE. Coordinator verified those diagnostics, but disputed claims of proven chemical non-identifiability, exact 22-fold penalty equivalence, causal attribution and universal RL/SLM restrictions. Discrepancies include area window, feature definitions, zero composition metadata, shift metrics, model settings, code paths and figure descriptions. Preserve originals and mark errors; no silent rewriting or new scientific acceptance. The full-text/abstract/metadata evidence tiers are reviewer-reported; not all papers rechecked by ChatGPT. No new scientific or wet-lab run for this integration.

**Researcher response and next direction.** Researcher asked to assess the underlying thesis question rather than just validation and challenged whether old chemometrics might change the assay verdict. Private follow-up issue #4 asks for reconsideration and errata; no reply at integration. Proposed /grill-me was not carried out. Researcher later requested actual exploratory training and then to return to project work without prolonged searching. Those separate records follow. D-008/D-010/D-012 coequal targets remain; no pivot, threshold or method approved. Researcher explicitly requires all agents' work, failed experiments, reasoning and decision consequences integrated into the canonical notebook/main via PR, not only private archives. Retain public-safe reports here and restricted originals in controlled storage. Archival integration of PR #59 records does not certify the assay, authorize a new fit or claim manuscript readiness.

## Entry 076 — 2026-12-09 — Historical PLS-DA reconstruction and Exp3 method search

**Recorded retrospectively; work occurred in the preceding research conversations.** Researcher challenged whether the poor D-035 scores reflected the learning method rather than the chemical testbed and explicitly requested alternative training. The historical July model used median 650–700 nm subtraction, 380–600 nm spectra, six-component PLS-DA and concentration-held-out CV; reported condition BA 0.6111 within Exp3 and 0.2778 on Exp5. The original code was unavailable. ChatGPT reconstructed PLS using only the registered 70 Exp3 wells /18 groups; first wavelength-column check failed and was corrected. 24 successful fits: unweighted LOCO condition mean-score BA 0.444444, weighted LOCO 0.444444, weighted LOGO 0.111111; separate well-based scores 0.402778, 0.458333, 0.152778. Original historical result not reproduced; earlier conversation mixed scoring estimands. No claim of exact reproduction.

Researcher then requested actual feature/model alternatives. Initial larger search timed out. Reduced screen used seven fixed representations, five model configurations, three grouped splits (no LOGO PLS), 91 comparisons /588 completed fits. Condition means for training, source-only scaling, group-held-out well score aggregation; 70 wells /18 groups. Best LOCO 0.50, balanced3 0.4444, tested LOGO subset 0.2222; Compact8 LOCO 0.3333. Full model-feature definitions, parameters, separate estimands and transcribed results in [coordinator exploratory report](COORDINATOR_EXPLORATORY_RESULTS.md). Exact transient code and fit traces not retained; archive limitations explicitly acknowledged. Not a refit or replacement of D-035.

## Entry 077 — 2026-12-09 — Explicit exploratory Exp8 test and holdout exposure correction

Researcher requested Exp3+Exp5 training and Exp8 testing. ChatGPT used 123 nominal retained training wells represented by 36 conditions and 18 Exp8 wells in six nominal 10 ppm conditions. 56 model-feature combinations: 49 at 1/6 condition BA, six at 2/6, one at 0/6. Training used historical condition averages, prior Exp3 exclusions preserved; Exp8 workbook hash reported verified. Original run source unavailable; [complete aggregate table](results/coordinator-exploratory-2026-12-09/exp8_aggregate.csv), original predictions retained privately. This does not establish independent robust transfer. This researcher-requested use **consumed the planned pristine Exp8 holdout**. Preserve all prior role/exposure records as historical, but never again describe Exp8 as unseen or use it for new method choices. Future final evaluation needs a new independent preparation/batch. D-037 records this factual correction.

## Entry 078 — 2026-12-09 — Feature alternatives and bidirectional transfer screen

Researcher asked to explore alternative spectral features. Discussion considered derivatives, band areas, peak shapes, spectral moments, PCA/PLS, wavelets, SNV/MSC/EMSC and MCR-ALS; exact later chat search trace unavailable (do not invent bibliography). Researcher requested training. ChatGPT performed exploratory Exp3->5 and Exp5->3 comparisons, source-only fitting reported; Exp8 excluded. Five preprocessings, eight feature families with PCA dimensions 2/4/6, eight model configurations; 704 planned fits, 674 completed and 30 ineligible. Full 337 pairs and 674 scores, skips and original prediction CSV archived. Best Raw/PCA6/PLSDA3 mean BA 0.472222 (0.50/0.4444); Area/D1/RBF SVM C10 both 0.4444; overall 0.28973, only two pairs >0.40 both ways. PFHxA descriptive mean recall 0.0307 across configurations. These are correlated exploratory comparisons on exposed plates, not independent replicates or selected-model validation. Original executable and exact new feature implementation details unavailable. See [report and all aggregate tables](COORDINATOR_EXPLORATORY_RESULTS.md).

## Entry 079 — 2026-12-09 — Scientific reassessment and bounded resumption

The researcher requested a new assessment then asked to stop prolonging searches and resume the project. Evidence: weak transfer persists across multiple representations and estimators; best-of-many scores are not an unbiased performance estimate; current results do not establish that the chemical assay is impossible. Retain cost-aware experiment selection question, coequal identity/concentration targets and core RL/SLM comparisons, with classical comparators and independent evaluation. No thesis pivot, narrower assay target, new gate or universal model selected. Next assigned task (Codex, controlled archive issue #5): test pairwise separability, matched-concentration six-class discrimination, and known-identity concentration transfer on previously exposed Exp3/5 only. Fixed Raw/Area prototypes and simple ratio / one-component PLS calibration under both directions, with complete group-level reporting and limitations; no broad optimization, Exp8, new wet lab, RL/SLM or policy execution. Exact scope and roles in the assigned private brief. This follows the Researcher's direction to continue, not an automatic decision to abandon the assay or move to a new phase.

## Entry 080 — 2026-12-09 — Canonical integration of coordinator training records

Researcher explicitly requested separate PR and merge of ChatGPT's model-training record before Codex resumes, then corrected coordinator for storing only in private repository. All five original CSV artifacts were recovered and matched by Git blob identity; private PR #6 merged nine archive files at b3896eaf9065b357ddc41215fefcaf7153ab9b88. Earlier transient Exp3 results separately transcribed, not recreated or misrepresented as reproducible runs. Public-safe [report](COORDINATOR_EXPLORATORY_RESULTS.md) and complete configuration-level aggregate tables added to canonical project along with Entries 076–080, D-037, Handoff 072 and state/index. Antigravity records integrated separately in Entry 075; all original review files retained. Original restricted predictions, raw data and detailed archive provenance remain private under D-031, while every action, result, failure, decision and archive locator is discoverable from canonical history. No new fit, no model/assay acceptance or revised primary outcome. Researcher reaffirmed that every agent must record work and decision consequences before handoff; private archival work alone is insufficient. Preserve the existing notebook gate, no new workflow.

## Entry 081 — 2026-12-10 — Bounded Phase 1 transfer diagnostic, protocol and execution

Under the Researcher's scoped [controlled archive Issue #5](https://github.com/batuzunoglu/cears-research-data/issues/5) approval, Codex completed the fixed Exp3/Exp5 diagnostic (D-008/D-010/D-012/D-016/D-017/D-020/D-026/D-034–037). The full restricted protocol and execution are preserved as private notebook Entries 081–082 at [the immutable merged package](https://github.com/batuzunoglu/cears-research-data/tree/813ea1673298428c613eef3d73d012eb2ff04300/phase1/issue-5-batch-transfer-2026-12-10). Prior observations, exclusions, provisional label flags, shared-solution grouping and historical evaluation roles remain unchanged. No new physical measurements. The rationale was to distinguish matched-level chemical discrimination and known-identity cross-batch calibration from the previous broad classifier search. Do not compare these conditional estimands directly with D-035 or unknown-concentration identity.

Protocol and runner frozen before the measured-input run at private commit 605f4748f43768a3a877a0732a788a799f2c512e. Each species–nominal-concentration group is represented by its mean spectrum; source-only channel scaling and nearest-prototype squared Euclidean distance for Raw Full176 and Area Full176; six-way and all 15 restricted pair comparisons at each matched nominal concentration in both directions. Area uses the existing signed 380–580 nm integral and positive-area guard. Separate species-specific OLS with intercept on A420/A518 and one-component Area PLS regression with source-only scaling, compared against source-mean nominal concentration. Keep signed error, MAE, RMSE, bias, all predictions and failures unclipped; no target-driven model tuning. The exact equations, settings, roster checks, input hashes, commands, dependency versions, figure sources and complete private outputs are in the pinned package. No external literature used for this fixed diagnostic; earlier project results and Issue #5 motivate the design.

Observed: matched-level discrimination remains imperfect and direction-dependent; PFOA/PFNA remains difficult. Both known-identity calibration methods beat the simple source mean in both directions; the ratio had the lower pooled MAE and RMSE in both directions. Errors are largest at the highest studied level; opposing directional biases motivate a prospective reference-standard acquisition feasibility test, not a demonstrated adaptation benefit. All 24 calibration fits completed. No winner for deployment, new policy execution, assay pivot or threshold accepted. No independent preparation/batch validation or joint identification/quantification established. Complete numeric tables, condition-level predictions, figure families and run log remain in the controlled archive; this public-safe continuation links rather than republishes restricted outputs.

Incidental preliminary combined-manifest tally included Exp8 candidate metadata dispositions, contrary to the intended scope; recorded as a deviation, not concealed. Codex reports no Exp8 spectra or saved outcomes were opened; the reviewed runner restricts measurement workbooks to Exp3/5. Future exploratory metadata inventories must filter authorized experiments before tallying. Exp8 remains exposed and prohibited for further development.

## Entry 082 — 2026-12-10 — Coordinator review, archival integration and canonical closeout

The Researcher asked to merge private PR #8 if review passed and reaffirmed that every substantive operation must keep the canonical records current. ChatGPT reviewed the 25 changed paths, protocol, notebook, runner, saved-result verifier and run record; independently recomputed identity counts, pooled MAE/RMSE/bias, PFOA/PFNA pair counts and group/well totals from committed predictions. These agreed with the report. Verified the runner Git blob was unchanged from the freeze to the reviewed head. Codex reported 33 focused software tests passed and all three PDFs rendered/inspected; ChatGPT did not rerun those tests, reopen workbooks, verify every private input hash, render figures or independently audit terminal history. No hosted workflow/status checks were returned for the private head. No scientific fit was rerun. See [review](https://github.com/batuzunoglu/cears-research-data/pull/8#issuecomment-7609845771) and [private PR #8](https://github.com/batuzunoglu/cears-research-data/pull/8), merged at 813ea1673298428c613eef3d73d012eb2ff04300. The private notebook and original artifacts are retained without deletion. Archival acceptance is not validation of the assay, approval of a selected model, or authorization of the prospective proposal.

The Researcher explicitly requested this canonical documentation update and ongoing maintenance. D-038, Handoff 073, current state, index and experiment run record are synchronized in this documentation-only PR. The public-safe summary is based on the reviewed pending canonical handoff; no raw spectra, specimen-level prediction records, restricted exact scores, local paths or private input manifests are published. No new data access, code fitting, experiment, policy or scientific approval. Next decision: separately design/review a prospective calibration-transfer feasibility test with disjoint independently prepared reference candidates and evaluator, fixed source baseline/update and equal-budget comparators, while preserving both coequal Phase 1 objectives. No new execution authorized. This task records the decision and work before handoff; future private tasks remain incomplete until their corresponding canonical public-safe documentation is integrated.

## Entry 083 — 2026-12-10 — Proposed prospective one-reference feasibility design

The researcher requested protocol design following D-038. The coordinator proposed testing whether one separately prepared target-batch reference can lower known-identity concentration error relative to Exp3 source-only A420/A518 OLS, and whether a prespecified high-level heuristic helps relative to uniform selection. Opposing transfer biases and larger high-level errors in Entry 081 motivated the offset hypothesis. The proposed plate had 18 candidate plus 18 separate evaluator preparations over the six species and 5/10/20 ppm, with two technical wells each (72 sample wells), plus up to 24 blanks/QC and layout positions. Proposed calibration added the nominal-minus-predicted ppm residual from one candidate only to the same species' intercept. Budget-zero scores, 18 uniform actions and six 20 ppm actions were to use the same independently prepared blinded evaluator, with a separate source-only matched-level identity diagnostic. A pooled shift assumes common cross-species effects, slope estimation needs distinct reference levels, and a single real action does not provide matched alternatives. Offline replay is distinct from prospective one-action execution. Preparation genealogy, plate design, reagent recipe, QC and future independent-batch validation would require review. No external literature, new approval, data access beyond existing reports, fitting, wet lab or run. The proposal is retained in [private Issue #9](https://github.com/batuzunoglu/cears-research-data/issues/9). Entry 084 records its subsequent deferral.

## Entry 084 — 2026-12-12 — Existing-data-first reassessment

The researcher asked to reassess the original Exp3/5/8 strategy and request new experiments only when needed. The coordinator's [reassessment](https://github.com/batuzunoglu/cears-research-data/issues/9#issuecomment-7662903243) examined the charter, decision history, relevant notebook entries and the historical measured pilot, Stage A and Issue #5 evidence. It corrected the assumption that independent final validation was a prerequisite for the immediate development task. The prospective plate from Entry 083 is deferred. Exp8 was exposed in Entry 077 and remains excluded under D-037. Existing saved predictions, if valid, allow a bounded retrospective Exp3→Exp5 replay under the original disjoint 12 acquisition/six evaluator nominal condition split. The proposed comparison uses one species-local saved residual and the fixed evaluator. Within-species higher-level selection uses the higher of two available levels, which can be below 20 ppm. Keep protected roles, separate identity and calibration objectives, and all charter comparison arms. No raw measurements, refit, numerical replay or external literature was used for the reassessment. The replay needed scoped researcher approval before execution. Genuine validation will require suitable unexposed, independently prepared evidence.

## Entry 085 — 2026-12-12 — Scoped replay approval and protocol freeze

Codex acknowledged the complete AGENTS.md at canonical `743cda4b93f43a6ccaacd894c618d7006a90311a`, the charter and amendments, D-001–038 with amendments, README, current state, workflow, notebook index, full Entries 001–002, 034–036, 055 and 077–082, Handoff 073, canonical PR #62 and the method, report and review of pinned private PR #8. Both assigned remote main heads matched. Codex is the only writer, the Researcher owns review and approval, and ChatGPT co-reviews science and code. Phase 1 known-identity calibration feasibility informs Phase 2 NES under D-008/010/012/026/034/037/038. The [active assignment](https://github.com/batuzunoglu/cears-research-data/issues/9#issuecomment-7665372267) approved exactly one replay and two scoped draft deliverables. D-039 records the limited approval for review.

Use only the two scoped saved tables and their pinned checksum and run provenance from [PR #8](https://github.com/batuzunoglu/cears-research-data/tree/813ea1673298428c613eef3d73d012eb2ff04300/phase1/issue-5-batch-transfer-2026-12-10). Check hashes, uniqueness, finiteness and agreement with the original roles in [nes_protocol.py](../scientific_experiment_selection/nes_protocol.py). The source model is saved Exp3→Exp5 Ratio OLS. For candidate nominal ppm c and frozen prediction p, reveal the candidate once and add c − p only to the same species' fixed evaluator prediction. Compare unchanged budget zero and budget one on the same six groups using group-equal MAE, RMSE and signed bias (predicted minus nominal). Report paired deltas, exact MAE win/tie/loss, all actions, mean of per-action RMSE and pooled RMSE. Metadata-only selection weights 12 uniform actions by 1/12 each or six higher-available-level actions by 1/6 each. One condition is one proxy unit. Larger historical errors at higher levels motivate the heuristic, with no optimized DoE or retrospective action selection. There is no Monte Carlo seed. The two policies reuse the same exposed six-group evaluator. Species-level conclusions are limited by one concentration per species and uncertain preparation independence.

Seven fabricated tests passed before the replay, including selector inputs, one reveal, evaluator isolation, complete coverage and adverse cases. The archive includes the frozen runnable protocol and commands. The GitHub connector provided scoped evidence and remote-head confirmation after CLI network/authentication problems. The local private checkout was stale and left untouched. See the private notebook for the startup attempts and recovery. No numerical replay, fit, new decision beyond the scoped approval, simulation study, new spectra, Exp8 access, external literature or physical experiment at this checkpoint.

## Entry 086 — 2026-12-12 — Observed saved-output replay and canonical continuation

One authorized retrospective replay completed after private freeze `4696c0743c0910961494c2d5b6ad8a08ec109702` and local canonical protocol commit `e161b504c95263c20e771fce7c1ef05ab1103aac`. The checksum and run provenance matched the scoped private archive. Exactly 18 unique finite predictions matched the historical disjoint Exp5 roles, and all 12 budget-one actions and their six-group evaluations completed. The two distributions both reduced expected MAE and mean per-action RMSE relative to the frozen budget-zero baseline. Each included adverse individual actions as well as improvements. The higher-level heuristic had higher expected MAE and RMSE than uniform on this evaluator. The evidence is a retrospective calculation on archived predictions derived from physical measurements. It establishes no general selector advantage, independent calibration transfer, joint identity/concentration performance or physical savings. One evaluator level per species limits separate species and level interpretation. The shared evaluator is historically exposed and preparation independence is uncertain.

The seven fabricated tests passed before execution. The saved-output verifier checked CSV/JSON agreement, the baseline, all action predictions and paired scores, both policy supports and their summary arithmetic without reopening the input tables. Both PDFs rendered and passed label checks. The archived runner's Git blob matches the frozen version. A pre-run connector transfer introduced terminal messages into an unpublished tentative commit. Blob comparison caught this before branch creation and the corrected freeze was verified against local files before saved inputs were opened. The [pinned private report and package](https://github.com/batuzunoglu/cears-research-data/tree/26db7645b3c48efd2d8a1e941464db01f68f7763/phase1/issue-9-reference-replay-2026-12-12) retain complete numeric results, figures, runnable commands, software versions, hashes, failure history and private notebook supplement. [Private draft PR #10](https://github.com/batuzunoglu/cears-research-data/pull/10) is open for review. Only qualitative findings and non-sensitive provenance are carried here.

No execution failure, new fit, simulated study, raw or Exp8 access, new laboratory measurement or additional scientific decision. This documentation update ran no experiment. D-039 remains a scoped approval record. The Researcher and ChatGPT review the two draft PRs, including the negative outcomes and limitations, before any further scientific or integration decision. Keep Issue #9 open and the prospective plate deferred.

## Entry 087 — 2026-12-12 — Canonical draft publication recovery

After an interrupted publication attempt, the Researcher confirmed that the private draft and single replay were complete, directed Codex to honor the connector's denied blob requests, and authorized use of local Git and the GitHub CLI for the pending public-safe draft. The isolated documentation branch already held the protocol freeze and all six synchronized records. The initial sandboxed GitHub CLI probe could not reach the GitHub API. The authorized network-enabled `gh api user --jq .login` confirmed the existing account. Read-only CLI queries confirmed the assigned public main SHA, the open private draft at its pinned result commit, and the absence of a public draft for this branch at resumption. Codex rechecked the documentation-only diff, historical byte prefixes and existing notebook gate. The review boundary is the Researcher and ChatGPT on both drafts. No additional replay, private input retrieval, numerical analysis, methodological decision or fit.

## Entry 088 — 2026-12-12 — Draft description disclosure check

Local Git pushed the six-file canonical documentation branch. Automatic review denied the initial draft description because it included restricted-archive links and qualitative findings. The description for the public draft is limited to the documentation scope, checks and review gate. The versioned records retain the authorized public-safe continuation. No additional research decision, publication of numeric outputs, analysis or replay.

## Entry 089 — 2026-12-12 — Coordinator review and researcher-authorized archival integration

The Researcher authorized merge after review of both drafts. The coordinator inspected the 17 private changed paths, frozen protocol, implementation, fixture tests, plotting source, notebook, run record and saved outputs. Independently checked all 18 scoped upstream predictions and historical 12/6 group roles, offsets, all 72 updated predictions, baseline/action errors, paired changes, both policy supports, pooled RMSE, win/tie/loss and CSV/JSON parity; numerical results agreed. Verified that the protocol, runner, fixture tests and plotting source Git blobs match the private pre-run freeze. The small expected error reductions and adverse actions remain descriptive; the higher-level heuristic did not outperform uniform on MAE or RMSE. No independent validation, general policy superiority or physical savings inferred. The seven local tests, input/package hash checks and PDF rendering/label checks remain Codex-reported; coordinator did not rerun them, independently rehash binary artifacts, inspect rendered figures, audit terminal history or repeat the replay. No hosted workflow results returned for the private head. [Private review](https://github.com/batuzunoglu/cears-research-data/pull/10#pullrequestreview-6317528857).

Private PR #10 merged with researcher authorization at `ee52c67d61397a38b48656a9ac4f72a7e3c1abe7`. Public draft PR #63 was reviewed at `84ea8ddaca135f8c138b8f83085f3e7d197f1a99`: all six required records updated, historical notebook/decision/handoff/run-record prefixes preserved and all three hosted workflows passed at that head. [Canonical review](https://github.com/batuzunoglu/scientific-experiment-selection/pull/63#pullrequestreview-6317529062). This additional documentation-only entry and synchronized records capture the review before canonical integration. Fresh checks on the updated head and actual canonical merge precede closing Issue #9. No new scientific decision, model fit, replay, protected-data access, physical measurement or new execution authorization. The prospective plate remains deferred; preserve both coequal Phase 1 analytical goals and all charter comparisons. Next decision: review a bounded sequential retrospective or synthetic experiment-selection design, not automatic implementation.

## Entry 090 — 2026-12-12 — Proposed sequential reference acquisition replay

The coordinator proposed a Phase 2 exploratory known-identity calibration NES diagnostic after Issue #9 merged in both repositories and closed. In Issue #9 expected error fell slightly while individual actions worsened MAE, and higher-level selection did not outperform uniform. Those observations motivate testing how successive species-local references affect scores at matched budgets. The proposal retained the frozen Exp3 source model, 12 historically assigned Exp5 candidates, disjoint six-group fixed evaluator, coequal identity goal and all charter comparison arms. It compared uniform, balanced coverage, higher-level coverage and a residual-priority second pass. Mean-of-acquired residuals was proposed instead of summing or taking the last residual, which respectively double count a correction or discard the first reference. Broader model searches, immediate simulator development and the prospective plate were deferred from this diagnostic. The limited exposed roster cannot provide independent validation. No external sources were used for this original design, no data were reopened or scored, and no approval is imputed to the initial proposal. [Issue #11](https://github.com/batuzunoglu/cears-research-data/issues/11).

## Entry 091 — 2026-12-12 — Approved sequential replay and protocol freeze

The [active assignment](https://github.com/batuzunoglu/cears-research-data/issues/11#issuecomment-7665974603) authorizes Codex as sole writer to implement one saved-output replay and two drafts for the Researcher and ChatGPT. Codex acknowledged AGENTS.md at canonical base `4b74947e42104b38aa897ed3316062cc561cb6d7`, read the complete charter and decisions and amendments, README, current state, workflow, notebook index, Entries 030, 034–036, 055, 077–089, Handoff 076, closed Issue #9 and its two PR reviews. Both assigned repository heads matched. D-008/010/012/026/034/037/038/039 continue to govern. Proposed D-040 documents the scoped approval for review.

Before scoring, freeze exact source-only Exp3→Exp5 Ratio OLS inputs under the Issue #5 archive pin, original nominal group roles in [nes_protocol.py](../scientific_experiment_selection/nes_protocol.py) and archived budget-zero/one comparisons from Issue #9. For acquired subset A, residual d_a = c_a − p_a for nominal reference c_a and saved prediction p_a. Add the mean within-species residual of acquired references to that species' original evaluator prediction, using zero if none were acquired. The update is a constant species-local intercept correction, with no recursive correction or clipping. One condition costs one proxy unit. Four no-replacement policies fixed before scoring use all remaining candidates uniformly, minimum-count species coverage, higher-available-level coverage within minimum-count species, or balanced coverage followed after six acquisitions by priority for the largest absolute first offset among singly sampled species. Exact probability propagation sums P(A)π(a|A) over incoming subset edges. The policy interface sees only candidate metadata and revealed acquisitions. The scorer separately applies group-equal MAE, RMSE and bias, with expected per-state and pooled RMSE, baseline and incremental worsening probabilities, reachable counts and species coverage. The primary budget-average spans 1–11; early spans 1–6 and late spans 7–11. Residual-priority minus balanced coverage is the late mechanism contrast. There is no Monte Carlo seed, fitting or evaluator-guided tuning.

Ten fabricated tests passed before archive scoring, including exact brute-force agreement, hidden-outcome and evaluator isolation, normalization, adverse/tie handling and split checks. The original fixture for the post-reveal check did not change the rank; corrected the perturbation without changing the policy. The isolated source checkouts and frozen private protocol retain exact code, commands and archived provenance. No prediction values opened or scored, new fit, experiment, new physical observation, simulated study, Exp8 access or external literature at this checkpoint. The next authorized activity is one saved-output numerical replay.

## Entry 092 — 2026-12-12 — Observed sequential replay and draft handoff

The authorized saved-output replay completed once from private freeze `f1a98d34a2b3d714355263600775313542236fd7` after canonical protocol commit `c910fbf021ada6d60814614df7f004452bbfb293`. Scoped inputs matched both immutable archive manifests and the historical disjoint roles. The complete subset enumeration conserved probability at each budget, matched both first-pass policies and reproduced the saved Issue #9 budget-zero and budget-one cases within the frozen comparison tolerance. All policies share the fully acquired terminal subset and predictions. The predeclared primary and secondary comparisons retain all four policies and both adverse baseline outcomes and worsening transitions. Expected MAE was below budget zero at every positive budget for every policy on this evaluator. Residual priority had lower mean late-window MAE than balanced coverage, and higher-level coverage had higher primary-window MAE than uniform. No policy was selected for further use. These are calculations on saved predictions from measurements and historically exposed data. Repeated scoring of the same six evaluator groups, one evaluator level per species, provisional labels and preparation uncertainty limit generalization and physical interpretation.

Ten fabricated tests passed before execution. The sparse private checkout initially needed its index populated and Git needed the registered attributes file during staging; the isolated checkout was clean at the freeze and no raw directory was opened. The first saved-output audit caught absent column headers on the four CSV exports. Only headers were added and all original row bytes were verified against the retained hashes. The production exporter received a one-line header fix after the run, with the scoring code unchanged. The subsequent audit passed on the existing outputs. Twelve fabricated tests passed, including the original ten and two export regression tests. All three PDFs rendered and their labels and PNG dimensions passed checks. [Private draft PR #12](https://github.com/batuzunoglu/cears-research-data/pull/12) and the [pinned private package](https://github.com/batuzunoglu/cears-research-data/tree/391b764cf8536d35145eeb5ac81ba6f38d4fb560/phase2/issue-11-sequential-replay-2026-12-12) retain the exact score and probability records, figures, commands, versions, hashes, failures and repairs. No further replay, model fit, simulation study, new physical experiment, raw data or Exp8 access. No new scientific decision beyond D-040. The Researcher and ChatGPT review both drafts before any decision on a separately scoped multi-scenario simulator. Issue #11 stays open.

## Entry 093 — 2026-12-12 — Coordinator review and researcher-authorized sequential replay archival integration

The researcher authorized merging both reviewed Issue #11 drafts. Coordinator read the 27 changed private paths, protocol, scoring and policy implementation, report, notebook and execution/repair records. Independently checked all 4096 saved subset score rows against archived Issue #9 baseline predictions and offsets, 6475 policy-state probability rows, 33900 transition rows (eligible actions, conditional probabilities, flows, incoming/outgoing mass, signed metric changes and adverse/tie classifications), and 52 budget summaries (mass, counts, expected MAE/RMSE/bias, pooled RMSE and worsening/transition outcomes). Checked fields agreed within floating-point tolerance. Frozen protocol, fixture tests, plotting and verifier blobs matched; the runner differed only by the CSV header write. The first audit failure and repair are preserved. The ten/twelve local tests, pre/post body hashes, package checksums and PDF rendering remain Codex-reported; coordinator did not rerun tests or replay, independently hash all artifact bytes, inspect rendered PDFs or audit terminal history. No hosted private workflow results returned. The favorable late-window adaptive contrast is descriptive of the historically exposed evaluator, not independent validation or general policy superiority. [Private review](https://github.com/batuzunoglu/cears-research-data/pull/12#pullrequestreview-6317865050).

Private PR #12 merged with researcher authorization at `d891701519075b83c3cda111ad42ceee585032fb`. [Canonical review](https://github.com/batuzunoglu/scientific-experiment-selection/pull/64#pullrequestreview-6317865363) verified all seven assigned documentation paths, append-only history, and all three hosted workflows at `be29b7743cdb100d700bd28837fbdfd665cd5971`. This documentation-only continuation synchronizes all six mandatory records and README; new-head checks and successful canonical merge are required before Issue #11 closure. No new fit, replay, physical measurement, protected-data access, methodological decision or simulation authorization. Next: researcher/coordinator review a separately scoped multi-scenario simulator with independent generated candidate/evaluator preparations and held-out scenarios, then conventional active learning/Bayesian comparators, RL and SLM arms. Both original analytical objectives remain coequal; prospective measurements remain deferred. No new execution authorized.

## Entry 094 — 2026-12-14 — Approved synthetic calibration benchmark assignment

[Issue #13](https://github.com/batuzunoglu/cears-research-data/issues/13) delegates one bounded Phase 2 known-identity calibration benchmark to Codex as sole implementation and shared-notebook writer. The Researcher and ChatGPT review at draft. Antigravity owns a separate read-only methods review in [Issue #14](https://github.com/batuzunoglu/cears-research-data/issues/14). Canonical base is `b6c5838bec48dd12f8fd92ff79039792bb5b9483`, private archive base `d891701519075b83c3cda111ad42ceee585032fb`. Codex acknowledged the AGENTS.md version at that canonical base, read the full charter and amendments, D-001–040 and amendments, README, current state, agent workflow and index, complete scoped Entries 030–031, 039–046, 049–055 and 081–093, Handoff 078, the latest relevant Issues and the preceding PRs. Issue #11 and both its PRs are closed and integrated. [Issue #11 closure](https://github.com/batuzunoglu/cears-research-data/issues/11#issuecomment-7666391016)

Earlier known-identity replay gave lower mean error alongside adverse actions. Its exposed evaluator, six fixed groups and uncertain preparation independence motivate paired independent generated evaluator preparations and multiple scenarios now. Replaying the old panel would keep its same evidentiary limitations. Reviving the binary spectral generator in deferred Issue #48 would address a different target. Direct prescreening would require access to an unpurchased outcome. The approved choice abstracts the concentration residual and compares uniform, nominal coverage, higher-level coverage, late residual priority, uncertainty sampling and goal-oriented Bayesian design on a common Gaussian learner and equal budget. This preserves the original coequal identity target, raw controls for future spectral work and full charter roadmap. D-008/010/012/022/023/025/026/034/037–040 govern. The [method record](SYNTHETIC_CALIBRATION_BENCHMARK.md) lists the exact parameters, equations, assumptions and verified primary sources.

This entry records the approved assignment and pre-result motivation. No new measurements, protected access, saved-output replay, development score sweep, reward, numerical RL or SLM training, or frozen run occurred for this entry. Scope authorizes one locked synthetic matrix and private draft staging under D-031. Public disclosure and merge require separate researcher authorization.

## Entry 095 — 2026-12-14 — Pre-result freeze and fabricated checks

Frozen finite-grid design and formulas are in [the method record](SYNTHETIC_CALIBRATION_BENCHMARK.md), [protocol JSON](results/synthetic_calibration/protocol.json) and [source/test manifest](results/synthetic_calibration/freeze.json). The fixed generator, learner, six acquisition rules, tie streams, 12 proxy-unit budget, 36 independent generated evaluator preparations within each shared latent batch, and all order/regime pairing follow Issue #13. Independent prepared roles are tested at the object/seed level. Corrected predictions have no clipping. No candidate scores at reserved seeds were inspected before freezing. Planned counts are 160 scenarios, 2,880 trajectories, 34,560 acquisitions and 37,440 checkpoints. No outcomes were observed at this checkpoint.

The acquisition/evaluation loop uses immutable snapshots, the existing public nominal design constants, proxy-budget object and one-shot oracle. Candidate draw order follows ACQUISITION. Post-ranking tie draws use lexically sorted preparation identifiers. The two variance scores depend on the acquired designs and can diverge without access to outcomes. At the prior on the fabricated fixture, local uncertainty ranks 20 ppm first and the integrated criterion ranks 10 ppm first. The method record derives the squared-error utility and distinguishes it from entropy and search for an optimum. Absolute (10^{-12}) roundoff tolerance is used for acquisition ties, deterioration and common endpoint predictions. The two coverage expectations reported are nominal working-model 0.95 and the evaluator-only Gaussian probability calculated with the simulated latent curve and its true preparation noise, neither of which affects selection. Empirical coverage uses the independently generated preparations. Contrasts treat the 20 paired scenario seeds as replication units. Undefined constituents retain their planned slots. These reporting choices were fixed before the run.

The exact commands used were `python -m unittest discover -s tests -p test_synthetic_calibration.py -v` (12 passed) and `python -m unittest discover -s tests -v` (235 passed), using Python 3.12.14 / NumPy 2.2.6 from the repository environment. Fixtures use seed 43 or aggregation-only seed identifiers 43 and 44. Tests cover sequential versus batch posterior, PSD and permutation invariance, direct utility, role isolation, counterfactual candidate/evaluator outcomes, determinism, single revelation, all budgets and endpoints, first-pass equality, stable CSV headers, aggregation and injected invalid-action retention. The initial local GitHub CLI and private clone probes encountered network errors. The GitHub connector returned the Issue records and a network-enabled partial sparse clone recovered private staging without reading archived experimental files. The DOI resolver for the 2025 paper was unavailable in the browsing tool; the publisher's article verified the source. No prior measured fit or saved replay was rerun.

Pre-freeze remote check at 2026-12-15 03:45:57 UTC verified private main at the approved base. Issues #13 and #14 had zero posted comments, no open private review PR and no Issue #13/14 review branch. Issue #14 contained the review brief but no independent findings available to incorporate. The implementation owner therefore checked the mathematics on fabricated fixtures and proceeded under the researcher's scoped Issue #13 authorization. This is not independent review or approval. All earlier scientific decisions remain in force. Next activity is exactly one frozen synthetic execution, saved-output verification and draft review. No measured access, other run, scope deviation or additional decision at this checkpoint.

## Entry 096 — 2026-12-14 — Frozen calibration benchmark results and draft-review handoff

**Execution and evidence.** Exactly one synthetic benchmark ran after canonical freeze `1ce4d4e0e7a93d4607a6d3a361fa5aabf45ddcd4` and private freeze `e693f67a391daf0ca7275f2081621e6c841660a1`. The last pre-execution Issue #14 check at 03:46:52 UTC (2026-12-15) still returned the review assignment and no posted findings or review draft. The full result, exact runnable commands, fixtures and provenance are in the [pinned private archive](https://github.com/batuzunoglu/cears-research-data/tree/2795cb08d871bb8411d339f638a70823f3efb708/phase2/issue-13-synthetic-calibration). There were 160 scenarios, 2,880 complete trajectories, 34,560 acquisitions and 37,440 valid checkpoints, with no invalid actions or failures. Of the acquired actions, 24,960 had multiple eligible choices and 6,720 had tied policy scores. Maximum matched-endpoint prediction difference was 2.23e-15 ppm and first-pass Balanced and Residual priority histories agreed under every matched tie stream. Role banks, latent primitives, all trajectories, budgets, uncertainty, action scores and negative cases were preserved. All results are program observations on simulated residuals.

**Primary results.** Pooled mean MAE (ppm, budgets 1–11) was 1.082 Uniform, 1.061 Balanced, 1.077 Higher level, 1.053 Residual priority, 1.072 Uncertainty and 1.019 Bayesian design. The last policy also had pooled RMSE 1.323 ppm, and signed bias +0.108 ppm. The paired contrasts below use 20 seed means with orderings averaged within regime and regimes averaged within each seed. Negative means lower MAE.

| Left minus right | Mean difference (ppm) | Sample SD (ppm) | MCSE (ppm) | Negative / tie / positive seeds |
| --- | ---: | ---: | ---: | ---: |
| Uncertainty minus Uniform | −0.0096 | 0.0721 | 0.0161 | 12 / 0 / 8 |
| Uncertainty minus Balanced | +0.0116 | 0.0712 | 0.0159 | 10 / 0 / 10 |
| Bayesian design minus Uniform | −0.0629 | 0.0802 | 0.0179 | 18 / 0 / 2 |
| Bayesian design minus Balanced | −0.0417 | 0.0694 | 0.0155 | 16 / 0 / 4 |
| Bayesian design minus Uncertainty | −0.0533 | 0.1071 | 0.0240 | 16 / 0 / 4 |
| Residual priority minus Balanced | −0.0072 | 0.0091 | 0.0020 | 15 / 0 / 5 |

Bayesian design minus Uncertainty was −0.0599 ppm for budgets 1–6 and −0.0453 ppm at 7–11. The primary regime means favored Bayesian design most strongly under heterogeneous and slope shifts, and weakly favored Uncertainty in the no-shift control (+0.0032 ppm) and nonlinear case (+0.0025 ppm). All 480 matched Bayesian and Uncertainty orderings diverged on action one, 10 ppm versus 20 ppm. Their covariance criteria use only design geometry and the fixed noise/priors. The residual-priority second pass had a late-window paired difference of −0.0158 ppm versus Balanced (MCSE 0.0045), with adverse cases and regime variation retained. No policy was selected for future work.

**Control, deterioration and intervals.** All policies share pooled MAE 1.554 ppm at budget zero and 0.745 ppm at budget 12. All fully acquired control trajectories worsened relative to their paired budget-zero control, with mean MAE rising from 0.400 to 0.525 ppm. Across primary global windows the fraction exceeding previous-step MAE ranges from 32.7% for Bayesian design to 35.6% for Uncertainty. At full budget, pooled empirical 95% interval coverage was 87.7%, versus simulator-conditional expected coverage 88.4%. In the noisy regime these were 51.1% and 52.4% with fixed working nominal coverage 95%. The interval failure persists under matched full acquisition, illustrating likelihood misspecification. Lower error and reliable uncertainty are separate outcomes.

**Verification and repairs.** All 12 focused and 235 full-suite tests passed before freeze. The frozen source and machine-readable protocol hashes were checked at execution. The saved-output audit verified 34,560 action slots, 37,440 checkpoint slots, all 2,880 trajectories and 103,680 paired seed rows, comparing sequential posterior and scoring against a separate batch computation on archived draws. All five PNG/PDF figure pairs were rendered and checked. The first layout put the shared x label over the legend. The private package keeps a layout-only patch for the plotting copy, with the benchmark and metrics untouched. The pre-run archive whitespace check flagged context spaces in a patch export, resolved with a zero-context patch. The results whitespace check initially flagged CSV CRLF line endings. The check passed using Git's CR-at-EOL setting and the original checksums passed. Neither packaging adjustment caused another benchmark run. No protected inputs, new fit, physical run, reward or additional scientific decision beyond the bounded D-041 approval record. Prior history is unchanged.

**Interpretation and gate.** The 20 scenario seeds supply paired Monte Carlo summaries of this fixed illustrative grid. Generated evaluator preparations share each latent target function and reuse the same nominal settings. The model assumes known identity, a linear species-local correction and illustrative noise/cost. These observations cannot quantify assay accuracy or generalization to independent physical batches. Researcher and ChatGPT review the implementation, evidence, negative results and canonical disclosure diff. Issue #14 independent findings were unavailable before execution. Public disclosure remains pending under D-031. Stop at draft review with no merge, closure, training or follow-on execution.

## Entry 097 — 2026-12-14 — Independent Issue #14 methods review and post-freeze verification

Antigravity independently reviewed the Issue #13 synthetic known-identity calibration protocol, froze the pre-result report at `497b88026767b22d88442ba0e85f210d7029338e` before consulting Codex's results, and appended a separate post-freeze review at `80df91fa0fb7efb01e3f1b226f0b228c3aa6b6c1`. Coordinator inspected the report, addendum and handoff and confirmed the stage-2 Git diff contains only three new files; this verifies preservation by Git, not all SHA-256 claims or the entire historical browsing timeline. Procedural pre-result independence is agent-reported, not external human peer review. The independent review happened after the benchmark execution had begun/completed; do not call it pre-execution approval. [Pinned report and evidence](https://github.com/batuzunoglu/cears-research-data/tree/80df91fa0fb7efb01e3f1b226f0b228c3aa6b6c1/literature/issue-13-methods-review).

Zero critical/blocking defects identified. Four moderate pre-result findings M-1–M-4 and two minor findings m-1–m-2 cover source attribution, EIG equivalence, tie ordering/coverage/deterioration/paired aggregation, two-level identifiability and outcome independence, fixed versus estimated noise and Monte Carlo precision. M-1/M-2 and operational checks M-3.1–M-3.4 are reported addressed in Codex's frozen methods and code. Independent agent reports 32/32 package hashes, 7/7 freeze code hashes, 12/12 fabricated tests, byte-identical protocol output, saved-output audit of 2,880 trajectories, 34,560 actions, 37,440 checkpoints, 103,680 paired differences, bit-exact 160 scenario manifests, 10-decimal variance agreement, canonical patch and notebook-gate pass, and visual checks of five PNG/PDF figure pairs. No benchmark rerun. Coordinator's earlier independent aggregation of 2,880 saved trajectory rows reproduced the six pooled primary MAEs, control deterioration and high-noise coverage. Coordinator did not independently rerun tests, inspect every action/checkpoint, render figures, hash all artifact bytes or audit the terminal history. No hosted private workflow results returned. Sources and exact derivations remain pinned in the private report; relevant sources include Cohn, Ghahramani & Jordan (1996), DOI 10.1613/jair.295; Attia, Alexanderian & Saibaba (2018), DOI 10.1088/1361-6420/aad210; Chaloner & Verdinelli (1995), DOI 10.1214/ss/1177009939; MacKay (1992), DOI 10.1162/neco.1992.4.4.590; and Morris, White & Crowther (2019), DOI 10.1002/sim.8086. No new external literature search by coordinator for this closeout.

Under the frozen Gaussian model with constant r, one-step parameter EIG = 0.5 ln(1+U/r) is strictly increasing in latent predictive variance U; full column rank also makes noiseless target-map EIG equivalent. It is not a distinct comparator here. AL and goal-oriented BOED select disjoint sets at k=6. Exact rational calculations show BOED's integrated variance lower than expected Balanced/Higher-level and AL at each interior budget (means 1.43465422, 1.56284385, 1.57186261, 1.61470402 ppm² respectively); this is a comparison within this finite design, not general global optimality or MAE optimality. Five policies have identical order across regimes for fixed seed/order stream (each policy compared to itself); Residual Priority alone changes orders in response to outcomes. Seven of eight pre-result predictions broadly match; preserve the missed slope prediction. Under the intercept-heavy prior diag(4,1), one noiseless 20 ppm observation of true slope b gives posterior mean (16b/21,4b/21), creating a false intercept and increasing the sum of absolute errors across the three target levels from 1.5|b| to 83|b|/42. This explains a failure mechanism, not every individual trajectory. No-shift adaptation is harmful in expectation for this generator, with observed 100% deterioration at full budget, not guaranteed harm for every realization at every budget. High-noise true variance is nine times the assumed likelihood; 51.1% empirical coverage is a deliberate misspecification diagnostic. Two candidates per species cannot identify unrestricted quadratic curvature even at full budget. Do not generalize the exact unregularized interpolation-bias expression to all regularized estimates. The report's one-step Bayes-optimal language is limited to expected integrated squared-error reduction under the working model, not MAE or multi-step optimality. Minor A-1 figure reproduction command omission: apply the archived layout-only patch in a disposable plotting checkout before rendering; frozen sources/hashes remain unchanged. A-2 pooled plots require regime-specific caveats.

## Entry 098 — 2026-12-14 — Researcher-authorized archival merges and proposed next design discussion

Researcher explicitly authorized merging the reviewed private drafts and recording the findings. [PR #15](https://github.com/batuzunoglu/cears-research-data/pull/15) merged at `dcd86c9d6f3507580eac0cc96269be51083b1db9`; [PR #16](https://github.com/batuzunoglu/cears-research-data/pull/16) merged at `1f9c01f3ad8301747be824e1fa7d1ac2eccf76c3`. Verified both merged and original frozen sources/protocol unchanged by Git comparison. A transient mergeability false response for PR #16 after #15 merged resolved on refetch; no conflict edits. Canonical source base remains `b6c5838bec48dd12f8fd92ff79039792bb5b9483`. Private archive acceptance is not public disclosure; the original 15-file candidate and this seven-document supplement are staged for explicit D-031 disclosure review. Issues #13/#14 remain open until canonical integration passes checks. No new run, fit, protected access, physical work, or policy training.

Researcher and coordinator discussed whether to advance to RL now or first establish a genuinely outcome-dependent classical benchmark. Evidence: pooled BOED MAE 1.019 versus Random 1.082 and Uncertainty 1.072 ppm (small and regime-dependent gains); only Residual Priority is outcome-adaptive; sparse two-level per-species candidate roster, known-fixed noise, independent species model and no stopping limit discrimination. Proposed priorities, not a frozen design or execution authorization: (1) hierarchical Bayesian correction with cross-species sharing and learned latent common shift/noise/scale, while retaining independent-species linear baseline and guarding against negative transfer; fixed covariance pooling alone need not make ranking outcome-dependent; (2) GP or other nonlinear correction, with explicitly outcome-dependent hyperparameter/noise inference if adaptive ranking is the target, comparing simpler models before larger models; (3) richer prospective synthetic candidate grid and independent replicates, separable nonlinear, common-shift, heterogeneous and noise mechanisms, frozen train/development and held-out scenario roles, no test tuning; (4) compare goal-aligned expected MAE/error reduction, and EIG only when not mathematically redundant with uncertainty; (5) explicit stop/no-update comparator with a specified cost-error utility, matched budgets and safeguards. Stage changes one mechanism at a time or in predeclared factorial controls; do not design scenarios to make complex policies win. Prioritize an independently reviewable protocol and affordable scope, with no assumption hierarchical or GP wins. Preserve coequal six-class identity goal, protected roles, deferred Issue #48, and all classical, RL and SLM charter arms. New methodology/reward/training/prospective validation require separate researcher approval. No new decision beyond D-041 archival closeout.

## Entry 099 — 2026-12-15 — Researcher-directed public canonical integration

The researcher clarified that the completed synthetic benchmark and its reviewed records belong in the normal public project. D-031 disclosure is authorized for the reviewed 15-path continuation (frozen synthetic code, tests, protocol, methods, aggregate results and synchronized documentation), not unrestricted disclosure of the private archive. Coordinator reconstructed the original pinned patch and seven-document supplement from private PR #17, verified all eight new files match the pinned archive, and preserved prior append-only records. Private PRs #15/#16 remain merged; raw measurements and detailed private evidence remain private. No new scientific execution, training, wet lab, model selection or reward decision. The historical pending-disclosure notes remain intact; this entry records the changed authorization. Final canonical PR checks and merge verification are required before Issues #13/#14 close.
