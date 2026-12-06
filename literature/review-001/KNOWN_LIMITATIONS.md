# Known Limitations & Epistemic Classification — Literature Review 001

Every finding in `literature/review-001/` is separated into six epistemic categories. **Nothing in this package constitutes independent Researcher/ChatGPT acceptance or authorization for Stage B, feature engineering, model training, or novelty claims.**

## 1. Published Scientific Evidence (Primary & Secondary Sources)
- **Primary Original Research (`49` refs) vs. Secondary Reviews (`3` refs: `R10, R11, R33`):** Exact breakdown, locators, metrics, and evidence depths (`16` `full_text_oa`, `34` `abstract_only`, `2` `metadata_only_paywalled`) are recorded in [`verification/CLAIM_VERIFICATION_MATRIX.csv`](verification/CLAIM_VERIFICATION_MATRIX.csv) and [`verification/REFERENCE_VERIFICATION_REGISTER.json`](verification/REFERENCE_VERIFICATION_REGISTER.json).
- **Topic 1 (`R1–R9` primary; `R10–R11` secondary):** Optical PFAS sensor arrays report high class accuracy in small lab sets (`R1, R5–R8`), while fluorescence LODs (`R7`: 38/31 ng/L; `R2`: 41.61/25.71 nM) must not be conflated with colorimetric/UV–Vis LODs (`R10`: 1.0 / 2.8 µg/L).
- **Topic 2 (`R12–R21`):** Linear PLS/MCR-ALS/PARAFAC resolve 3–5 overlapping UV–Vis components at $N=25\text{–}52$ (`R12–R15`); CNNs offered no gain over linear UV-PLS in `R18`, whereas VGG-16 beat PLSR on water COD UV–Vis in `R19`.
- **Topic 3 (`R22–R32` primary; `R33` secondary):** Paired-standard PDS/PLSCT/EPO (`R25–R27`) transfer calibrations with $N_T \approx 10\text{–}20$; in `R32` (`PMC13582229`), `R²` down to `-37.08` occurred for **OPP and OPP-MMD** on Dataset A (equal glucose range) under M9/LB medium shift, while JDOT degraded only on Dataset B's skewed glucose distribution.
- **Topic 4 (`R34–R41`):** EMSC interferent modeling (`R34–R36`) and EPO (`R38–R39`) address background/moisture shifts; pure-water blank + turbidity compensation still yielded low UV–Vis detection in Lake Auensee (`R40`).
- **Topic 5 (`R42–R52`):** Active domain adaptation (`R42–R45`) targets large vision pools; benchmarks expose cold-start and 3-seed reversals vs. random (`R47, R48`); spectral diversity/CVQ (`R51`) and optimal DoE (`R52`) operate at small $N$ (`5–20` samples).

## 2. Agent Interpretations
- Linear latent-variable methods and diversity/DoE selection appear more stable at $N \approx 20\text{–}200$ than deep ADA; blank spectra identify additive offsets but cannot identify multiplicative sensitivity shifts or analyte–matrix binding interactions.

## 3. Research Hypotheses (Unapproved Proposals Only)
- *H1:* Hybrid blank-informed additive correction paired with minimal labeled target spikes may reduce negative transfer risk relative to unsupervised DA.
- *H2:* Diversity-anchored, shift-pessimistic query rules may outperform pure uncertainty sampling at small budgets.

## 4. Unverified Claims & Unresolved Items
- **Original Report Defects (`historical/HISTORICAL_NOTICE.md`):** `C28` (`R32` misattribution), `C02` (`R2/R7` fluorescence vs. colorimetric LOD conflation), `C46` (`R52` prior-work citation), `R38` original access-tag error, and `8` Section 10 co-author mismatches.
- **Paywalled & Abstract-Only Gaps:** `R22` and `R23` remain `metadata_only_paywalled`; `34` references remain `abstract_only` (many `R1–R9` studies omit $N$ and split details in abstracts).
- **Proceedings Ambiguity:** `R45` has an unresolved OpenReview forum-ID discrepancy (`4WM4cy42B81` vs. `vVp7q-1Rry0`).
- **External Transferability:** Applicability of `R1–R11` and `R50–R52` to project-specific PFAS UV–Vis experiments is unverified.

## 5. Negative Findings
- `0` relevant `"blank-informed"` exact-phrase hits (`C29`) and `0` RL papers in LR001 (`C47`) — **neither establishes conceptual novelty**.
- Severe negative transfer for OPP/OPP-MMD under medium shift (`R32`), cold-start and 3-seed AL reversals (`R47, R48`), UV–Vis failure in turbid lake water (`R40`), and no CNN gain over linear UV-PLS (`R18`).

## 6. Independently Verified Findings
- **None yet.** Independent verification by **Researcher** and **ChatGPT** is pending.
