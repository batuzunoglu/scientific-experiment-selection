# Exp3 single-PFAS identity and concentration baselines

Observed Exp3 results from the single measured execution on 2026-12-08. The Researcher approved the comparison in Issue #21. Entries 073–074 and D-035 record the freeze and run. The deliverables are at scientific review in draft PR #59. [Approved protocol](https://github.com/batuzunoglu/scientific-experiment-selection/issues/21#issuecomment-7533705431) · [Draft PR #59](https://github.com/batuzunoglu/scientific-experiment-selection/pull/59)

## Comparison

The analysis used 70 previously registered provisional Exp3 wells across 18 shared-solution conditions. Each of the six nominal species (TFA, PFPA, PFBA, PFHxA, PFOA and PFNA) appears at 5, 10 and 20 ppm. The two historical primary exclusions, existing roles and provenance flags were preserved. The Phase A eligibility roster matched the Stage B registration exactly. The runner verified the archived workbook digest, worksheet structure and wavelength grid and read the selected numeric spectra. Conditions were the scoring units. Wells within each condition are technical repeats from a shared solution.

The four historical representations used the same 350–700 nm grid at 2 nm intervals. Full retains 176 wavelength values. Compact8 uses the existing engineered features. The Area arms divide by the spectrum's signed trapezoidal integral on 380–580 nm using the existing validity checks. All arms used the same 18 leave-one-condition-out (LOGO) folds. In a training subset of `N` wells in `G` conditions, each well in condition `g` received weight `N/(G × n_g)`, where `n_g` is that condition's well count. The weighted StandardScaler and model were fitted within the training subset. Evaluation gave one unit of weight to each held-out condition.

- **Identity.** Each fold used fixed six-class multinomial L2 Logistic Regression trained on the other 17 conditions. The settings were `C=1`, LBFGS, tolerance `1e-4`, up to 5,000 iterations, intercept enabled, no class weights or warm start and seed 0. Pooled balanced accuracy is the mean of six recalls from the condition-weighted confusion matrix. Macro-F1 averages the six class F1 scores. The 1/6 uniform-guess balanced accuracy is a descriptive reference.
- **Known-identity concentration.** Each fold used Ridge with the nominal analyte supplied, α = 1, SVD and an intercept. It trained on that analyte's other two concentration conditions. The deterministic comparator predicted the fold-local condition-weighted mean of the two training concentrations. MAE averages within-condition absolute errors over conditions. RMSE takes the square root of the average within-condition squared error. Signed error is predicted minus nominal ppm. Holding out 10 ppm evaluates interpolation. Holding out 5 or 20 ppm evaluates extrapolation. Predictions were left unclipped.

## Observed outcomes

Every arm completed 18 of 18 folds for each task and scored all 70 wells across 18 conditions. There were 72 Logistic Regression fits, 72 Ridge fits and zero failed fits. The mean reference scored the same conditions.

