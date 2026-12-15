# Research record navigation

The full [Research Lab Notebook](RESEARCH_LAB_NOTEBOOK.md) remains the append-only source of truth. This navigation guide is intentionally short and is not a replacement for exact methods, approvals or findings.

## Topic map (through Entry 099)
| Topic | Notebook entries | Decision / other source |
| --- | --- | --- |
| Research goals, two analytical tasks, raw controls, documentation rules | 001–006 | D-008, D-010–013; PROJECT_CHARTER.md |
| Phase A, label evidence, preprocessing and publication | 007–014 | D-006–007, D-012, D-014 |
| Agent collaboration and Phase B risk review | 015–016 | D-015; AGENT_WORKFLOW.md |
| Exp3 exclusions, replicate grouping, grouped CV / LOGO and eligibility | 017–027 | D-016–020; PHASE_B_LOGO_PLAN.md |
| Notebook CI gate | 028–029 | D-013; scripts/check_research_notebook.py |
| Synthetic selection MVP and Logistic Regression | 030–031 | SELECTION_MVP.md; SYNTHETIC_LOGISTIC_NES.md |
| Raw-label consistency and private label master | 032–033 | RAW_LABEL_JOIN_AUDIT.md; EXPERIMENT_LABEL_MASTER_REGISTER.md |
| Measured Exp3→Exp5 pilot, limitations, reporting | 034–037 | MEASURED_PILOT_RESULTS.md; MEASURED_PILOT_FIGURE_NOTES.md |
| LR retained; deferred Compact8/1-NN | 038 | D-021; Issue #36 |
| Adaptive V1 design and full mathematics | 039–041 | D-022; Issue #39 |
| V1 implementation, original synthetic ceiling | 042 | PR #40; results/adaptive-v1-synthetic.json |
| Multi-scenario generator, approval, pre-fit freeze and results | 043–046 | D-023; Issue #41; PR #43 |
| Context-loading workflow and source provenance | 047–048 | D-024; AGENTS.md; AGENT_WORKFLOW.md |
| Mechanism-focused ablation design and approval | 049–050 | D-025; Issue #45; Entries 041, 045–046 |
| Mechanism ablation freeze, implementation, results and integration | 051–053 | D-025; Issue #45; PR #47; results/adaptive_ablation/ |
| Broader synthetic benchmark and reserved evaluation proposal (deferred) | 054 | Issue #48; Entries 045–046, 051–053 |
| Feasibility-first reassessment and audit direction | 055 | D-026; Issue #50; D-010, D-012, D-022 |
| Exp3–Exp7 Stage A metadata findings and proposed spectral QC | 056 | D-026; Issue #50; DATASET_FEASIBILITY_AUDIT.md; HANDOFF 054 |
| Controlled archive, literature-task handoff and evidence review | 057 | Issue #52; PR #51; HANDOFF 055 |
| Literature Review 001 archive linkage and cross-agent notebook governance | 058 | D-028; Issue #52; HANDOFF 056 |
| GitHub-first task delegation and progressive context loading | 059 | D-024/D-029; Issue #50; HANDOFF 057 |
| Stage A follow-up, Exp7 reconciliation, QC eligibility and frozen access proposal | 060 | Issue #50; PR #51 review; DATASET_FEASIBILITY_AUDIT.md; HANDOFF 058 |
| Stage A public-safe integration for scientific review | 061 | Issue #50 comment 7432941707; draft PR #51; HANDOFF 059 |

| Stage A scientific acceptance and merge authorization | 062 | D-030; PR #51; HANDOFF 060 |
| Synthetic-only Stage B QC guard and diagnostics preparation | 063 | Issue #53; D-030; STAGE_B_QC_GUARD.md; HANDOFF 061 |
| Stage B guard public-safe integration for review | 064 | Issue #53 comment 7450914330; STAGE_B_QC_GUARD.md; HANDOFF 062 |
| Ablation exact-reproduction investigation at review | 065 | Issue #55; ABLATION_REPRODUCIBILITY_INVESTIGATION.md; HANDOFF 063 |
| Exact-reproduction runtime assessment and bounded hosted integration | 066 | Issue #55; ABLATION_RUNTIME_ASSESSMENT.md; HANDOFF 064 |
| Bounded hosted compatibility verification, preserved Issue #55 record | 067 | Run 47607809173 attempt 1; ABLATION_RUNTIME_ASSESSMENT.md; HANDOFF 065 |
| Stage B software acceptance and proposed canonical repository governance | 068 | Issue #56; D-031 (proposed); HANDOFF 066 |
| Public literature integration and canonical repository workflow | 069 | Issue #56; D-031 approval checkpoint; literature/INDEX.md; HANDOFF 067 |
| Stage B preparation, procedural authorization, private archival completion | 070 | Issue #58; D-032; HANDOFF 068 |
| Exp3 source-only binary representation proposal (deferred, not run) | 071 | Issue #58; D-033; EXP3_SOURCE_ONLY_PREPROCESSING_PROPOSAL.md; HANDOFF 068 |
| Scientific continuity correction and return to coequal baseline tasks | 072 | D-034; PR #59 review 6233402673; HANDOFF 069 |
| Exp3 coequal protocol approval, eligibility verification and pre-fit freeze | 073 | Issue #21 comment 7533705431; D-035; freeze `8eb0303` |
| Observed Exp3 coequal baselines at draft review | 074 | Issue #21; PR #59; EXP3_COEQUAL_BASELINE_RESULTS.md; HANDOFF 070 |

