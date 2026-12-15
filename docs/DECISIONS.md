# Decision Register

These are **working choices**; technical specifics require explicit review.

| ID | Status | Choice | Why |
| --- | --- | --- | --- |
| D-001 | Working | Use a private GitHub repo as canonical collaboration history | Independent of assistant conversations |
| D-002 | Working | Keep plain Markdown project notes and cross-model checkpoints | Portable between AI tools |
| D-003 | Working | Begin on Ubuntu, defer Mac setup | One validated environment first |
| D-004 | Working | Establish baseline scientific evaluation before RL/SLM claims | Reduce scientific risk |
| D-005 | Proposed | Add MLflow/DVC only when needed for tracked experiments and data sizes | Avoid tooling overhead at day one |
| D-006 | Working; real inventory pending | Issue #3 Phase 1 uses an explicit-root, read-only Python inventory with JSON/Markdown outputs | Preserve raw bytes and make mapping evidence and unknowns reviewable before import |

## D-006 — 2026-10-21 inventory scope

- Authorization: researcher requested Issue #3 Phase 1 and a dedicated branch;
  explicitly prohibited raw upload, commits and pushes pending inventory approval.
- Implemented local tooling with synthetic tests; no actual dataset inventory yet.
- Filename mapping is provisional; batch/plate identities remain `UNKNOWN`.
  Missing expected batches cannot be assessed without a batch roster.
- Backup status is unconfirmed. Source-directory request is pending.
- Issue #3 reports sharing permission for Exp3–Exp8 only. Repository privacy was
  independently checked as true. Existing raw/private ignore rules remain unchanged.
- No research question, evaluation split, physical condition, reward or QC decision changed.
- Researcher approval of inventory/import/publication: **not yet given**.

## New decision template
- ID and date:
- Question / competing options:
- Evidence:
- Chosen option and why:
- Expected trade-offs / risks:
- Researcher approval:


## D-006 update — 2026-10-22 inventory review gate

User and latest Issue #3 comment authorize read-only inventory of Exp1–Exp8 in
`/home/batuhan/research/raw-experiment-results`. Eight files observed; Exp8 checksum
matches recovery reference. See `DATASET_INVENTORY.md` for full evidence. Existing
CLI/code preserved, including Exp1/Exp2 UNKNOWN mapping limitation. No scientific
identities or QC inferred. Independently documented well-to-condition mapping is
required before analysis; backup remains unconfirmed. No research question, split,
physical condition or reward changed. Import/publication approval remains pending;
no commit, push or upload performed. Stop for researcher review.

## D-007 — 2026-10-22 evidence-aware reconciliation review gate

- Authority: researcher request and Issue #3 comment 6344194970. Authorized local
  read-only comparison and reports; not curation, import, training or publication.
- Observed: all eight raw hashes match historical records; all package-manifest
  hashes/sizes match; draft/raw measurement presence agrees. Evidence and exact
  commands: [WELL_MAP_DISCREPANCIES.md](WELL_MAP_DISCREPANCIES.md).
- Preserve 11 All6_QC chemical alternatives and four QC conflicts. Additional
  missing-versus-zero differences affect 201 Exp7 analyte cells in 69 sample wells.
  Exp5 preparation references are reconstructed and original numbered workbooks
  are unavailable. No missing concentrations promoted to zero.
- Evidence precedence follows the issue checkpoint. Old ML agreement is correlated
  lineage, and a historical `Verified` string is not physical validation.
- No new scientific choice made: research question, conditions, rewards, QC actions,
  and training/test assignments unchanged. All resolved_label fields remain empty.
- Proposals pending researcher review: resolve All6 from independent preparation
  evidence; reconcile historical QC records; decide how to represent planned zeros
  separately from unknown physical composition. No approval of these proposals,
  retraining, import or publication has been inferred.

### D-007 review packaging — 2026-10-22

Researcher requested ChatGPT review before commit/push. Consolidated existing
evidence in [DATASET_RECONCILIATION_REVIEW.md](DATASET_RECONCILIATION_REVIEW.md).
No scientific decisions resolved or new approvals inferred; all prior review
gates and source-preservation requirements remain in force.

### D-007 report-level review and PR proposal — 2026-10-22

Issue #3 comment 6345498494 accepts report-level provenance/inventory review only.
It explicitly leaves chemical validation, QC conflicts, incomplete preparation
provenance, and model eligibility unresolved. Researcher requested preparation of
the existing feature branch, with status/diff/file list presented before approval.
Proposed scope is 28 code/test/report/documentation files, excluding raw workbooks.
No uncertain labels promoted to ground truth; no split changes or ML authorized.
Commit, push and PR creation await explicit researcher approval; no staging or
publication performed. No merge authorization.

### D-007 publication authorization

Researcher explicitly replied `approve` to staging/committing/pushing the proposed
28 files and creating the reviewable feature-branch PR. This authorizes publication
of inventory tooling and provisional audit evidence only; it does not validate
chemical labels, resolve conflicts, approve ML, change splits or authorize merge.

### PR #4 housekeeping response — 2026-10-22

Used the documentation-only option in review 5618857967: retain the CLI's original
Exp3–Exp8 interface, explicitly separate Exp1/Exp2 file identity from unknown well
chemistry, and document a recognition-scope follow-up requiring synthetic tests. Refreshed current
status without rewriting historical checkpoints. No scientific decisions changed;
the review's suggested future baseline is not implemented or approved here.

## D-008 — 2026-11-08 approved research roadmap

