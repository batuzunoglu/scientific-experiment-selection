# Primary-Source Audit Summary — Literature Review 001 (Public-Safe)

- **Access Date (UTC):** `2026-12-06T03:30:00Z`
- **Owner:** Antigravity | **Reviewers:** Researcher and ChatGPT
- **Independent Acceptance Status:** **Pending.** Antigravity's primary-source checks are **not** independent Researcher or ChatGPT acceptance. Corrected and unresolved claims must **not** be presented as independently accepted.

---

## 1. Evidence Origin & Depth Breakdown (`52` Refs, `47` Claims)

- **Primary Original Research vs. Secondary Reviews:** `49` references (`R1–R9, R12–R32, R34–R52`) are peer-reviewed original research or conference papers; `3` references (`R10, R11, R33`) are **secondary review articles** retained strictly for context and explicitly tagged `secondary_review` / `includes_secondary_review` in [`REFERENCE_VERIFICATION_REGISTER.json`](REFERENCE_VERIFICATION_REGISTER.json) and [`CLAIM_VERIFICATION_MATRIX.csv`](CLAIM_VERIFICATION_MATRIX.csv).
- **Evidence Depth (`52` refs):**
  - `16` `full_text_oa` (`R9, R12, R13, R14, R15, R19, R25, R27, R31, R32, R35, R38, R39, R40, R51, R52`)
  - `34` `abstract_only` (including `R16`, `R24`, `R34` whose previously empty OpenAlex abstracts were resolved via PubMed/publisher snippets)
  - `2` `metadata_only_paywalled` (`R22` Wang et al. 1991; `R23` Roger et al. 2003 — bibliographic metadata verified, abstracts/full texts unavailable)
- **Claim Matrix Statuses (`47` claims, `C01`–`C47`):** `15` `verified_full_text`, `26` `verified_abstract_only`, `3` `partially_verified` (`C18, C19, C46`), `2` `mismatch` (`C02, C28`), `1` `inference_not_in_source` (`C01`).

---

## 2. Critical Mismatches & Proceedings Reconciliations

1. **`C28` (`R32` / `PMC13582229`) Negative Transfer Attribution (`mismatch`):**
   - *Historical original claim:* Attributed `R² = -37.08` to unsupervised DA (`JDOT/OPP-MMD/TCA`) failing under label-distribution mismatch.
   - *Verified full-text evidence (`PMC13582229` L171–175, L213–229):* `R²` down to `-37.08` occurred on **Dataset A** (equal glucose concentration range) for **OPP (source-only) and OPP-MMD** under M9/LB medium shift; JDOT performed best on Dataset A and only degraded relative to source-only on Dataset B's skewed glucose distribution.
2. **`C02` (`R2, R7` vs. `R10`) PFAS Modality/LOD Conflation (`mismatch`):**
   - *Historical original claim:* Cited `[R7, R10]` for colorimetric/spectrophotometric LODs of `~0.03–2.8 µg/L`.
   - *Verified primary-source evidence:* `R7` (`38/31 ng/L`) and `R2` (`41.61/25.71 nM`) are **fluorescence** LODs, not colorimetric/UV–Vis absorbance LODs (`1.0 µg/L` colorimetric, `2.8 µg/L` spectrophotometric in secondary review `R10`).
3. **`C46` (`R52` / `PMC11590107`) `125 -> 20` Attribution (`partially_verified`):**
   - *Verified full-text evidence (`PMC11590107` L68–72, L172–175):* The `20 vs 125` (84% reduction) comparison is cited in `R52`'s Introduction from prior work (`refs 10–13`), not an internal comparison inside `R52` (`RMSEP < 9%` on 20 optimal DoE + 2 blank samples).
4. **Proceedings Identifiers (`R45, R47, R48`):**
   - `R45` (ICLR 2023): OpenAlex indexes arXiv DOI `10.48550/arxiv.2302.13824` and landing `openreview.net/forum?id=4WM4cy42B81`, whereas web search returned `openreview.net/forum?id=vVp7q-1Rry0`. Marked explicitly as `unresolved_forum_id_discrepancy` pending independent check.
   - `R47` (MIDL 2024): Published PMLR v227 title (`https://proceedings.mlr.press/v227/chen24a.html`) is *"...Medical Active Learning"* vs. OpenAlex/arXiv *"...Vision Active Learning"*.
   - `R48` (NeurIPS 2024): Verified at `10.52202/079017-2009` (pp. 62875–62911).
5. **Coverage Gap (`C47`, No Novelty Claim):**
   - `0` reinforcement-learning (RL) papers and `1` open-loop automated calibration platform (`R52`) were captured in Literature Review 001. **This zero-hit count reflects search/corpus scope only and is not evidence of novelty.**
