# Coordinator exploratory model-training record (December 2026)

**Scope:** historical researcher-requested exploratory analyses. Not a new run, preregistered experiment, independent final evaluation, or selection of a winning method. All five original CSV files and the detailed archive record were merged in private PR #6 at b3896eaf9065b357ddc41215fefcaf7153ab9b88. Original private artifacts are retained byte-for-byte, including condition predictions and skipped attempts. This public report and accompanying aggregate-only files are included at the researcher's explicit request. No raw spectra, per-condition prediction vectors, individual evaluator labels or original private identifiers are republished here. No new data access or fit during this integration.

## A. Historical method reconstruction (24 fits)

The earlier chemometrics method used median subtraction over 650–700 nm, 380–600 nm spectral window and six-component PLS-DA. Historical reported Exp3 CV condition BA was 0.6111, and historical external Exp5 BA 0.2778. ChatGPT reimplemented NIPALS one-hot PLS regression with training-only scaling, fixed six components, tolerance 1e-6; original code was unavailable. Used registered Exp3 70 retained wells /18 nominal shared-solution conditions, verified workbook identity, grid and headers; first attempted wavelength-column read failed and was corrected. No other experiment opened in that run.

| Split / weight | Fits | Condition-equal per-well BA | Condition mean-score BA |
| --- | ---: | ---: | ---: |
| Concentration-held-out, unweighted | 3 | 0.402778 | 0.444444 |
| Concentration-held-out, group-weighted | 3 | 0.458333 | 0.444444 |
| LOGO, group-weighted | 18 | 0.152778 | 0.111111 |

The historical endpoint used hard condition predictions, so the last column is the closer comparison; the old 0.6111 was not exactly reproduced. Source, original software environment and full run trace are not retained. This reconstruction is exploratory, not a verification of July's pipeline.

## B. Within-Exp3 feature/learner search (588 fits)

First broad attempt timed out; discarded incomplete outcomes. The reduced search used seven representations, five model configurations and three grouped split families (LOGO PLS arms not run). Training used one mean feature vector per condition, train-only scaling, prediction of held-out wells followed by mean class-score aggregation within conditions. Each well belongs to one whole held-out group. Retained 70 wells and 18 groups, two historical exclusions unchanged. Representations: Raw/Area Compact8, Raw/Area Full176, baseline Full111, first derivative Full111, new Optical8 without blank subtraction. Baseline as in A, Area uses signed 380–580 nm trapezoid; SG derivative window 15, degree 2, delta 2 nm. Optical8 includes raw ratio, corrected two absorbances, corrected 390–450 and 490–550 nm band areas, normalized band contrast, peak wavelength/height. Nearest Centroid; Linear KRR (dot/p+1), RBF KRR (exp(-squared distance/p)), lambda 0.1 for KRR; PLSDA3/6. D-018 balanced3, concentration-held-out (LOCO), LOGO. No fit errors after reduction. [All 91 comparison summaries](results/coordinator-exploratory-2026-12-09/exp3_screen_reported.csv) transcribed at reported four-decimal precision from transient tool output; not executable-run reproduction.

Best LOCO condition BA 0.50 (Area Full176/PLSDA6 and SG derivative111/PLSDA3); best balanced3 0.4444 (Area Full176/PLSDA6); tested LOGO subset best 0.2222. Compact8 best LOCO 0.3333. Do not compare different metrics/splits as causal performance gains relative to D-035.

## C. Exp3 + Exp5 training -> Exp8 test (56 combinations)

Researcher explicitly requested this analysis. Training 123 nominal retained wells in 36 plate-specific conditions; test 18 nominal wells in six conditions, all 10 ppm. Training used archived condition means, and prior Exp3 exclusions were restored. Exp8 workbook hash reported verified; the original code/run trace unavailable. Best condition BA 2/6 (0.3333); 49/56 at 1/6, six at 2/6 and one at 0/6. [All aggregate results](results/coordinator-exploratory-2026-12-09/exp8_aggregate.csv). Removed the condition prediction column from the public copy only. No reliable external multiclass transfer established. This explicit exploratory access consumes Exp8's pristine holdout status; it is now exposed historical evidence, not an independent final test. Keep excluded from further method selection and prospective evaluation. A genuinely new independently prepared test is required.

## D. Bidirectional feature screen Exp3 <-> Exp5 (674 fits)

Used both historical plates in both directions, nominal 123 retained wells represented by 36 condition-mean spectra. Fixed Exp3 exclusions preserved; source-only learned preprocessing and scaling reported. Exp8 not used. Five preprocessing choices (Raw, Baseline, Area, SNV, EMSC), feature families Compact8, Full111, D1/D2, Shape16, Haar16, PCA2/4/6, MCR8. Models LR C1/C10, linear/RBF SVM C10, RidgeClassifier, Centroid, PLSDA3/6. 704 planned fits; 30 rank-ineligible and 674 completed (337 pairs). Exact source and invocation for the transient run were not retained, so do not invent formulas or hyperparameters beyond reported definitions and stored labels. Pair table Exp3/Exp5 columns denote source batch, not target.

| Combination | Exp3->5 | Exp5->3 | Mean BA |
| --- | ---: | ---: | ---: |
| Raw/PCA6/PLSDA3 | 0.5000 | 0.4444 | 0.4722 |
| Area/D1/RBF SVM C10 | 0.4444 | 0.4444 | 0.4444 |
| SNV/D1/Linear SVM C10 | 0.3889 | 0.5000 | 0.4444 |

All-pair mean 0.28973; 16/337 mean >0.40, only two >0.40 both directions. Across all 674 fits descriptive class recall: TFA 0.5673, PFPA 0.1939, PFBA 0.3724, PFHxA 0.0307, PFOA 0.2339, PFNA 0.3403. These summaries are repeated uses of the same two plates, not independent trials. All [674 outcomes](results/coordinator-exploratory-2026-12-09/all_results.csv), [337 pairs](results/coordinator-exploratory-2026-12-09/paired_results.csv), [30 skips](results/coordinator-exploratory-2026-12-09/failed_or_ineligible.csv). Original five CSVs in controlled archive, including the 12,132 condition predictions. Aggregate-only copies here preserve every configuration, not just winners.

## Rationale and source record

The researcher questioned whether current learner/preprocessing choices artificially suppressed signal, following the historical PLS-DA comparison and midpoint reviews. Compact8, optical moments/ratios, SG derivatives, latent variables, wavelet and mixture decomposition features were considered; no literature result establishes their suitability for this specific assay. The [midpoint review](reviews/ISSUE60_MIDPOINT_REVIEW.md) records the reviewed primary literature and evidence tiers. The later chat literature search discussed these method families, but the exact search trace and source bibliographic identities were not preserved in the archive; do not invent citations or assert that SpectralShape16 is an established assay protocol. Retain the proposed features as project hypotheses. Feature screening yielded limited transfer, and persistent weak PFHxA recognition motivates matched-level and pairwise diagnosis. It does not prove structural chemical non-identifiability, validate a selected classifier or decide a thesis pivot.

**Decision:** stop broad model sweeps. Resume the scoped retrospective pairwise discrimination, fixed-concentration discrimination and known-identity cross-batch calibration diagnostic on Exp3/5 only; private issue #5 specifies exact permitted scope, protocol, and outputs. This remains Phase 1; both coequal analytical targets and RL/SLM research arms in the charter remain. No prospective NES, new experimental data, policy training or further Exp8 use is authorized by this archival PR. Public original results remain frozen. See D-037 and Entries 076–080.
