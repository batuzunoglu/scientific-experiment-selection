# Current research state

Updated 2026-12-02. Compact navigation aid, not an independent approval record. The applicable Issue, decision register, and notebook entries remain authoritative.

## Current milestone
- PR #43 (merged at 179316be) completed Issue #41, D-023, multi-scenario synthetic benchmark; Notebook Entries 045–046, HANDOFF 046–048.
- Next scientific question (approved D-025): Issue #45 / Notebook Entries 049–050 compare TFA-first + Coverage, frozen source difficulty, updated LR / zero shift, and unchanged V1 on the exposed Issue #41 grid (760 trajectories, 9,880 planned checkpoints). Distinguish class priority, dynamic ranking and residual estimation. Researcher approved protocol and documentation integration; Codex implementation awaits the bounded task instruction. Fresh scenarios/seeds reserved for later evaluation.
- Researcher approved progressive context loading and source-linked decision records (D-024, Entries 047–048); no scientific method change.

## Fixed scientific context
- Ce–ARS UV–Vis PFAS; binary TFA versus other nominal PFAS for current NES benchmark. Longer-term identity/concentration tasks and RL/SLM-agent comparisons remain in the [charter](PROJECT_CHARTER.md).
- Fixed Raw/Full 176 channels, training-only StandardScaler and group-weighted L2 Logistic Regression. Preserve historical B/C/D results. V1 uses source-condition means + shared acquired target-minus-source mean residual; chooses highest negative log probability of known nominal class. See D-022 and Entries 039–042.
- Observed-only training; never use unacquired spectra, evaluator feedback or surrogate predictions as training observations. Whole preparation as unit cost; 0–12 budget. See D-023 and Entries 043–046 for exact synthetic generator, RNG, independent preparations and reporting protocol.
- Exp5 historically exposed; not pristine. Exp8 locked. No new measured-data access, wet-lab work, tuning against evaluator, or public private-data release without separate explicit approval. Preserve existing exclusions, provisional labels and grouping.

## Latest evidence
- Issue #39 toy fixture: every policy BA 1.000 at every budget; ceiling, not superiority.
- Issue #41: 19 regimes × 5 scenario seeds × 5 trajectories = 475 complete runs / 6,175 checkpoints. V1 improved mean budget-averaged BA against both comparators in 4 regimes, tied in 15 (14 all-ceiling). Strong combined shift: V1 specificity 0 at budget 1; all-policy final mean BA 0.731. V1 chose TFA 20 ppm first in all 95 scenarios. Cannot isolate adaptation from class priority; within-target-batch fresh preparation generalization only. Codex reported 160 tests passed and byte-identical exports/plots; PR #43 checks passed.
- See [results](results/multi_scenario/summary.json), [run record](EXPERIMENT_TEMPLATE.md), and Entry 046 for full evidence, not only this summary.

## Start and finish a task
Read AGENTS.md, this file, README, and the current Issue plus its relevant comments. Use [NOTEBOOK_INDEX](NOTEBOOK_INDEX.md) to read complete relevant entries, decisions and latest handoff only. Read further history if necessary to resolve provenance or conflicting decisions. No change to scientific or publication authority.

Task owner updates this compact snapshot and appends the full scientific record and handoff in the same PR when the research state changes. Keep this file concise (target under 100 lines); replace obsolete snapshot details, not archive entries. See AGENTS.md for mandatory recording and review gates.