- **Researcher approval:** the researcher explicitly accepted the six-phase English roadmap in conversation and requested its recording in the project charter and decision register.
- **Scope:** (1) evidence-aware baseline supervised ML; (2) random/DoE/active-learning/Bayesian baselines; (3) numerical RL environment and reward engineering; (4) prompt-only, tool-using, RL-trained SLM and hybrid agent comparisons; (5) prospective wet-lab validation; (6) research publication and portfolio.
- **Required research arms:** numerical RL, reward evaluation, tool-using agents and RL-trained SLM agents are **core experiments to attempt and evaluate**, not conditional extensions. Their relative success is an open empirical question; report non-improvement and feasibility limitations.
- **Initial scientific milestone:** Issue #5 Phase A remains the first technical task. Six-class individual-PFAS classification using Exp3 (development), Exp5 (external evaluation) and Exp8 (locked final batch holdout) is *proposed*. Counts 72/53/18 are candidate historical records, not approved physical preparation identities. No data split, QC resolution, source file, reward formula, or training result was modified by this roadmap decision.
- **Next technical decision gates:** approve verified well inclusion/exclusion and evaluation split before fitting; freeze a leakage-safe evaluation protocol before RL reward design; implement controlled simulation/replay where necessary and prospective wet-lab testing later.
- **Methodological guardrail:** compare RL and agent variants with random, DoE, active learning and Bayesian methods at comparable experiment budgets, with data provenance, reproducibility, error analysis and separate simulated versus observed lab results.

## D-009 — 2026-11-08 repository visibility status

- **Researcher instruction:** make `batuzunoglu/scientific-experiment-selection` public for internship and job applications; researcher confirmed they are comfortable with the current research records being public.
- **Observed GitHub state:** `visibility=public` when checked on 2026-11-08. This is a status observation, not a claim that the assistant changed repository settings.
- Current tracked code includes audit evidence with well compositions and QC information, **but no original Exp1–Exp8 raw XLSX exports**. New raw imports, private lab details, or sensitive materials require a separate publication review; public Git commit history and issue discussions remain accessible.

## D-010 — 2026-11-08 two analytical tasks and honest holdout status

- **Researcher approval:** begin with **individual PFAS identity classification and concentration prediction as separate coequal ML tasks**; do not assume one preprocessing/feature pipeline preserves information for both.
- **Scientific rationale:** transformations that suppress scale/offset may also remove absolute absorbance and concentration information. Keep analysis-specific methods and metrics separate.
- **Historical exposure:** Exp3/Exp5 have already been used for preprocessing and model development in historical records. Training fresh model weights without Exp5 does not erase researcher-level selection based on prior Exp5 outcomes. Exp5 is useful as a **previously explored batch-transfer/development evaluation**, not a pristine unseen final test. Exp8 is the planned locked 10 ppm final test, **conditional on audit of historical exposure**; future prospective experiments are preferred for an additional unexposed test.
- **Open methodological choices:** Raw/full spectrum should serve as a proposed control, but the exact preprocessing × feature-extraction comparison is **not yet approved**. No baseline correction, normalization, Compact8 set, wavelength selection or model family is mandated. Prior experimental outputs are exploratory evidence, not final immutable choices.
- **No change made:** original data, QC labels, source hashes, computational model or proposed physical split were not changed by this note. Do not initiate training until well eligibility, split usage and a fair comparison protocol are reviewed.

## D-011 — 2026-11-08 durable scientific lab notebook

- **Researcher-approved process:** use [RESEARCH_LAB_NOTEBOOK.md](RESEARCH_LAB_NOTEBOOK.md) as the append-only dated reasoning/experiment journal in GitHub for all future research sessions. Capture question, hypotheses, alternatives, evidence, decision status and rationale, parameter/config provenance, actions actually executed, results or failures, limitations and next decision. Differentiate historical, observed and simulated findings.
- **Assistant/Codex workflow:** AGENTS.md requires reading/updating the notebook, with concise settled choices mirrored here and operational checkpoints in HANDOFF.md. Do not retroactively edit old entries to conceal reversals or negative results.

## D-012 — 2026-11-08 approved four-arm spectral representation comparison

- **Researcher-approved:** compare **A Raw/full spectrum, B Raw/Compact8, C Area-normalized/full spectrum, D Area-normalized/Compact8**, in both six-class PFAS identity classification and PFAS concentration regression (known-identity first). Raw remains a required no-preprocessing/no-extraction control. This supersedes the *comparison not approved* language in D-010, while D-010's leakage and physical-QC safeguards remain active.
- **Why:** preprocessing or feature extraction may suppress irrelevant batch effects but also destroy useful PFAS identity or concentration magnitude. Earlier development evidence showed mixed outcomes: Area improved some matching metrics yet did not consistently improve actual classifier results. Compare one design factor at a time using the same within-task model family and grouped evaluation procedure.
- **Exact initial transforms:** Area factor = trapezoidal integral over 380–580 nm, applied to all 176 absorbances; validate area is positive/nonzero. Compact8 follows the historical fixed definitions including Savitzky–Golay first derivative (15 points, polynomial order 2), with denominator and numerical safeguards. Do not silently substitute blank/baseline correction, PQN, SNV, L2 or a supervised-selected feature set.
- **Initial modeling families proposed and accepted for first benchmark:** regularized logistic regression for identity; Ridge for concentration conditional on known PFAS; parameters, preprocessing safety and grouped folds to be documented. No model training is yet authorized by this documentation-only decision, pending Phase A dataset evidence sign-off.
- **Evaluation:** Exp3 development; Exp5 previously exposed batch-transfer assessment, not pristine final test; Exp8 locked final holdout, pending historical exposure verification. No test-derived choices, no random splitting of technical replicates across folds. Report task-specific metrics, not one universal preprocessing winner.
- **Record of rationale:** [RESEARCH_LAB_NOTEBOOK.md Entry 005](RESEARCH_LAB_NOTEBOOK.md). Coding agents must append observed implementation choices and results rather than inventing reasons or backfilling approval.

## D-013 — 2026-11-08 pull-request notebook gate

- **Researcher request:** Ensure reasons, decisions, failed trials and actual execution results are recorded routinely without requiring repeated conversational reminders.
- **Implementation:** A standard-library Python checker and GitHub Actions pull-request workflow require an append-only dated `docs/RESEARCH_LAB_NOTEBOOK.md` entry for research-code/model/tests/config or selected methods-document edits. Synthetic tests cover the gate. Agents must update this notebook within the **same authorized PR**, without rewriting history.
- **Scope:** Documentation/infrastructure enforcement only. A notebook edit does **not** independently authorize new model fitting, raw data publication, QC relabeling or experiment execution; researcher sign-off gates remain.
- **Limitations:** The check confirms the *presence* and append-only structure of an entry, not scientific adequacy. Actions must be enabled, and protecting `main` with a required status check is necessary to prevent bypassing PR checks via direct pushes. No automatic cross-conversation reminder or background monitor is implied.
- **Notebook reference:** [Entry 006](RESEARCH_LAB_NOTEBOOK.md).

