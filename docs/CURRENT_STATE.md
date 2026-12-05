# Current research state

Updated 2026-12-05. Compact navigation aid, not an independent approval record. The applicable Issue, decision register, and notebook entries remain authoritative.

## Current milestone
- PR #43 (merged at 179316be) completed Issue #41, D-023, multi-scenario synthetic benchmark; Notebook Entries 045–046, HANDOFF 046–048.
- Issue #45 / D-025 ablation integrated in PR #47 (770dd123). Issue #48 / Entry 054 broader synthetic proposal remains deferred. Issue #50 Stage A accepted with limitations by researcher (D-030 / Entry 062 / Handoff 060); PR #51 merge authorized subject to successful checks. [Aggregate feasibility report](DATASET_FEASIBILITY_AUDIT.md). Stage B remains an unexecuted proposal; next separate tasks are synthetic-only execution-boundary preparation and private literature verification. Exp8 remains locked.
- Researcher approved progressive context loading and GitHub-first task delegation (D-024/D-029). The researcher authorized integration of the public-safe Stage A follow-up into draft PR #51 for ChatGPT and Researcher review (Entries 060–061, Handoff 058–059). Stage B remains a separate decision. [Integration brief](https://github.com/batuzunoglu/scientific-experiment-selection/issues/50#issuecomment-7432941707)

## Fixed scientific context
- Ce–ARS UV–Vis PFAS; binary TFA versus other nominal PFAS for current NES benchmark. Longer-term identity/concentration tasks and RL/SLM-agent comparisons remain in the [charter](PROJECT_CHARTER.md).
- Fixed Raw/Full 176 channels, training-only StandardScaler and group-weighted L2 Logistic Regression. Preserve historical B/C/D results. V1 uses source-condition means + shared acquired target-minus-source mean residual; chooses highest negative log probability of known nominal class. See D-022 and Entries 039–042.
- Observed-only training; never use unacquired spectra, evaluator feedback or surrogate predictions as training observations. Whole preparation as unit cost; 0–12 budget. See D-023 and Entries 043–046 for exact synthetic generator, RNG, independent preparations and reporting protocol.
- Exp5 historically exposed; not pristine. Exp8 locked. No new measured-data access, wet-lab work, tuning against evaluator, or public private-data release without separate explicit approval. Preserve existing exclusions, provisional labels and grouping.

## Continuity checkpoint
- Entries 057–058 / HANDOFF 055–056: controlled archive established (Issue #52); Antigravity literature review archived in private PR #1 at `cef9122f` (open/unmerged), [non-sensitive completion handoff](https://github.com/batuzunoglu/scientific-experiment-selection/issues/52#issuecomment-7400795119). Bibliographic defects disclosed; primary-source verification pending. D-028 reinforces shared notebook and cross-repository literature traceability.

## Latest evidence
- Stage A follow-up matched all 72 historical Exp7 mixture positions and 231 recorded component positives to the original plan. The 201 missing component fields correspond to planned zeros with execution unconfirmed. The 32 single-PFAS and 11 All6 QC records retain their roles. Frozen private Stage B proposal remains 205 records, with no currently supported matched reagent-blank contrast. [Follow-up findings and QC proposal](DATASET_FEASIBILITY_AUDIT.md#stage-a-follow-up--exp7-and-qc-metadata)
- Stage A reconciled 480 Exp3–Exp7 locations, with 396 recorded present. Exp3 has provisional six-class coverage. Exp5 has one historically exposed evaluator group per class. Concentration regression remains exploratory, and mixture analysis is limited by preparation provenance and unresolved compositions, including 201 missing Exp7 component fields. All five plates have nominal reagent blanks, with lot/timing matching unverified. Exp6 external-test and Exp7 mixture-development roles remain in force. Spectrum QC and modeling require separate decisions. [Stage A findings and QC proposal](DATASET_FEASIBILITY_AUDIT.md)
- Issue #39 toy fixture: every policy BA 1.000 at every budget; ceiling, not superiority.
- Issue #41: 19 regimes × 5 scenario seeds × 5 trajectories = 475 complete runs / 6,175 checkpoints. V1 improved mean budget-averaged BA against both comparators in 4 regimes, tied in 15 (14 all-ceiling). Strong combined shift: V1 specificity 0 at budget 1; all-policy final mean BA 0.731. V1 chose TFA 20 ppm first in all 95 scenarios. Cannot isolate adaptation from class priority; within-target-batch fresh preparation generalization only. Codex reported 160 tests passed and byte-identical exports/plots; PR #43 checks passed.
- Issue #45 completed 760 synthetic trajectories and 9,880 checkpoints. All 475 original trajectories exactly reproduced. TFA-first recovered most of V1’s BA advantage over Coverage. V1 had an early benefit over Updated LR / Zero Shift under strong analyte-dependent stress and a deficit under strong combined stress. This grid is exposed development evidence. [Ablation exports](results/adaptive_ablation/) · [Run record](EXPERIMENT_TEMPLATE.md#run-record--adaptive-v1-ablation-issue-45-2026-12-02)

## Start and finish a task
Read AGENTS.md, this file, README, and the current Issue plus its relevant comments. Use [NOTEBOOK_INDEX](NOTEBOOK_INDEX.md) to read complete relevant entries, decisions and latest handoff only. Read further history if necessary to resolve provenance or conflicting decisions. No change to scientific or publication authority.

Task owner updates this compact snapshot and appends the full scientific record and handoff in the same PR when the research state changes. Keep this file concise (target under 100 lines); replace obsolete snapshot details, not archive entries. See AGENTS.md for mandatory recording and review gates.
