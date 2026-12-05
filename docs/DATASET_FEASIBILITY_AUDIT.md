# Dataset feasibility audit for Exp3–Exp7

**Stage A · 2026-12-03 · Follow-up 2026-12-05 · Owner Codex · Scientific reviewers Researcher and ChatGPT**

Exp3 supports a provisional six-class development study with 18 shared-solution
groups. Exp5 has all six classes in both of its historical roles, but its fixed
evaluation has one condition per class and was previously exposed. Known-identity
concentration regression is exploratory with the available three-level grids.
Mixture labels permit limited development questions, while incomplete recipes and
confounding between recipe and experiment limit evaluation. All five plates
have nominal reagent blanks. Their matching, timing and suitability for an
adaptive policy remain unverified. [Issue #50](https://github.com/batuzunoglu/scientific-experiment-selection/issues/50) · [D-026](DECISIONS.md#d-026--2026-12-03-feasibility-audit-before-further-synthetic-development)

## Coverage and counting units

Each row below represents one experiment/plate label. Parentheses show nominal
groups counted by distinct condition code within experiment and primary category.
A repeated composition on two plates contributes two plate-specific proxies.
Unused locations are separate from measured wells. Recorded presence comes from
historical metadata. Exp7 blanks belong in the blank column even though their
historical partition is QC. Single-component recipes in the mixture workflow
stay in the mixture-role column. Source QC flags and approved analysis
exclusions can overlap with these primary categories.

| Plate | Individual PFAS | Mixture role | Blank | Other QC | Unclassified | Unused | Recorded present |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exp3 | 72 (18) | 0 | 10 (2) | 14 (3) | 0 | 0 | 96 |
| Exp4 | 0 | 72 (24) | 4 (1) | 8 (2) | 0 | 12 | 84 |
| Exp5 | 54 (18) | 3 (1) | 6 (1) | 9 (3) | 0 | 24 | 72 |
| Exp6 | 0 | 48 (12) | 6 (1) | 12 (3) | 0 | 30 | 66 |
| Exp7 | 0 | 72 (24) | 6 (1) | 0 | 0 | 18 | 78 |
| **Total** | **126 (36)** | **195 (61)** | **32 (6)** | **43 (11)** | **0** | **84** | **396** |

| Plate | Master QC exclude | Master QC review | Historical draft QC review | Historical QC-action conflict | Historical recipe conflict |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exp3 | 3 | 2 | 2 | 3 | 4 |
| Exp4 | 3 | 3 | 3 | 1 | 0 |
| Exp5 | 1 | 1 | 4 | 0 | 3 |
| Exp6 | 2 | 2 | 2 | 0 | 4 |
| Exp7 | 0 | 2 | 1 | 0 | 0 |

The flags above describe different source layers and must not be summed as a
count of unique uncertain wells. Exp3 D-016 adds two primary-analysis exclusions
to the individual-PFAS view, where the source still marks both as review. Exp3
also has three other historical sensitivity notes for retained candidates. Exp5's
one individual exclusion is already in its source QC tally. Exp4's three
excluded mixture wells are a single recipe group with a three-well replacement
on Exp5. Exp6's two exclusions affect separate groups, which both retain wells.
Exp7's two master review flags are one mixture well and one blank. The historical
draft QC review field has narrower coverage. Preserve both fields. Three Exp3
QC-action conflicts concern one water blank and two TFA QC wells. The Exp4
conflict concerns one TFA QC well. Intermediate metadata marked these four
include in a QC partition. The master and historical conflicts remain separate
evidence. [Reconciliation review](DATASET_RECONCILIATION_REVIEW.md) · [Execution/QC evidence](WELL_MAP_DISCREPANCIES.md) · [Exp3 eligibility audit](EXP3_ELIGIBILITY_AUDIT.md)

### Preparation evidence

- **Exp3 individuals.** The researcher confirmed four technical aliquots from a
  single preparation per nominal condition. This supports 18 shared-solution
  groups, with two aliquots remaining in the reduced group. Independent stock
  preparation or repeat preparations within the same condition are undocumented.
  [D-016–D-020](DECISIONS.md#d-016--2026-11-08-exp3-d6d7-primary-analysis-eligibility) · [LOGO plan](PHASE_B_LOGO_PLAN.md)
- **Exp4, Exp5, Exp6 and Exp7.** Nominal groups have three mixture-workflow
  aliquots on Exp4, three on Exp5 (also three per individual condition), four on
  Exp6 and three on Exp7 before exclusions. The metadata give replicate indices,
  condition codes and plates. They do not establish independent solution
  preparations or stock lots. The independent preparation count for mixture
  conditions and blanks is unknown for every plate. Even the replacement across
  Exp4 and Exp5 gives no confirmed independent same-recipe repeat. No nominal
  group had duplicate technical indices. [Label-master register](EXPERIMENT_LABEL_MASTER_REGISTER.md) · [Reconciliation review](DATASET_RECONCILIATION_REVIEW.md)

## Individual PFAS coverage

Cells are **nominal wells → historical primary wells** per condition. Each
nonzero cell represents one nominal group. **A** and **E** denote the
previously used Exp5 acquisition and fixed evaluation roles. Exp4, Exp6 and
Exp7 have zero individual-study wells in every cell. QC standards are outside
these counts. All 126 nominal individual labels, including all 123 retained
wells, remain provisional. This uncertainty overlaps with eligibility.

| Species | Exp3 5 ppm | Exp3 10 ppm | Exp3 20 ppm | Exp5 5 ppm | Exp5 10 ppm | Exp5 20 ppm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TFA | 4 → 4 | 4 → 4 | 4 → 4 | 3 → 3 A | 3 → 3 E | 3 → 2 A |
| PFPA | 4 → 4 | 4 → 4 | 4 → 4 | 3 → 3 E | 3 → 3 A | 3 → 3 A |
| PFBA | 4 → 4 | 4 → 4 | 4 → 4 | 3 → 3 A | 3 → 3 A | 3 → 3 E |
| PFHxA | 4 → 4 | 4 → 2 | 4 → 4 | 3 → 3 A | 3 → 3 E | 3 → 3 A |
| PFOA | 4 → 4 | 4 → 4 | 4 → 4 | 3 → 3 E | 3 → 3 A | 3 → 3 A |
| PFNA | 4 → 4 | 4 → 4 | 4 → 4 | 3 → 3 A | 3 → 3 A | 3 → 3 E |

Exp3 supplies 70 wells across 18 groups. Exp5 supplies 35 wells across 12
acquisition groups and 18 wells across six fixed evaluation groups. Thus, each
class occurs in both historical Exp5 roles, with two acquisition concentrations
and one evaluation concentration. Evaluation pairs are two species at each of
5, 10 and 20 ppm, yielding no within-class concentration series in the fixed
evaluation. Just one evaluation preparation proxy per class, reconstructed Exp5
labels, unverified preparation independence and prior Exp3/5 exposure preclude
calling this a valid prospective acquisition/evaluation split. The binary pilot
results were evaluated with a different endpoint. [Phase A review](PHASE_A_REVIEW.md) · [Nominal assignment](../scientific_experiment_selection/nes_protocol.py) · [Measured pilot results](MEASURED_PILOT_RESULTS.md)

Within other roles, Exp4 has one 10 ppm nominal group per species (three
technical wells each, 18 wells). Exp6 has two pure TFA conditions in the
external mixture test at 5 and 15 ppm (four wells each, seven retained overall).
These overlap the analytical concept of single PFAS without extending the
individual-study roles. Single-analyte QC standards remain QC. [Reconciliation evidence](WELL_MAP_DISCREPANCIES.md)

## Mixture composition and reliability

Tables include the source's mixture-workflow controls and excluded records.
A **positive set** uses only explicitly positive component values. It describes
partial evidence where fields are missing. A **complete** recipe has six
populated component fields, including explicit zeros, regardless of verification.
Compound concentrations are nominal ppm. The source's model-use flag records a
past role and includes review-retain records where indicated.

| Plate and recorded role | Source model-use yes wells (groups) | Groups by number of explicitly positive components† | Distinct positive sets | Complete wells (groups) | Explicit zero cells | Missing cells | Groups by reported total ppm |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| Exp4 mixture training | 69 (23) | 1:6, 2:16, 3:1, 6:1 | 14 | 72 (24) | 291 | 0 | 10:24 |
| Exp5 mixture replacement | 3 (1) | 3:1 | 1 | 3 (1) | 9 | 0 | 10:1 |
| Exp6 external mixture test | 46 (12) | 1:2, 2:2, 3:6, 4:2 | 6 | 48 (12) | 160 | 0 | 5:6, 15:6 |
| Exp7 mixture development | 72 (24) | 2:8, 3:8, 4:4, 5:3, 6:1 | 24 | 3 (1) | 0 | 201 | 10:12, 15:12 |

† Entry `k:n` means `n` nominal groups with `k` explicitly positive components.
Exp3 has no mixture-role rows. All complete vectors agree arithmetically with
their reported totals and the vectors agree within each nominal group. This is
internal consistency between fields in the master.

| Species | Exp4 groups and positive levels (ppm) | Exp5 replacement | Exp6 groups and positive levels (ppm) | Exp7 groups and positive levels (ppm) |
| --- | --- | --- | --- | --- |
| TFA | 17 (2.5, 5, 7.5, 10) | 0 | 8 (1, 2, 2.5, 5, 10, 15) | 11 (2.5, 5, 7.5) |
| PFPA | 6 (1.5, 2.5, 5, 7.5, 10) | 0 | 6 (1.25, 2, 2.5, 6, 7) | 15 (2.5, 5, 7.5) |
| PFBA | 6 (1.5, 2.5, 5, 7.5, 10) | 0 | 4 (2, 2.5, 7, 8) | 15 (2.5, 5, 7.5) |
| PFHxA | 6 (1.5, 2.5, 3, 5, 7.5, 10) | 1 (3) | 4 (1, 1.5, 3, 4) | 13 (2.5, 5, 7.5) |
| PFOA | 6 (1.5, 2.5, 3, 5, 7.5, 10) | 1 (3) | 6 (1, 1.25, 1.5, 3, 5) | 12 (2.5, 5, 7.5) |
| PFNA | 6 (1.5, 2.5, 4, 5, 7.5, 10) | 1 (4) | 4 (2, 4, 6) | 11 (2.5, 5, 7.5) |

- **Exp4–Exp5.** Exp4 excludes the entire nominal three-component recipe group.
  The Exp5 replacement supplies that same nominal recipe under a different
  plate and reconstructed provenance. Within the mixture roles, 17 Exp4 groups
  remain with at least two positives (51 wells), plus the replacement group
  (three wells). Exp4 recipes all sum to 10 ppm. That simplex constrains the
  six component concentrations to five degrees of freedom and provides no
  total-concentration variation within Exp4.
- **Exp6.** The complete historical test metadata give 12 nominal recipes,
  of which ten have more than one positive component (39 retained technical
  wells across those ten). The 5/15 ppm totals differ from Exp4's 10 ppm, so
  any comparison mixes changes in recipe/concentration with plate effects.
  Historical external-test designation remains in force. Pristine exposure
  status has not been established.
- **Exp7.** The plan uses explicit zeros in the same 201 component fields the
  master leaves blank across 69 wells (23 groups). The plan and master support
  a documented disagreement in representation. Executed absence remains
  unresolved, including when the reported total equals the sum of recorded
  positives. One all-six group (three wells) is complete in the master.
  Six Exp7 blanks have incomplete component fields as well and remain blanks.
- **All6 QC recipes.** Four Exp3, three Exp5 and four Exp6 recorded QC
  wells have disputed amounts. Sources report TFA 2.5 ppm plus 1.5 ppm each
  of the other five, or TFA 5 ppm plus 1 ppm each. Both recipes total 10 ppm.
  Dispensing remains unverified and the audit leaves both claims intact.
  These wells are QC-only. The Exp4 all-six mixture has its own documented
  nominal recipe and remains distinct from disputed QC labels.
  [Reconciliation review](DATASET_RECONCILIATION_REVIEW.md) · [Recipe and execution evidence](WELL_MAP_DISCREPANCIES.md)

## Blanks, recorded QC and batch comparability

| Plate | Nominal Ce–ARS include / review / exclude | Nominal water include / review / exclude | Other or unknown primary blank codes | Matching evidence and caveat |
| --- | ---: | ---: | ---: | --- |
| Exp3 | 6 / 0 / 0 | 3 / 0 / 1 | 0 | Same plate. Historical elevated baseline and QC-action conflict on one water blank. |
| Exp4 | 4 / 0 / 0 | 0 / 0 / 0 | 0 | Same plate. No established match to the Exp5 replacement. |
| Exp5 | 5 / 1 / 0 | 0 / 0 / 0 | 0 | Same plate. Preparation records reconstructed. One reagent-blank review flag. |
| Exp6 | 6 / 0 / 0 | 0 / 0 / 0 | 0 | Same external-test plate. |
| Exp7 | 5 / 1 / 0 | 0 / 0 / 0 | 0 | Same plate. Plan had generic QC/blank positions. Operator evidence supports blank locations. Executed reagent chemistry is unverified. |

There are 28 recorded nominal reagent blank wells and four water blank wells
(32 total). No separate instrument or other blank is documented among the
allowlisted primary categories. A master reagent label carries a formulation
claim. For Exp7, in particular, location evidence and nominal chemistry have
different support. For all five plates there are zero **verified** sample-to-blank
matches at preparation, reagent lot or acquisition-time level. The possible
match is plate label only. Include/review/exclude records indicate historical QC
actions. They supply no new evidence about current baseline suitability.
Samples, reagent blanks and water blanks may share environmental and instrument
effects, but only a reagent blank with supported composition and timing can
represent the Ce–ARS reagent background. [Label-master register](EXPERIMENT_LABEL_MASTER_REGISTER.md) · [Reconciliation review](DATASET_RECONCILIATION_REVIEW.md)

| Comparability factor | Documented evidence | Remaining gap |
| --- | --- | --- |
| Export dimensions | October audit recorded a 350–700 nm grid, 2 nm spacing and 176 numeric points in populated wells across Exp3–Exp7. Phase A and the historical pilot independently recorded the same grid for Exp3/5. | Stage A uses prior recorded presence and grid evidence. Identical export axes do not establish identical optical settings or processing. |
| Plate, layout and recipes | Five plate labels. Exp3/5 match the individual nominal 5/10/20 ppm design but differ in layout and technical-well counts. Exp4 includes a deliberate unused region and a cross-plate replacement, Exp6 uses 5/15 ppm mixture totals, Exp7 uses 10/15 ppm totals. | Plate labels alone do not identify independently prepared batches or isolate plate effects from composition. |
| Reagents and preparation | Ce–ARS testbed with nominal blanks and dilution evidence for some historical recipes. The competing All6 dilution record uses a 100 ppm stock and final 200 µL well volume. Exp3 has the shared-solution statement. Exp5 references original preparation/label records whose absence was documented in the reconciliation. | No matched stock lot, reagent lot, verified per-plate concentrations/volumes, pH, matrix, preparation sequence or elapsed time was established across the five plates. |
| Instrument and acquisition | Historical workbook format and axes are documented. | No verified common instrument ID, reader settings, absorbance units/path-length correction, export software settings, per-plate read timestamp, incubation/read delay or temperature protocol was established in the reviewed sources. |

[Historical reconciliation and grid evidence](DATASET_RECONCILIATION_REVIEW.md) · [Phase A](PHASE_A_REVIEW.md) · [Source-of-truth execution notes](WELL_MAP_DISCREPANCIES.md)

## Feasibility by task

| Task | Stage A assessment | Evidence needed before stronger claims |
| --- | --- | --- |
| Six-class PFAS classification | **Provisional development feasible.** Exp3 covers all six classes at three levels. Its approved LOGO holds out whole condition groups and permits pooled, condition-weighted multiclass evaluation. Exp5 can describe retrospective transfer with one evaluation group per class. | Verify technical repeatability and spectral contrasts on development data. For prospective validation, require verified preparations of every class at prespecified concentrations across new independent batches, with acquisition and evaluator preparations disjoint. |
| Known-identity concentration regression | **Exploratory only.** Exp3 has three nominal levels per species. LOGO leaves two within-species levels and the 5/20 ppm held-outs require extrapolation. Exp5's fixed evaluation contributes just one level per species. | Confirm concentration provenance, units and an absolute-scale Raw control. Obtain independently prepared calibration and evaluation levels that distinguish interpolation from extrapolation and concentration effects from batch effects. |
| Multilabel mixture classification | **Limited development only.** Exp4 gives complete nominal fields and several repeated positive-set patterns across concentrations, with sparse chemistry support. Exp6's external-test role is preserved and Exp7 mostly lacks confirmed absence fields. | Review executed recipes, confirm explicit absences, establish independent repeats and freeze whether the question is held-out combinations, plate transfer or both. Evaluate per species as well as whole composition. |
| Mixture concentration regression | **Insufficient for a defensible quantitative benchmark.** Source-use records in Exp4/5 cover 23 + 1 complete groups at one total. Exp6's complete test groups change both total and recipe. Exp7 offers one complete group. Metadata provide no evidence of component identifiability. | Verify component targets, define per-component versus total concentration as separate endpoints and secure independently varied component and total concentrations with matched cross-batch examples. |
| Blank-informed adaptive selection | **Candidate for QC, feasibility unresolved.** Nominal reagent blanks are available on all five plates. Recorded flags, timing and matching evidence cannot establish baseline stability, whether shifts are shared, or when a selector could access the blank. | Demonstrate reagent-blank validity and timing in a development-only QC review. Any later comparison needs an explicit information/cost budget, Raw/no-blank control, distinct acquired preparations and an untouched evaluator. |

The task ratings are audit judgments for review. They do not approve an outcome
metric, preprocessing method, training set, acquisition cost or new split.
Exp8 remains strictly locked. [Charter](PROJECT_CHARTER.md) · [D-010/D-012](DECISIONS.md#d-010--2026-11-08-two-analytical-tasks-and-honest-holdout-status) · [D-022](DECISIONS.md#d-022--2026-12-01-first-synthetic-surrogate-based-nes-direction-approved)

## Stage A follow-up — Exp7 and QC metadata

The December 5 follow-up used the scoped Issue #50 assignment and PR #51
review, the December 3 continuity handoff in the controlled archive at
`883064f8`, the archive source inventory at `5032168`, and the October
reconciliation at `55a4119`. The original Exp7 planning workbook and
reconstructed Exp5 metadata CSV matched their archived checksums.
The follow-up selected authorized experiment records before parsing the
tracked October CSV and used its per-condition composition and QC claims.
The private combined label-master workbook was outside this follow-up's reads.
Archive integrity checks used metadata and checksum records only.

### Exp7 proposed values and execution evidence

| Evidence | Observed aggregate | Interpretation |
| --- | ---: | --- |
| Planned mixture positions and composition groups | 72 wells, 24 groups | Every historical mixture position has the same nominal group as the original plan. |
| Historical explicit positive component values | 231 of 432 | Every recorded positive agrees with its planned level. The recorded positives sum to the planned total in 72 of 72 wells. |
| Historical explicit zeros | 0 of 432 | The master representation leaves the documented absence fields blank. |
| Historical missing values with explicit plan zero | 201 of 432, across 69 wells and 23 groups | The same 201 fields remain missing in the historical representation. The proposed zero comes from the plan only. |
| Complete nominal vectors | 3 wells, 1 group | Original complete all-six group. |
| Execution-supported physical zero among the 201 | 0 | No recovered execution record confirms dispensing for those fields. |

The 24 intended recipes and plate placements came directly from the archived
Exp7 planning sheet. The October source-linked operator account supports
six actual blank locations, eighteen unfilled reserved positions, and a
fresh-solution statement for the preparation repeat. The tracked mixture
evidence contains one recorded execution/QC annotation on a review-retain
mixture record. That note does not give the executed six-component recipe.
The plan and population records support the layout, and the reproduced
component contrast supports missing-value representation as an explanation.
The contemporaneous records needed to establish executed identity, concentration
and independent preparation remain unavailable. The continuity handoff records
the same limitation. No retrospective recollection was requested.

The separate private proposal preserves each missing source field, the planned
value and recipe reference, historical role and QC action, and the nominal
group dependency with preparation independence unknown. All 201 proposals
retain execution status unconfirmed. Treat each missing value as unknown in
any current analysis. Future review could approve a nominal-label sensitivity
arm with plan-supported zeros. Multilabel evaluation that requires true
absences and component regression that requires numeric targets both remain
limited to separately defensible records. Do not use total-ppm agreement to
establish either endpoint.

### QC eligibility proposals

The 43 other QC records comprise 32 nominal single-PFAS 10 ppm standards
(17 TFA and 15 PFOA) and 11 all-six mixture controls. Blank eligibility is
reported separately. All rows below retain their original QC role.

| Plate and control | Source include / review / exclude | Evidence and conditional future use |
| --- | ---: | --- |
| Exp3 TFA / PFOA | TFA 4 / 0 / 2, PFOA 4 / 0 / 0 | Nominal 10 ppm reference for both species. Keep two disputed TFA records excluded. Included aliquots could support a separately approved repeatability or reference comparison if preparation links are established. |
| Exp4 TFA / PFOA | TFA 3 / 1 / 0, PFOA 4 / 0 / 0 | Nominally matches 10 ppm pure controls in the mixture workflow. Keep the TFA review flag and QC-action conflict visible. Candidate reference comparison requires matched chemistry and lineage. |
| Exp5 TFA / PFOA | TFA 3 / 0 / 0, PFOA 3 / 0 / 0 | PFOA has a nominal acquisition counterpart. TFA 10 ppm coincides with the fixed evaluator condition. Hold both groups outside the proposal and protect any evaluator-linked preparations. Require original prep or evidence of disjoint lineage before considering a separate transfer protocol. |
| Exp6 TFA / PFOA | TFA 2 / 2 / 0, PFOA 4 / 0 / 0 | Retain as documented QC on the external-test plate. Ineligible for development, calibration-transfer fitting or adaptation under the current assignment. |
| Exp3 / Exp5 / Exp6 All6 QC | 4 / 0 / 0, 3 / 0 / 0, 4 / 0 / 0 | Historical include is a QC action. Disputed nominal concentrations prevent use as composition targets or standards. Exp6 remains external-test. |

For each All6 QC record the historical master reports 2.5 ppm TFA plus
1.5 ppm for each other species. The competing July 21 recipe yields
`100 × 50/100 × 20/200 = 5` ppm TFA and
`100 × 10/100 × 20/200 = 1` ppm each for the other species. Both claims sum
to 10 ppm. The October lineage comparison found the alternate assignment
on all 11 records in derived analysis metadata. The archived Exp5
reconstruction also supplies the alternate *recorded claim*
for its three records and marks all three reconstructed. Neither derived
lineage establishes that the July recipe was used on a particular plate.
Exp4's M24 is a separate mixture condition with its own provenance and
does not settle the QC conflict. Keep both assignments pending preparation
or dispense evidence.

Ten ppm TFA and PFOA cover two nominal species at one concentration.
They might support reference repeatability or a constrained transfer
diagnostic after independent evidence of formulations, lots, timing,
shared preparation and evaluator isolation. They cannot alone
establish a calibration slope or six-class transfer. Future use as
development standards, transfer inputs or adaptation observations
requires a separate scope, provenance audit, protected evaluator and
explicit acquisition cost and information accounting. No QC record
was promoted or added to the 205-record proposal.

## Proposed Stage B spectrum QC for separate approval

Stage A froze an exact private file and well allowlist of **205 records
(180 samples and 25 blanks)**. It uses prior metadata only.

| Plate | Proposed sample records | Proposed blank records |
| --- | --- | --- |
| Exp3 | 70 historical primary individuals in 18 groups | Six Ce–ARS include and three water include |
| Exp4 | 69 historical source-use mixture-role wells in 23 groups, including two review-retain wells | Four Ce–ARS include |
| Exp5 | 35 historical acquisition individuals in 12 groups and three historical replacement mixture wells | Five Ce–ARS include and one Ce–ARS review |
| Exp7 | Three wells in the one complete all-six development group | Five nominal Ce–ARS include and one review |

Exp6, Exp5 fixed evaluation, Exp8, Exp1/2, prior exclusions, other QC
standards and incomplete Exp7 mixtures remain outside the proposal.
Each private manifest record preserves archive-relative file, historical
digest reference, worksheet, physical column/header, original role and
partition, nominal condition, model-use and QC fields. Before approval
or raw access, regenerate from pinned October metadata and compare the
exact file and record set against the frozen proposal. Verify categories,
role/status counts, existing exclusions, historical header/range and
recorded population. Compare the historical source records against the
controlled archive's checksum index. A same-count record replacement fails
the frozen comparison.

After separate researcher approval, verify the selected files against the
frozen archive digest before decoding. Resolve only the proposed worksheet
and reject a sheet alias. Bind selected columns to expected well headers.
Route by coordinate before accessing payloads, and decode numeric values
only for the wavelength column and selected wells. If header strings are
shared, resolve only referenced selected headers. Structural XML traversal
of an allowed workbook can encounter excluded column tags. Excluded
payloads never enter numeric arrays. The decoder prototype has no raw-file
CLI and has run on synthetic fixtures only. Keep any later vectors and
private mappings local.

1. **Integrity.** Require one unambiguous header per authorized well and
   exactly 176 finite absorbance values at `350 + 2j` nm for
   `j = 0,…,175`. Report missing, nonfinite, duplicate or wrong-grid records
   by plate/category and stop for review. Use documented instrument limits
   for any clipping interpretation. No interpolation or automatic deletion.
2. **Repeatability and scale.** For raw vectors `x,y`, compute
   `d(x,y) = sqrt(sum(j=0..175, (x[j]-y[j])^2)/176)` in recorded
   absorbance units. For each nominal group, use wavelength-wise median
   `m[j]` as a descriptive center. Report median and range of unordered
   within-group pairwise distances and retain the valid/expected denominators.
   Summarize group medians with equal group weight. With fewer than two
   valid wells a within-group distance is undefined. Define signed
   full-grid trapezoidal area as `2 × sum(j=0..174, (m[j]+m[j+1])/2)` over
   **350–700 nm**, in recorded absorbance units × nm. Define the baseline
   diagnostic as `sum(j=150..175, m[j])/26` over **650–700 nm**, in recorded
   absorbance units. The full-grid measure includes every recorded interval
   and preserves amplitude. D-012's 380–580 nm area normalization remains
   a separate historical transform. These summaries leave the Raw vectors intact.
3. **Within- and cross-plate contrasts.** For Exp3, compare 45 same-level
   different-species pairs (`3 × C(6,2)`) and 18 same-species
   different-level pairs (`6 × C(3,2)`). Compare 12 nominally matched
   Exp3/Exp5 acquisition pairs and six 10 ppm Exp3/Exp4 single-component
   pairs under their existing roles. Report medians and ranges of raw center
   distances with valid/expected group-pair denominators. Show the two
   within-group median distances beside between-group distances for scale.
   Exp4 has `C(23,2)=253` descriptive between-group mixture-role pairs,
   including six single-component controls. There are zero exact mixture-role
   recipe matches for each of Exp4/Exp5, Exp4/Exp7 and Exp5/Exp7. No
   matched-recipe shift estimate is defined for these three pairs. Shared
   groups and technical wells do not supply independent pair observations.
4. **Blank validity.** For each blank type report within-group distances,
   median spectrum, signed area and long-wavelength mean. Use include
   status for the reference and show review-retain sensitivity. Water and
   reagent blanks are distinct controls. Let `Δs = m_target − m_source`
   and `Δb = b_target − b_source`, where each `b` is a matched reagent
   blank median. Keep `d(Δs, 0)` as the Raw/no-blank comparator. Report
   `d(Δs, Δb)` only with documented formulation, lot, within-plate
   preparation match and timing on both sides. Current support is **0 of
   12** nominal Exp3/Exp5 sample pairs. Use unmatched blanks for descriptive
   summaries and leave paired blank residuals undefined. Reusing one blank
   shift across groups gives dependent residuals.
5. **Review.** Report full-scope and include-only denominators and flag changes
   in descriptive summaries, without changing recorded QC actions. Retain
   jointly valid pairs when comparing sensitivity summaries. No inferential
   p-values, well bootstrap, separability threshold, preprocessing choice,
   policy fitting or model performance analysis is proposed. Disclose
   unresolved instrument settings, preparation dependencies and missing
   evidence before any next decision.

Expected technical-pair counts are computed as `C(n_g,2)` per nominal
group before integrity failures. The four review-status records in the proposed
scope are two Exp4 mixture wells and one reagent blank each on Exp5 and Exp7.

| Plate and role | Wells / groups / technical pairs | Include-only technical pairs |
| --- | ---: | ---: |
| Exp3 individuals | 70 / 18 / 103 | 103 |
| Exp3 Ce–ARS blank | 6 / 1 / 15 | 15 |
| Exp3 water blank | 3 / 1 / 3 | 3 |
| Exp4 mixture roles | 69 / 23 / 69 | 66 |
| Exp4 Ce–ARS blank | 4 / 1 / 6 | 6 |
| Exp5 acquisition individuals | 35 / 12 / 34 | 34 |
| Exp5 replacement mixture | 3 / 1 / 3 | 3 |
| Exp5 Ce–ARS blank | 6 / 1 / 15 | 10 |
| Exp7 complete mixture group | 3 / 1 / 3 | 3 |
| Exp7 Ce–ARS blank | 6 / 1 / 15 | 10 |

The diagnostics are descriptive project proposals. A prospective study needs
independent preparations nested within new batches, stock/lot and timeline
records, and a frozen evaluator disjoint from acquisition. Stage B and later
modeling require explicit approval.

## Sources and reproducibility

- Issue #50 with no additional comments at execution, D-026 and Notebook Entry
  055 at base `b36ec0d` define authority and constraints. D-010/D-012 and the
  charter distinguish the analytical tasks and preserve Raw controls.
- The registered private label master (Entry 033, `8c62774`) supplies per-plate
  sample types, composition cells, source roles, blank labels and QC flags.
  Only the five worksheets named Exp3 through Exp7 enter the audit. Package
  routing identifies those worksheets. Their text is stored inline. The reader
  stops if a selected cell requires the workbook-wide shared-string table.
  The full-workbook checksum
  recorded in the register is historical. This audit uses an optional local
  fingerprint of decoded allowlisted sheets and avoids a whole-file rehash.
- The tracked October reconciliation CSV and narrative at `55a4119` supply the
  historical condition and presence claims and review classifications used in
  cross-checks. Scope selection precedes CSV record parsing. Across the 480
  permitted plate locations there were zero condition-code or presence
  disagreements. The prior conflict and preparation records supply evidence
  beyond the master, without establishing independent chemical truth.
- D-016–020, [LOGO plan](PHASE_B_LOGO_PLAN.md) (`4bcf509`), [raw-label join](RAW_LABEL_JOIN_AUDIT.md)
  (`8beacea`), [fixed pilot](MEASURED_PILOT_RESULTS.md) (`cf0084f`), and Notebook
  Entries 017–026/032–034 support historical exclusions, grouping, roles and
  exposure. No prior model outputs were reanalyzed. No external literature was
  used for this inventory or the proposed QC design.

Run from the repository root with Python 3.13.13 and the standard library.
Set `ISSUE50_MASTER` locally to the registered workbook copy. Output contains
only aggregates and, with `--fingerprint`, an allowlisted metadata digest for
local provenance. Keep digest-bearing exports local.

```bash
python3 -m scripts.audit_dataset_feasibility \
  --master "${ISSUE50_MASTER:?Set ISSUE50_MASTER to the local label master}" \
  --reconciliation docs/audits/2026-10-22-reconciliation/per_well_discrepancies.csv \
  --fingerprint > /tmp/issue50-stage-a.json
```

[Notebook Entry 056](RESEARCH_LAB_NOTEBOOK.md#entry-056--2026-12-03--stage-a-dataset-feasibility-audit)
records verification and the review gate. Evidence consists of observed
metadata checks and cited historical records. No experimental output, model
score, new spectrum access or simulation was produced.

### Follow-up reproduction

Use Python 3.13.13 and the standard library. Set `ISSUE50_ARCHIVE` to the
authorized local archive root and `ISSUE50_OUTPUT` to a new, ignored or
owner-only local directory. The command verifies checksums for authorized
metadata inputs, reads no raw files and never opens the combined label
master. It finds documented source filenames through the local archive
checksum index, so no particular private directory layout is required.
Standard output is aggregate JSON. Keep the two generated
per-record files private.

```bash
python3 -m scripts.reconcile_stage_a_followup \
  --archive "${ISSUE50_ARCHIVE:?Set approved local archive}" \
  --reconciliation docs/audits/2026-10-22-reconciliation/per_well_discrepancies.csv \
  --private-output "${ISSUE50_OUTPUT:?Set new local output directory}"
python3 -m unittest discover -s tests -p test_audit_dataset_feasibility.py -v
python3 -m unittest discover -s tests -p test_stage_b_qc_scope.py -v
python3 -m unittest discover -s tests -p test_reconcile_stage_a_followup.py -v
python3 -m unittest discover -s tests -p test_research_notebook_gate.py -q
```

For an exact membership recheck, add `--verify-frozen` with the reviewed
private manifest path and use a new output directory. The
researcher's assignment defines the bounded follow-up. The Stage A review
explains the requested safeguards. [Assignment](https://github.com/batuzunoglu/scientific-experiment-selection/issues/50#issuecomment-7400958885) ·
[Review](https://github.com/batuzunoglu/scientific-experiment-selection/pull/51#pullrequestreview-6182558464)
The [October execution evidence](WELL_MAP_DISCREPANCIES.md#execution-changes-and-special-wells)
and [reconciliation review](DATASET_RECONCILIATION_REVIEW.md) distinguish
historical recorded QC action, derived recipe claims and source gaps.
No literature claims were used in the follow-up. See
[Entry 060](RESEARCH_LAB_NOTEBOOK.md#entry-060--2026-12-05--stage-a-follow-up)
for exact counts, test outcomes and the scientific gate.