| Midpoint independent reviews, errors, scientific disagreement and archive integration | 075 | D-036; Issue #60; reviews/ISSUE60_MIDPOINT_REVIEW.md; HANDOFF 071 |

| Historical PLS-DA reconstruction and Exp3 search | 076 | COORDINATOR_EXPLORATORY_RESULTS.md |
| Exp8 exploratory evaluation and exposure correction | 077 | D-037; exp8_aggregate.csv |
| Bidirectional feature screen | 078 | COORDINATOR_EXPLORATORY_RESULTS.md; results/coordinator-exploratory-2026-12-09/ |
| Scientific reassessment, resumption and canonical integration | 079–080 | D-037; HANDOFF 072; controlled archive issue #5 |
| Bounded matched-level identity and known-identity transfer diagnostic, private merge and canonical closeout | 081–082 | D-038; HANDOFF 073; [private PR #8](https://github.com/batuzunoglu/cears-research-data/pull/8) |
| Prospective reference-standard proposal and existing-data-first correction | 083–084 | [Private Issue #9](https://github.com/batuzunoglu/cears-research-data/issues/9) |
| Approved one-reference replay freeze, observed outcomes and canonical draft review | 085–086 | D-039; HANDOFF 074; [private PR #10](https://github.com/batuzunoglu/cears-research-data/pull/10) |
| Canonical draft publication recovery and description disclosure check | 087–088 | D-039; HANDOFF 075 |
| Coordinator numerical review and authorized archival integration | 089 | D-039; HANDOFF 076; PR #63 and private PR #10 |
| Sequential replay proposal and approved protocol freeze | 090–091 | D-040; [private Issue #11](https://github.com/batuzunoglu/cears-research-data/issues/11) |
| Observed sequential replay, CSV header correction and draft review | 092 | D-040; HANDOFF 077; [private PR #12](https://github.com/batuzunoglu/cears-research-data/pull/12) |
| Coordinator subset/transition review and authorized archival integration | 093 | D-040; HANDOFF 078; PR #64 and private PR #12 |
| Synthetic known-identity calibration benchmark, pre-result freeze and draft execution | 094–096 | Proposed D-041; HANDOFF 079; [methods](SYNTHETIC_CALIBRATION_BENCHMARK.md); [private Issue #13](https://github.com/batuzunoglu/cears-research-data/issues/13) |
| Independent methods review, private archive integration and proposed next design discussion | 097–098 | D-041; HANDOFF 080; [private PR #16](https://github.com/batuzunoglu/cears-research-data/pull/16); [private PR #15](https://github.com/batuzunoglu/cears-research-data/pull/15) |
| Public canonical integration authorization | 099 | D-031; D-041; HANDOFF 081 |

The topic map need not duplicate every later entry. Use the live heading index below to locate newer entries, including any correction or superseding decision. Task owners may add a compact topic row when a new research milestone begins.

## Live index and bounded reads (run from repository root)

List headings only, not full archives:
```bash
rg -n '^## Entry [0-9]+ ' docs/RESEARCH_LAB_NOTEBOOK.md
rg -n '^## D-[0-9]+|^### D-[0-9]+' docs/DECISIONS.md
rg -n '^## Checkpoint ' docs/HANDOFF.md
```

Read one complete relevant notebook entry (example 041); stop at the next entry heading:
```bash
awk '/^## Entry / {if (show) exit; show=($0 ~ /^## Entry 041 /)} show' docs/RESEARCH_LAB_NOTEBOOK.md
```

Read a decision section, including its subordinate headings (example D-023; inspect heading index for related amendments/supersession):
```bash
awk '/^## D-/ {show=($0 ~ /^## D-023([[:space:]]|$)/)} show' docs/DECISIONS.md
```

Read only the most recent handoff section:
```bash
awk '/^## Checkpoint / {buf=""; found=1} found {buf=buf $0 ORS} END {printf "%s",buf}' docs/HANDOFF.md
```

If a specific ID has multiple matching decision headings, read all matches and any later superseding decisions. Use `rg -n` on relevant terms or exact line ranges as needed; do not assume this navigation summary contains all constraints. Reading on disk is not the same as injecting the complete output into model context. Prefer limited outputs and fetch subsequent ranges if a relevant section is truncated. A full archive read is reserved for a task that genuinely needs it (e.g. manuscript reconstruction or an audit).

## Records to update, not discard
Keep notebook entries, decisions, run records and handoffs intact. Every substantive scientific task must append complete, dated, manuscript-ready documentation; scope and evidence should be traceable to the Issue, exact commands, results and PR. Synchronize CURRENT_STATE.md, HANDOFF.md, this index and relevant decision/run records at each substantive operation's closeout; record no-change/no-run status when appropriate (D-038). No new permission or scientific decision is granted by this guide.
