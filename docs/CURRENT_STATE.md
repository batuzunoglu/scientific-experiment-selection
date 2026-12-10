# Current research state

Updated 2026-12-09. Navigation only. Read the complete charter and decision register before substantive research. D-034 / Entry 072 correct the previous snapshot.

## Approved objectives
- Charter, D-008/D-010/D-012: Phase 1 has two coequal initial tasks: six-class single-PFAS identity and separate known-identity concentration regression. Compare Raw/Full, Raw/Compact8, Area/Full and Area/Compact8; no universal winner established.
- Phase 2: Random, DoE, active learning and Bayesian selection under matched budgets. Phase 3 numerical RL/rewards; phase 4 prompt-only, tool-using, RL-trained SLM and hybrid agents; phase 5 prospective laboratory validation; phase 6 publication. These remain core goals.
- D-016/017/019/020: 70 provisional eligible Exp3 wells, 18 shared-solution groups, existing exclusions, 18-fold LOGO, condition-aware weighting. Do not promote chemistry verification or alter flags.

## Completed bounded studies
- Historical binary Exp3→Exp5 pilot: four representations, Random/nominal Coverage, 16 trajectories/208 checkpoints. Raw/Full BA .933333→.833333; Area/Full .900000→.600000; both Compact8 arms .5 with zero sensitivity. Exp5 historically exposed and one positive evaluator condition. No multiclass/concentration inference. [Results](MEASURED_PILOT_RESULTS.md).
- D-022/023/025: synthetic-only binary V1 with Raw/Full; 475 trajectories/6175 checkpoints, 14 all-ceiling regimes; ablation 760/9880 including earlier trajectories. TFA-first + Coverage reproduced most V1 advantage. Preserve null/adverse results. V1 is neither RL nor Bayesian EIG, and nominal Coverage is not optimized DoE. Unit costs are proxies. [Ablation](results/adaptive_ablation/). D-026 defers Issue #48.
- Stage A (D-026/030, PR #51): provisional six-class development feasible; known-identity concentration exploratory with three levels; mixture development limited, component calibration insufficient; 201 planned zeros not execution-confirmed. Matched reagent blank residuals undefined. [Feasibility](DATASET_FEASIBILITY_AUDIT.md).
- Stage B (D-032, Entry 070): completed once, 205 selected records, archived privately with errata; exact measured invocation unavailable. No matched-blank/batch-equivalence claim. Do not rerun. PR #57 literature package integrated; original and verification private, claim limits retained. PR #54 runtime preflight matched 285/285 fingerprints in tested environment, not full-grid fit reproduction.
- Exp3 coequal baselines (D-035, Entries 073–074). One approved measured run, 70 wells in 18 LOGO groups, all 144 fits complete. Area/Full led six-class balanced accuracy (0.2361) and known-identity MAE (1.778 ppm). Both Compact8 identity arms scored zero. Raw/Compact8 had the lowest concentration RMSE (3.323 ppm). Results are within-Exp3 and descriptive. [Results and figures](EXP3_COEQUAL_BASELINE_RESULTS.md)

## Scientific review and next task — Phase 1
- D-033 / Entry 071 binary preprocessing proposal is deferred, unapproved and not run. It prematurely returned to the old pilot after D-026 feasibility reassessment. Preserve historical proposal and review.
- D-036 / Entry 075 records the independent midpoint review and coordinator corrections. Historical D-035 results are archived, not accepted as reliable chemical identification or final publication figures. [Review disposition](reviews/ISSUE60_MIDPOINT_REVIEW.md). Entries 076–080 and D-037 document the exploratory runs and holdout exposure.
- [Coordinator exploratory results](COORDINATOR_EXPLORATORY_RESULTS.md): 24 reconstruction fits (historical result not reproduced), 588 Exp3 fits, 56 Exp8 configurations, 674 two-way Exp3/5 fits. Best two-way mean BA 0.4722 in broad exposed-data search; no reliable six-class transfer or new method selected.
- Next: Codex, controlled archive issue #5, bounded pairwise/matched-level discrimination and known-identity concentration transfer, using only authorized Exp3/5 individuals. No broad search, further Exp8 use, new policies or wet lab. Preserve both initial targets and all charter arms.
- Mixtures and blank-informed selection remain feasibility questions; do not repurpose protected roles. Prospective independent preparations/batches are needed for transfer claims.

## Boundaries
- Exp5 historically exposed; issue #5 permits specified retained individuals solely for exploratory diagnostic, not prospective evaluation. Exp6 external-test, Exp7 mixture-development. Exp8 exposed by Entry 077 and excluded from further work; new independent final test required. No evaluator feedback, unmeasured true spectra or surrogate-as-observed training.
- Separate researcher approval for scoped measured access/fitting, wet-lab activity, disclosure and merge. D-032 procedural approach, no new SSH signing workflow. Preserve all existing eligibility/provenance constraints.
- Each substantive task: full charter + decisions, current state, latest Issue/PR, relevant complete notebook/handoff; identify phase, target, decisions, motivation, deviations and approval. Record actual outcomes and negative results with reproducible figure/evidence artifacts in same PR. No extra infrastructure.
