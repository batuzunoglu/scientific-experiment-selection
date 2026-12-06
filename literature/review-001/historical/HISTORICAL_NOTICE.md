# Historical & Superseded Notice — `literature_review_001.md`

- **File:** `literature_review_001.md` (`SHA-256: 28cf7fbf92f2a7c3ee8e71e4d06e6a2de4f7596c642f7299401eff05f8a32f40`)
- **Status:** **HISTORICAL / SUPERSEDED** (preserved byte-for-byte for archival auditability. Consult the separate errata and evidence limits before relying on a claim).

The defects below come from Antigravity's audit. The structural and disclosure review did not independently establish each scientific claim.

## Summary of Known Defects in the Immutable Original

1. **Two Primary-Source Claim Mismatches (`../verification/CLAIM_VERIFICATION_MATRIX.md`):**
   - **`C28` (`R32` / `PMC13582229`):** The original report attributed `R² = -37.08` to unsupervised domain adaptation (`JDOT/OPP-MMD/TCA`) failing under label-distribution mismatch. Primary-source full text (`PMC13582229` L171–175, L213–229) shows `R²` down to `-37.08` occurred on **Dataset A** (equal glucose concentration range) for **OPP (source-only) and OPP-MMD** under M9/LB medium shift, while JDOT performed best on Dataset A and only degraded on Dataset B's skewed glucose distribution.
   - **`C02` (`R2, R7` vs. `R10`):** The original Executive Summary cited `[R7, R10]` for colorimetric/spectrophotometric PFAS LODs of `~0.03–2.8 µg/L`. Primary sources show `R7` (`38/31 ng/L`) and `R2` (`41.61/25.71 nM`) are **fluorescence** LODs, not colorimetric/UV–Vis absorbance LODs (`1.0 / 2.8 µg/L` in review `R10`).
2. **One Attribution Overstatement (`C46` / `R52` / `PMC11590107`):**
   - The `125 -> 20` (84% reduction) comparison is cited in `R52`'s Introduction from prior work (`refs 10–13`), not executed as a head-to-head comparison inside `R52` itself (`RMSEP < 9%` on 20 optimal DoE + 2 blank samples).
3. **One Evidence-Depth Tag Error (`R38` / `PMC6263869`):**
   - Original Table 5.2 labeled `R38` as `Full text (OA)` before the OA full text was actually downloaded. `PMC6263869` was subsequently downloaded and verified during primary-source auditing (`../verification/`).
4. **Bibliographic Errata (`../CITATION_VERIFICATION.md`):**
   - **8 co-author mismatches** in original Section 10 (`R12, R13, R14, R25, R27, R31, R35, R39`) and **6 minor author omissions/order/truncation issues** (`R15, R17, R32, R40, R51, R52`). Corrected verbatim API author strings live in `../bibliography.json` and `../bibliography.csv`.