| Arm | Identity balanced accuracy | Identity macro-F1 | Concentration MAE (ppm) | RMSE (ppm) | Signed error (ppm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| A Raw/Full | 0.0694 | 0.0663 | 2.102 | 4.080 | −0.369 |
| B Raw/Compact8 | 0.0000 | 0.0000 | 2.471 | 3.323 | −1.143 |
| C Area/Full | 0.2361 | 0.2347 | 1.778 | 3.790 | −0.030 |
| D Area/Compact8 | 0.0000 | 0.0000 | 3.065 | 4.326 | −1.654 |
| Fold-local training mean | — | — | 8.333 | 9.354 | 0.000 |

Area/Full had the highest identity balanced accuracy and macro-F1 in this comparison. Its recall ranged from 0 for PFHxA to 0.417 for TFA and PFPA. Both Compact8 arms made zero correct held-out identity predictions, an adverse result despite complete fits. The comparison is descriptive and supplies no test against chance.

All four Ridge arms had lower MAE and RMSE than the deterministic training mean within Exp3. Area/Full had the lowest MAE overall and at each held-out level. Raw/Compact8 had the lowest pooled RMSE. Every Ridge arm had its largest level-specific MAE at 20 ppm and a negative mean signed error at that level. The lowest-MAE and lowest-RMSE representations differ for this known-identity task.

| Arm | 5 ppm MAE, extrapolation | 10 ppm MAE, interpolation | 20 ppm MAE, extrapolation |
| --- | ---: | ---: | ---: |
| A Raw/Full | 1.050 | 1.456 | 3.801 |
| B Raw/Compact8 | 1.642 | 1.657 | 4.113 |
| C Area/Full | 0.811 | 1.133 | 3.390 |
| D Area/Compact8 | 1.710 | 1.617 | 5.866 |
| Fold-local training mean | 10.000 | 2.500 | 12.500 |

## Figures and numerical sources

**Figure 1. Exp3 single-analyte identity.** Panel A shows balanced accuracy and macro-F1 pooled across the 18 held-out nominal conditions (70 technical wells). The dotted line is the descriptive 1/6 balanced-accuracy reference for uniform guessing. Panel B shows recall by nominal species and arm, with three held-out conditions per species. Color and cell labels both encode recall. No uncertainty intervals are shown. [Vector PDF](figures/exp3-coequal-2026-12-08/fig1_exp3_identity.pdf) · [300 dpi PNG](figures/exp3-coequal-2026-12-08/fig1_exp3_identity.png)

**Figure 2. Exp3 concentration with nominal identity supplied.** Panel A shows pooled condition-equal MAE and RMSE in ppm for the four Ridge arms and the fold-local training mean across 18 conditions (70 technical wells). Panel B shows condition-equal mean signed prediction error in ppm at each held-out level, with six analyte conditions per level. The zero reference denotes agreement with nominal concentration. The connecting segments guide comparison of the three discrete levels. The 10 ppm test uses interpolation and the 5 and 20 ppm tests use extrapolation. No uncertainty intervals are shown. [Vector PDF](figures/exp3-coequal-2026-12-08/fig2_exp3_concentration.pdf) · [300 dpi PNG](figures/exp3-coequal-2026-12-08/fig2_exp3_concentration.png)

| Source | Contents |
| --- | --- |
| [Aggregate JSON](results/exp3-coequal-2026-12-08/aggregate.json) | Figure inputs, per-arm status and metrics, and training-mean results |
| [Arm summary](results/exp3-coequal-2026-12-08/arm_summary.csv) | Eight arm/task rows with status, fit and scoring denominators, and primary and secondary pooled metrics |
| [Identity conditions](results/exp3-coequal-2026-12-08/identity_conditions.csv) | 72 arm-by-condition records with technical well count and condition accuracy |
| [Identity confusion](results/exp3-coequal-2026-12-08/identity_confusion.csv) | 144 true/predicted class cells over four arms, in units of total held-out-condition weight |
| [Concentration summaries](results/exp3-coequal-2026-12-08/concentration_summaries.csv) | 140 pooled, species, level and condition rows with errors in ppm, including the training mean |

## Reproduction

Measured execution used frozen code commit `8eb0303ac8c78d15a8b1ece84a05b9cfe5273f03`, Python 3.12.14, NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2, joblib 1.5.2 and threadpoolctl 3.6.0. The measured command below records the invocation structure. The controlled archive holds the fully resolved command, exact input and output hashes, eligibility and fold evidence, software environment, fit trace and detailed output. Measured data access and fitting require a separate researcher approval for any future execution.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 \
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "$PYTHON" \
  -m scientific_experiment_selection.exp3_coequal \
  --archive "$EXP3_ARCHIVE" --candidate "$EXP3_CANDIDATE" \
  --candidate-sha256 "$EXP3_CANDIDATE_SHA256" \
  --registration "$EXP3_REGISTRATION" --registration-sha256 "$EXP3_REGISTRATION_SHA256" \
  --workbook-sha256 "$EXP3_WORKBOOK_SHA256" --output "$PRIVATE_OUTPUT" --approved
```

The report can be regenerated from the checked-in aggregate JSON with matplotlib 3.10.7. Use a new output directory.

```bash
python -m scripts.plot_exp3_coequal \
  docs/results/exp3-coequal-2026-12-08/aggregate.json "$REPORT_OUTPUT"
```

Saved folds and metric arithmetic were checked independently without refitting. Figure PDFs were rendered and inspected. The source tables were reproduced byte for byte after adjusting plot layout.

## Interpretation and review

These are within-Exp3 results with provisional nominal labels and overlapping LOGO training folds. This setup supports descriptive comparison of the four fixed arms. Cross-batch transfer, independent-preparation performance and validated quantification remain untested. Known-identity concentration used two calibration levels per fold and the supplied nominal identity. Joint identification and concentration remain untested. The approved comparison included no uncertainty intervals or model selection. The Researcher and ChatGPT review the adverse identity results, the concentration error trade-off and the limits on any manuscript claims.

## Post-run review annotation (2026-12-09, no refits)

See [Issue #60 review and coordinator disposition](reviews/ISSUE60_MIDPOINT_REVIEW.md). Keep all frozen primary results. In chain-rank order, B and D assign 72.22% and 68.06% of weighted predictions to an immediate neighboring class (uniform reference 27.78%); zero exact accuracy does not establish absence of chemical signal. LOGO leaves 2 training groups of the held-out class vs 3 of each other class. This is a plausible evaluation artifact, not demonstrated sole cause. C has 45.83% identity accuracy at 10 ppm versus 4.17% at 20 ppm. The current 8-feature/176-feature penalty scaling is not directly comparable by dimensional ratio alone.

PFPA 20 alone accounts for 71.38% of C's pooled squared error. A post hoc sensitivity excluding that condition gives C MAE 1.3259 and RMSE 2.0864 ppm across the other 17 conditions; this is not the primary result or a new exclusion. One Arm A concentration prediction is negative, as expected from the unclipped protocol. The fold-local mean is a deliberately simple comparator; it predicts 7.5 ppm at held-out 20 ppm. Condition-equal weights sum to the training well count; varying counts can alter relative penalty strength. Area normalization may reduce nuisance variation but its mechanism is not established. Matched blank residuals remain undefined.

**Figure limitation:** original frozen figures retained as archival outputs. Signed-error averaging masks species-level dispersion. Full confusion destinations, per-condition errors, unit/marker accessibility and vector-quality review should be addressed in the next reporting-only refinement before manuscript use. No published score was recomputed by refitting here. Integration of historical records does not mean manuscript-ready graphics, a validated method or an approved model choice.