## D-014 — 2026-11-08 limited provisional Phase A continuation

- Scientific review: Issue #5 comment 6726841885; researcher explicitly requested
  continuation in the local session. Missing independent preparation evidence blocks
  physical verification, not label-independent manifest/software preparation.
- Authorized: candidate manifest with explicit provisional/reconstructed provenance,
  QC and missing values; four previously approved representations and synthetic tests.
- Not approved: physical labels, final eligibility/folds, ML fitting or evaluation,
  chemistry resolution, public artifacts, commit/push. Numerical implementation details
  and source/grouping limits remain subject to scientific review.
- Observed implementation and tests: Notebook Entry 008 and `PHASE_A_REVIEW.md`.
  Entry 007 and prior conclusions are preserved as historical records.

### D-014 update — 2026-11-08 provisional engineering acceptance

Issue #5 scientific review 6727151818 provisionally accepts the initial spectral
implementation based on source/test review and reported Exp3/5 measured-spectrum
validation. Exact proposed publication scope is in `PHASE_A_PUBLICATION_REVIEW.md`.
No public commit/push is authorized by that comment or this local scope proposal.
Physical labels, eligibility/grouping, CV and training approval remain unresolved.

## D-015 — 2026-11-08 minimal multi-agent collaboration

- **Researcher request:** Prepare Google Antigravity on Ubuntu as an optional assistant to Codex and use accepted, low-complexity best practices so multiple coding agents understand task ownership, handoffs and existing scientific safeguards.
- **Choice:** Reuse the root `AGENTS.md` (supported directly by Antigravity and Codex), the existing GitHub Issue/PR workflow, and the append-only research notebook. Add one short operational reference, `docs/AGENT_WORKFLOW.md`, rather than a custom orchestration service, duplicated `GEMINI.md`, shared mutable state file or new automation.
- **Reason/tradeoff:** Git branches/worktrees isolate writes; single-owner Issue tasks and compact handoffs preserve traceability without model-specific integration. Human review remains required; there is no automatic cross-agent synchronization or authorization.
- **Pilot:** Codex retains core implementation responsibility; Antigravity starts read-only on a bounded review/test task. No GPU or local LLM required for this change.
- **Scope and authorization:** Documentation-only workflow proposal. No training, raw-file access, new chemical approval, experimental execution, and no branch merge without researcher review. Research notebook Entry 015 records the reasoning.

## D-016 — 2026-11-08 Exp3 D6/D7 primary-analysis eligibility

- **Researcher-approved:** Exclude **physical Exp3 D6 and D7** (historical PFHxA_10 `review-retain` preparation concern) from the **primary Phase B model-development/validation pool**; preserve them in source records and use a separate, clearly labeled sensitivity comparison under the frozen primary protocol.
- **Why:** Avoid relying on questioned preparation status for the main benchmark while transparently reporting the effect of including the two uncertain wells.
- **Scope:** Do not rewrite historical QC flags, `candidate_included`, the raw files or the Phase A 72-well candidate manifest. The **provisional** primary pool is 70 of 72 Exp3 individual-PFAS candidates before other eligibility decisions. No well becomes training-authorized by this choice.
- **Still pending:** independent preparation grouping, leakage-aware grouped CV design, remaining labels/eligibility, concentration calibration protocol, and final evaluation holdout approval. Exp5 is historically exposed/reconstructed; Exp8 locked.
- **Evidence:** [Issue #5 comment 6729516343](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5#issuecomment-6729516343), [Research Lab Notebook Entry 017](RESEARCH_LAB_NOTEBOOK.md). No implementation or model training authorized.

## D-017 — 2026-11-08 Exp3 shared-solution replicate grouping

- **Researcher-confirmed:** Each set of **four Exp3 technical replicate wells** within the same PFAS × concentration condition was taken from **one prepared solution**. This is direct researcher evidence of within-condition shared preparation, not an independently verified original preparation log.
- **Approved mandatory split constraint:** keep the full `Exp3:PFAS_concentration` group **on one side only** of any future training/validation split. **No random well-level split.** The existing `technical_replicate_group` naming fits this Exp3 rule, without changing `preparation_group='UNKNOWN'` or `group_independence_verified=False`; do not generalize this to Exp5/Exp8 or claim independence between condition solutions/stocks.
- **Why:** Avoid optimistic scores from the same prepared solution contributing correlated replicate wells to training and validation. Exp3 nominally has 18 condition-level groups; approved Exp3 D6/D7 exclusion remains in place for primary evaluation, followed by frozen-protocol sensitivity analysis.
- **Limits:** This only sets the **grouping constraint**, not a complete CV scheme, training permission, chemical label verification, or independent batch performance claim.
- **Evidence:** [Notebook Entry 018](RESEARCH_LAB_NOTEBOOK.md) and [Issue #5 comment 6729570912](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5#issuecomment-6729570912).

## D-018 — 2026-11-08 balanced three-fold Grouped CV for Exp3

- **Chosen method:** three fixed **class- and concentration-balanced, shared-solution grouped CV folds** for the 18 nominal Exp3 PFAS × concentration conditions. One condition group per PFAS in each validation fold (6 groups), with two groups per concentration level; no prepared solution can appear in train and validation simultaneously.
- **Exact initial fold mapping for review:** `fold=(class_index+concentration_index)%3` using class order `TFA, PFPA, PFBA, PFHxA, PFOA, PFNA`, concentration order `5,10,20`. Store the actual 18 group→fold assignments; validate class/level coverage and group non-overlap before modeling. This achieves the intent of stratified grouped 3-fold CV without depending on a greedy splitter.
- **Why:** Standard random K-fold leaks same-solution aliquots, basic GroupKFold may omit a PFAS class from a fold, and StratifiedGroupKFold merely attempts class balancing. The experiment's regular 6×3 structure allows deterministic exact coverage.
- **Scope/limits:** D6/D7 remain excluded from the primary benchmark, leaving 70 candidate wells provisionally and two wells in their PFHxA_10 condition group. This tests held-out *condition combinations*, not new independent preparations of the same condition. The same outer folds may be used to compare the two separate tasks, but per-PFAS concentration regression has only two training concentration-group observations per fold and must be labeled exploratory. No training is authorized and labels are provisional.
- **Required before fitting:** approved eligible-well list, frozen model/hyperparameter/metric rules and group-to-fold leakage audit; separate decision for Exp5/Exp8. [Issue #5 comment](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5#issuecomment-6729701226); [Notebook Entry 019](RESEARCH_LAB_NOTEBOOK.md).

## D-019 — 2026-11-08 LOGO primary CV supersedes D-018 primary split choice

- **Researcher-approved:** Make **Leave-One-Group-Out (LOGO)** the **primary** Phase B Exp3 cross-validation protocol. This **supersedes the balanced three-fold as the primary method** from D-018, whose historical decision/rationale remains documented. D-017's same-prepared-solution grouping and D-016's Exp3 D6/D7 primary exclusion remain binding.
- **Exact outer CV goal:** 18 nominal Exp3 PFAS×concentration shared-solution groups; hold out one whole group in each of 18 folds, train on the other 17; each group is assessed once. Existing 70/72 primary-well count is **provisional** pending remaining label/eligibility review. Do not split technical replicates.
- **Why:** Enables one-by-one condition-level error diagnostics using more condition groups for each fit. Note that **three-fold also tests every group once**; the distinction is 3 versus 18 fits and six versus one held-out groups per fold.
- **Evaluation caveats:** A LOGO fold has one ground-truth class; pool out-of-fold predictions for six-class identity classification and define group-weighted aggregate scoring before modeling. Known-identity concentration regression retains only two other concentration condition groups per PFAS per fitting; results are exploratory and extrapolation-sensitive. Separation by condition does not establish independence of new physical preparations/batches.
- **Remaining restrictions:** No fitting approved; specify eligible groups/wells, models/hyperparameters, learning-within-fold guardrails, metrics and secondary analyses before training. Exp5 historically exposed; Exp8 locked. [Issue #5 comment 6729822449](https://github.com/batuzunoglu/scientific-experiment-selection/issues/5#issuecomment-6729822449), [Notebook Entry 020](RESEARCH_LAB_NOTEBOOK.md).

## D-020 — 2026-11-08 researcher approves provisional-label Exp3 pilot use, not label verification

- **Explicit scientific approval:** Researcher replied “evet onaylıyorum” to the specific proposal to use **historically claimed PFAS identities and nominal concentrations for the provisional Exp3 70-candidate-well pilot**, without representing them as independently physically verified chemistry. This approval covers the *provisional-label policy* and the initial private/local **metadata-only eligibility review**, not unqualified ground-truth certification.
- **Eligible pool remains provisional pending audit:** 72 nominal Exp3 individual-PFAS candidates, less physical D6 and D7 excluded from the primary analysis under D-016, give **up to 70 candidate wells in 18 reported shared-solution groups**. Keep D5/D8 (PFHxA_10) pending audit. Do not automatically remove other historical flagged candidates, including B4/B5/C9, or silently resolve discrepancies. Apply D-017 same-prepared-solution grouping and D-019 LOGO.
- **Data/flags:** Preserve original historical chemistry/QC/source-provenance labels; **never promote** `physical_label_verified`, `training_authorized` or `group_independence_verified` based solely on this approval. A separate documented *pilot-use authorization* must distinguish permissible experimental use from physical label verification.
- **Next bounded action:** Private/local Exp3 metadata-only candidate eligibility audit using existing Phase A candidate manifest, aggregate/non-sensitive reporting to researcher and code reviewers, fail-closed on count/claim/group/QC uncertainty. No raw spectra or Exp5/Exp8 access is needed or approved for this audit.
- **Remaining approval gates:** Review actual 70-well eligibility audit and unresolved warnings; freeze primary/secondary metrics, estimator variants, group weighting and numerical settings; obtain a **separate explicit authorization before real supervised model fitting**. Exp5 historically exposed/reconstructed and Exp8 locked.
- **Evidence:** [Issue #21 researcher-approval comment](https://github.com/batuzunoglu/scientific-experiment-selection/issues/21#issuecomment-6730714986) and [Notebook Entry 025](RESEARCH_LAB_NOTEBOOK.md).

## D-021 — 2026-11-10 Logistic Regression retained; 1-NN comparison deferred

- **Researcher direction:** Continue the next-experiment-selection research with Logistic Regression as the primary model family. Defer the proposed Compact8 condition-median 1-NN reference comparison from Issue #36 for now; do not silently execute it as the next work item. This is a priority change, not a claim that prior 1-NN research was invalid.
- **Keep prior results intact:** The merged retrospective Exp3→Exp5 pilot and its unfavorable Compact8 B/D outcomes remain fixed historical observations. Do not tune the same exposed Exp5 evaluator to improve them or rewrite results, labels, features or experimental roles.
- **Pending, explicitly NOT frozen:** Selection of A Raw/Full as the sole primary representation was suggested later but has not been approved; A/B/C/D are recorded measured comparisons, not a new model-selection decision. The next adaptive acquisition policy, reward, uncertainty/surrogate information regime and validation plan remain to be discussed and approved. No new real-data model fit, policy experiment or laboratory work is authorized by this documentation update.
- **Boundaries:** Keep Exp8 locked, acknowledge historical Exp5 exposure and the sole TFA-positive evaluator condition, retain group-aware/no-leakage and privacy rules. Update Issue #36 as deferred/superseded rather than treating its earlier implementation specification as current.
- **Evidence:** researcher follow-up on 2026-11-10 (Logistic Regression without 1-NN comparison for now); this documentation-only update. Original Issue #36 rationale remains available for historical traceability.

## D-022 — 2026-12-01 First synthetic surrogate-based NES direction approved

- Researcher approved starting with A Raw/Full (176 channels) and the existing Logistic Regression family, a no-prescreening surrogate-based selector, and a synthetic-only first benchmark. This is scoped to the first adaptive benchmark; it is not a claim that A is the universally best representation or independently validated on Exp5.
- Preserve all previous A/B/C/D results and measured-data restrictions. No actual unacquired spectrum, evaluator feedback or Exp8 access. No new real-data fit or wet-lab experiment.
- Proposed exact V1 recipe (source condition means, acquired target-minus-source residual mean, nominal-class negative log probability) is documented in Issue #39 for researcher review/explicit Codex implementation instruction. Do not treat the direction approval as blanket authorization for unrelated methodological changes or merge.

### D-022 implementation authorization — 2026-12-01

The researcher explicitly authorized Codex to implement the fixed V1 recipe and
synthetic comparison from [Issue #39's protocol comment](https://github.com/batuzunoglu/scientific-experiment-selection/issues/39#issuecomment-7334148712).
This includes committing and pushing the feature branch and opening a draft PR
for the Researcher and ChatGPT. Entry 042 records the implementation and results.
Scientific review, merging, and any later benchmark or measured-data work require
separate authorization.

## D-023 — 2026-12-01 Multi-scenario synthetic benchmark design approved

- Researcher approved the exact design in Issue #41 and Notebook Entry 043: 19 synthetic regimes (control plus six families at three severities), five paired scenario seeds 101–105, 18 source / 12 acquisition / 36 evaluator preparations (six positive), three technical wells per preparation, unit costs, budgets 0–12, fixed Raw/Full and Logistic Regression and Adaptive V1.
- Preserve original synthetic/retrospective measured results; stress magnitudes are deliberately illustrative and not measured calibration. Report all cases, including ceiling/failure cases. Use independent preparation draws for evaluation within the shared target batch. The proposed 475 trajectories and 6175 checkpoints are planned counts, not observed results.
- Researcher requires complete manuscript-ready documentation of equations, choices and rationale, exact generator parameters and seed derivation, experimental roles, software versions, commands, tests, positive and negative findings, and limitations. Keep the append-only notebook and distinguish proposal, approval, implementation and evidence.
- Bounded Codex delegation follows documentation integration. No access to measured data or Exp8, no changes to frozen policies/features/model, no RL/EIG/SLM work or merge of unreviewed implementation.

## D-024 — 2026-12-02 Progressive context loading and mandatory source provenance

Researcher approved PR #44 workflow while preserving the complete append-only scientific notebook, reproducibility records and notebook gate. Use concise current state and targeted retrieval of authoritative records. Substantive decisions must identify consulted documents/papers/internal evidence and what they support, distinguishing externally supported facts from project choices, hypotheses and results. See Entries 047–048 for rationale, local audit evidence and consulted OpenAI/Anthropic guidance. No scientific method or measured-data authorization change; no demonstrated token savings yet.

## D-025 — 2026-12-02 Mechanism-focused Adaptive V1 ablation approved

Researcher approved Issue #45 and Notebook Entry 049: TFA-first + Coverage, frozen source difficulty, updated LR / zero shift, and unchanged full V1, with existing Random (7/11/19) and Coverage controls. Compare TFA-first versus Coverage, updated LR / zero shift versus frozen difficulty, full V1 versus updated LR / zero shift, and full V1 versus TFA-first. Preserve the original comparators, exact learner and generator, unit preparation costs and budgets 0–12. Reuse the exposed 19-regime / five-seed grid for exploratory mechanism diagnosis; 760 trajectories and 9,880 checkpoints planned, not observed. Report matched paired outcomes, early/full budget means, all failures, order divergence and nominal TFA acquisition counts; verify original five trajectories against published Issue #41 results. Do not tune to results or claim independent validation or additive causal attribution. Entry 049 documents mathematical definitions, rationale and sources. Researcher approved documentation integration; bounded Codex delegation follows. No measured-data/Exp8 access or subsequent phase authorization.
### D-025 implementation and review checkpoint — 2026-12-02

The researcher delegated the bounded implementation, fixed synthetic run and draft PR to Codex. Entries 051–052 record the pre-run freeze, implementation, all paired evidence and the review gate. TFA-first + Coverage reproduced most of V1's gain over Coverage on the exposed grid. The shared shift's benefit relative to Updated LR / Zero Shift varied by regime. The Researcher and ChatGPT retain scientific review authority. This checkpoint records execution under D-025 and makes no new scientific decision.

## D-026 — 2026-12-03 Feasibility audit before further synthetic development

Researcher approved prioritizing a local feasibility audit of available Exp3–Exp7 single-analyte, mixture, blank and QC metadata (Issue #50, Entry 055), before committing to a new modeling problem. This is consistent with the original D-010/D-012 six-class and concentration goals; preserve all binary benchmarks, V1 and D-025 results. Defer Issue #48 broader synthetic proposal, retain its exact protocol and reserved seeds without execution. Audit uses only allowed local records, aggregates, explicit uncertainty and historical roles; no Exp8 access, raw spectrum QC, model fitting, new split, relabeling, policy implementation or private-data publication. The audit is not permission to train or a decision that multiclass/mixture/blank approaches are feasible. Separate scientific review and scope approval are required for raw-spectrum QC and subsequent modeling. Codex after explicit task delegation.

## D-027 — 2026-12-03 Controlled archive and multi-agent continuity

Researcher approved separate controlled data storage and preservation of independent literature work. Public code repository retains existing ignore rules; no new restricted sources committed here. Access-controlled archive holds allowed original source material, checksums and separate proposed corrections. Researcher confirmed archive sharing and backup; no independent recovery test. Restricted holdout remains locked. Antigravity literature output is to be preserved with provenance and independently reviewed before scientific use. Existing AGENTS.md multi-agent workflow applies. This operational decision does not approve metadata corrections, QC promotion, spectrum access, modeling, new experiments, Issue #48 execution, or PR merge. Entry 057 and HANDOFF 055 record status; Issue #50 remains at review.


## D-028 — 2026-12-03 Cross-repository literature traceability and agent notebook continuity

Researcher explicitly reaffirmed that all three agents (ChatGPT, Codex, Antigravity) must maintain the shared manuscript-ready research notebook and record decisions, rationale, evidence, failures and provenance. Literature Review 001 is archived in a separate private PR; non-sensitive Issue/commit links and evidence status belong in the append-only code notebook. Antigravity owns explicitly scoped literature tasks; ChatGPT reviews and records authorized scientific/operational rationale; Codex owns core implementation. Private-only tasks hand off a pending notebook entry to the next authorized code documentation owner. Read and acknowledge the same AGENTS.md at the current scoped PR head; never write concurrently or duplicate policy. This is documentation governance only, not approval of archive merge, literature claims, experimental access, Stage B, training, QC promotion, label changes, or execution of deferred Issue #48. Entry 058 and Handoff 056 record the evidence and next gate.


## D-029 — 2026-12-03 GitHub-first task delegation

Researcher approved extending D-024 progressive context loading: coordinator records a scoped task brief in the assigned GitHub Issue or linked versioned document, then provides a short launch instruction with Issue/PR/branch reference. All agents read current canonical rules, relevant Issue comments and targeted authoritative records; avoid repeating long prompts and routinely loading complete historical archives. Expand context where evidence/conflicts require it. Preserve complete append-only scientific reasoning, provenance, decisions, negative outcomes and all approval/data boundaries. No claim of measured token savings, no new scientific or merge authority. Entry 059 / Handoff 057; Issue #50 scoped task brief.


## D-030 — 2026-12-05 Stage A acceptance and merge authorization

Researcher accepts the bounded Stage A metadata audit and follow-up with the limitations in Entries 056, 060–062 and ChatGPT review 6200948884, and authorizes merging PR #51 after successful checks. Plan-supported missing zeros are not execution-confirmed labels; QC roles, unresolved All6 claims and absent verified blank matching remain unchanged. The proposed 205-record Stage B scope and descriptive protocol are not authorization to access spectra. Open a separate Codex task for a synthetic-tested execution/authorization boundary and a separate Antigravity task for primary-source literature verification in the private archive. Private PR #1 remains unmerged. Preserve original records, protected evaluation roles, Exp8 lock and deferred Issue #48. No training, raw access, experiments, simulation, label/role/split changes or Stage B execution approved. Entry 062 / Handoff 060.

## D-031 — 2026-12-06 Proposed canonical repository governance for shareable research

The Researcher requested one canonical public repository for shareable
research work by both agents and delegated this proposal under
[Issue #56](https://github.com/batuzunoglu/scientific-experiment-selection/issues/56).
Keep public-safe literature packages under `literature/`, with distinct
paths for each review, alongside the existing software and research
documentation. Prepare each package on a scoped branch and use one
documentation/integration draft PR after disclosure review and explicit
publication approval. Keep restricted data, original archival
provenance, any unredacted historical report and other sensitive material
in the private archive. Public records link only non-sensitive
provenance and retain the distinctions between historical, corrected,
reviewed and unresolved evidence. Keeping public-safe literature in a
separate public repository would split manuscript traceability. Publishing
the complete private archive would exceed the disclosure boundary.

D-028–030 still apply. Codex is the single public notebook writer for
Issue #56. Antigravity prepares only the literature package in an
isolated worktree and hands it off for disclosure review without editing
the shared records. ChatGPT and the Researcher review the public-safe
artifact and decide separately on scientific claims, publication and
any merge. This is a proposed governance record. It grants no approval
for private archive merger, literature disclosure or accepted claims,
Stage B access, changes to roles or labels, modeling or Exp8 access.
[Entry 068](RESEARCH_LAB_NOTEBOOK.md#entry-068--2026-12-06--stage-b-software-acceptance-and-issue-56-continuity)
records evidence and the review gate.

### D-031 approval and integration checkpoint — 2026-12-06

The Researcher approved public integration subject to the scoped disclosure
corrections in the [Issue #56 integration brief](https://github.com/batuzunoglu/scientific-experiment-selection/issues/56#issuecomment-7467077072).
Adopt the unified-repository workflow above for shareable materials and
retain the controlled private archive. Codex owns this combined draft and
remains its single notebook writer. This approval covers the corrected
literature package and accompanying documentation for draft review.
Independent claim acceptance, private archive merger, Stage B access and
execution, and public PR merge remain separate decisions. Entry 069 and
Handoff 067 record the exact staging scope, transformations and evidence.

## D-032 — 2026-12-07 Issue #58 bounded procedural authorization for the completed Stage B run

The Researcher approved the exact regenerated Stage B candidate and
the explicit four-workbook access model. The archived Stage A copy
was unavailable for a historical byte comparison. Authorization covered
reading and hashing the complete approved workbook byte streams and
traversing their structural XML, with numeric decoding limited to the
wavelength column and the approved selected well cells. The four review
flags, full and include-only reporting, frozen descriptive QC, and
aggregate-only figures were preserved. Exp6 and Exp8 remained outside
access, and the fixed Exp5 evaluator and separate All6 QC group remained
excluded from numeric decoding. [Scientific and access approval](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7468863255)

The Researcher subsequently replaced the signing prerequisite for
this run with explicit recorded approval and a trusted procedural
caller. The caller retained exact manifest/provenance byte digests,
path confinement, no-symlink descriptor-relative reads, workbook
checksums, structure/header/grid checks and selected-cell decoding.
The original signed path remains default-deny. Procedural approval
depends on the trusted caller and recorded scope, with no issuer
authentication or OS sandbox guarantee. Antigravity was the sole
execution owner and used the separately authorized exact-file retrieval
for one bounded run. This approval was used for that run. Scientifically
reviewed use, public disclosure, and later access or fitting require
their own decisions. [Procedural revision](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7470665917) ·
[Scoped retrieval](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7470862511) ·
[Private archival acceptance](https://github.com/batuzunoglu/scientific-experiment-selection/issues/58#issuecomment-7470991240)

## D-033 — 2026-12-07 Proposed Exp3 source-only binary representation comparison

For Researcher and ChatGPT review, compare the fixed condition-weighted
Raw/Full binary TFA Logistic Regression with two predefined Full-spectrum
alternatives under the existing shared-solution Exp3 LOGO split.
The [proposal](EXP3_SOURCE_ONLY_PREPROCESSING_PROPOSAL.md) freezes the
candidate arms, pooled condition-weighted scoring, eligibility and
failure rules before any score is seen. Keep historical labels and
roles, protected evaluators, and the approved D-008 roadmap. Review
the exact private Exp3 manifest, access purpose, estimator protocol and
fit authority before implementation or a measured run. Prospective
independent preparations and any later adaptive selection each require
separate approval. This is a proposed protocol, with no selected
preprocessing, fitting or laboratory authorization.

## D-034 — 2026-12-08 Research continuity correction

The Researcher requested necessary prevention of the documented coordinator scope
error and immediate return to science. Refine D-024/D-029 through AGENTS.md rule 1:
all agents including ChatGPT read the complete charter and decision register
before substantive research, current state, latest Issue/PR and relevant complete
notebook records. Identify phase, target, controlling decisions, motivation and
deviations before delegation/review. Retain targeted reads of long archives,
existing CI and append-only records; no new infrastructure or guarantee of
compliance. D-008/D-010/D-012 coequal identity and concentration goals remain
controlling; D-026/Entry 055 feasibility-first rationale remains. D-033/Entry 071
is a historical unexecuted, unapproved proposal, deferred from the next task.
Resume the original individual-PFAS baseline using existing grouping/LOGO and
four representations; exact protocol and measured access/fit await one scoped
researcher decision. No new execution, disclosure, protected-role change or merge
authorized by this correction. [Audit review](https://github.com/batuzunoglu/scientific-experiment-selection/pull/59#pullrequestreview-6233402673).

## D-035 — 2026-12-08 Approved Exp3 coequal measured baseline

The Researcher explicitly approved the exact Issue #21 protocol in the
launch, including one scoped measured run and public-safe aggregate
reporting in draft PR #59. This is charter Phase 1 under D-008/D-010/D-012,
with six-class identity classification and separate known-identity
concentration regression. D-034 leaves the unexecuted D-033 proposal
deferred. The Phase A eligibility roster and Stage B registration must
agree exactly for the 70 Exp3 primary wells in 18 shared-solution groups.
D-016/D-017/D-019/D-020 exclusions, labels, roles and provenance flags
stand. Access covers only the one registered Exp3 workbook and its
selected numeric data. Exp4–Exp8 and evaluators stay outside this run.

Use the four unchanged A/B/C/D representations, 18 deterministic LOGO
folds per arm/task, condition-equal fitting and fold-local weighted
scaling. Use fixed multinomial Logistic Regression for identity and
separate known-analyte Ridge with two training concentrations and a
training-mean reference for concentration. Keep all outcomes and
failures. The protocol grants no tuning, new transformations, public
release of private artifacts, prospective validation, preprocessing
selection or merge. [Approved protocol](https://github.com/batuzunoglu/scientific-experiment-selection/issues/21#issuecomment-7533705431)

Execution checkpoint (2026-12-08). The single approved execution
completed 72 identity fits and 72 known-identity concentration fits
with all 18 groups scored in each arm/task. Entry 074 records the
outcomes and limitations. Researcher and ChatGPT review the
[aggregate results](EXP3_COEQUAL_BASELINE_RESULTS.md) in draft PR #59.

## D-036 — 2026-12-09 canonical archival integration of midpoint review

Researcher explicitly directs integration and merge of the agent research records into the canonical project, with dated append-only notebook, methodology, evidence, negative findings and decision rationale. The controlled archive remains for raw/sensitive evidence, not a substitute for the shared notebook. D-028/D-031/AGENTS.md apply. Entry 075 records Issue #60, both reviewers, discrepancies and the retained original private review (private PR #7). Integration is acceptance of the historical record, not of Antigravity's pivot verdict, specific thresholds, causal explanations, final graphics or a new scientific protocol. D-035 results, code and original figures remain frozen; reporting caveats appended. D-008/D-010/D-012 and D-034 remain controlling.

## D-037 — 2026-12-09 — Exploratory results, Exp8 exposure and bounded Phase 1 resumption

Entries 076–080 record researcher-requested exploratory studies, their limitations and canonical integration. D-010's planned Exp8 pristine holdout is no longer possible: explicit exploratory evaluation in Entry 077 exposed its outcomes. Historical records remain unchanged; keep Exp8 out of future method development and do not report it as untouched final validation. New prospective independent preparations/batches required. Exp5 was already historically exposed; the scoped next retrospective diagnostic may use its historically retained individual groups as explicitly specified in controlled archive issue #5, not as a prospective evaluator role change. Researcher asked to stop broad model searches and continue with pairwise/matched-level identity and separate known-identity concentration transfer. No assay pivot or learner/reward selection. D-008/D-010/D-012 remain governing. At the researcher's express request, merge public-safe aggregate documentation into canonical main and keep original restricted evidence in controlled archive. Scientific acceptance and archival integration are distinct. No further training, holdout use, simulations or wet-lab action by this documentation commit.

## D-038 — 2026-12-10 — Issue #5 archival closeout and mandatory canonical continuity

D-037's scoped retrospective diagnostic completed and was reviewed; private PR #8 merged at 813ea1673298428c613eef3d73d012eb2ff04300. Entries 081–082 preserve the protocol, conditional results, adverse evidence, incidental Exp8 metadata deviation, coordinator arithmetic review and its limitations. The Researcher explicitly requests continuous updates to the canonical records, not only the private archive. Every substantive operation (including analysis, review, failure, decision and private-only research) must end with a dated canonical notebook append, current handoff and synchronized current-state/index, decision and run records as applicable in the authorized PR; when no run or changed decision occurred, explicitly record that fact rather than inventing one. Do not consider a cross-repository task closed before the approved public-safe continuation is integrated. Preserve prior entries and keep restricted source evidence privately linked under D-031. This reinforces AGENTS.md, D-013/D-028/D-031/D-036/D-037; no new workflow infrastructure or change to scientific scope.

The proposed prospective reference-standard acquisition feasibility test is not approved for execution. Phase 1 coequal targets and all charter comparisons remain. Exp8 remains excluded; Exp6 external-test and Exp7 mixture-development roles unchanged. No assay pivot, learner selection, evaluator feedback, new fit or laboratory authorization. [Private evidence](https://github.com/batuzunoglu/cears-research-data/tree/813ea1673298428c613eef3d73d012eb2ff04300/phase1/issue-5-batch-transfer-2026-12-10) · [Coordinator review](https://github.com/batuzunoglu/cears-research-data/pull/8#issuecomment-7609845771).

## D-039 — 2026-12-12 — Scoped one-reference retrospective replay (approval record for review)

The [Researcher's active assignment](https://github.com/batuzunoglu/cears-research-data/issues/9#issuecomment-7665372267) approves one saved-output replay and its private and public-safe canonical draft PRs. Entries 083–085 retain the prospective proposal, its deferral and the frozen retrospective protocol. Known-identity Exp3→Exp5 Ratio OLS predictions and the historical disjoint Exp5 roles remain fixed. Compare no update and one species-local residual correction, using exact uniform and species-balanced higher-available-level weights with the same six evaluator groups. Exp5 remains historically exposed, and Exp8 remains excluded. Preserve coequal identity and calibration goals and all charter arms. Further replay, new fitting, new data access, physical execution, prospective validation, policy training and merge require separate approval.

Execution checkpoint (2026-12-12). The single authorized replay completed after the pre-run freeze. Entry 086 records qualitative results, limits and the [pinned private package](https://github.com/batuzunoglu/cears-research-data/tree/26db7645b3c48efd2d8a1e941464db01f68f7763/phase1/issue-9-reference-replay-2026-12-12). No additional methodological decision, fitting or physical run. The prospective plate remains deferred. Both drafts go to the Researcher and ChatGPT for review.

Publication recovery (2026-12-12). Entry 087 records the researcher's instruction to continue the public-safe draft through local Git and the GitHub CLI after the connector denial. No new scientific decision or execution approval.

Review and archival integration (2026-12-12). Researcher explicitly authorizes both reviewed PR merges. Entry 089 records the independent saved-output arithmetic review, unchanged frozen implementation, limitations and private merge `ee52c67d61397a38b48656a9ac4f72a7e3c1abe7`. Canonical integration requires successful checks on the updated head before Issue #9 closure. Archival acceptance only; no new methodology, execution or disclosure of restricted results authorized.

## D-040 — 2026-12-12 — Scoped sequential replay approval record for review

The [Researcher's Issue #11 assignment](https://github.com/batuzunoglu/cears-research-data/issues/11#issuecomment-7665974603) approves one Phase 2 exploratory replay on the pinned known-identity Exp3→Exp5 Ratio OLS predictions and the original disjoint roles, with archived Issue #9 checks. For each species, apply the mean of acquired nominal-minus-predicted offsets to the frozen source prediction. Enumerate all reachable subsets over budgets 0–12 under uniform, balanced coverage, higher-level coverage and residual-priority after the first six acquisitions. Freeze methods before scoring and compare the prespecified primary and secondary windows, including the late residual-priority versus balanced contrast. Entries 090–091 record alternatives and the protocol. Exp5 exposure, Exp8 exclusion, coequal objectives and charter comparison arms remain binding. This record authorizes no new fit, wet lab, training, independent validation claim or merge.

Execution checkpoint (2026-12-12). One approved saved-output replay completed. Entry 092 summarizes the observed comparisons, adverse outcomes and archive verification. The Results PR retains all policies and no follow-up method was selected. The CSV header repair affected export packaging only. No additional replay, scientific decision, fit or physical experiment. [Pinned private evidence](https://github.com/batuzunoglu/cears-research-data/tree/391b764cf8536d35145eeb5ac81ba6f38d4fb560/phase2/issue-11-sequential-replay-2026-12-12).

Review and archival integration (2026-12-12). Researcher authorized merging the reviewed Issue #11 drafts. Entry 093 records independent arithmetic/transition review, the header-only source correction, limitations and private merge `d891701519075b83c3cda111ad42ceee585032fb`. Canonical integration requires successful updated-head checks before Issue #11 closure. Archival acceptance is not a new method decision, independent validation or simulator execution approval.

## D-041 — 2026-12-14 — Scoped synthetic calibration benchmark approval record for review

[Issue #13](https://github.com/batuzunoglu/cears-research-data/issues/13) authorizes one Phase 2 synthetic known-identity concentration experiment-selection benchmark once protocol, tests and seeds are frozen. Compare six policies on the same species-local Bayesian linear residual learner, with 12 generated candidates, 36 disjoint generated evaluator preparations, eight illustrative regimes and 20 paired scenario seeds. Source-only is the budget-zero control. The primary outcome is mean MAE at budgets 1–11 with complete within-seed pairing. Preserve null and adverse results; both variance acquisitions use geometry and the residual-priority arm uses acquired outcomes. [Method record](SYNTHETIC_CALIBRATION_BENCHMARK.md) · [Entry 094](RESEARCH_LAB_NOTEBOOK.md#entry-094--2026-12-14--approved-synthetic-calibration-benchmark-assignment).

This proposed register entry records the approved bounded assignment for scientific review. It makes no decision about method adoption, physical calibration, policy training, prospective evaluation or public disclosure. Prior records, the deferred Issue #48 and protected roles remain in force.

Execution checkpoint (2026-12-14). The scoped run completed once after freeze. Entry 096 records the simulated results, adverse cases, interval undercoverage, verification and draft gate. No changed method or further execution decision. No policy adoption or publish/merge authority. [Pinned evidence](https://github.com/batuzunoglu/cears-research-data/tree/2795cb08d871bb8411d339f638a70823f3efb708/phase2/issue-13-synthetic-calibration).

Review and private archival integration (2026-12-14). Entries 097–098 document independent Issue #14 review, coordinator qualifications and researcher-authorized merges of PR #15 (`dcd86c9`) and #16 (`1f9c01f`). No change to the frozen D-041 protocol, no new decision ID, no new experiment or method adoption. Canonical integration remains subject to explicit D-031 disclosure approval and successful checks. Proposed hierarchical/nonlinear/outcome-dependent benchmark and stopping comparisons are for future researcher review only.

Canonical disclosure clarification (2026-12-15). Researcher directed public integration of the reviewed synthetic code and public-safe records (Entry 099). D-041 scientific protocol unchanged; no new execution, model selection, or unrestricted private disclosure. Final checks and merge verification before issue closure.
