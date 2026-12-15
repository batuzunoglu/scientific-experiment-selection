# Scientific Experiment Selection

**Project status (2026-12-15).** Phase 1 coequal baselines and the bounded Exp3/Exp5 transfer diagnostic are archived. The reviewed one-reference and Phase 2 sequential replays (Issues #9 and #11) are integrated and closed. Both use historically exposed Exp5 calibration estimates. Issue #13's frozen six-policy synthetic calibration benchmark and Issue #14's independent review are archived in merged private PRs #15 and #16; reviewed public-safe code and records are authorized for canonical integration, subject to final checks. The results are synthetic, and further method selection is pending. The prospective plate remains deferred. [Current state](docs/CURRENT_STATE.md) · [Merged Issue #9 documentation](https://github.com/batuzunoglu/scientific-experiment-selection/pull/63) · [Merged Issue #11 documentation](https://github.com/batuzunoglu/scientific-experiment-selection/pull/64).

## Research objective

Develop and evaluate cost-aware methods that select a small number of useful experiments to improve or verify ML predictions under laboratory/batch changes. The first testbed is Ce–ARS UV–Vis spectroscopy for PFAS detection. This is an ongoing research project, not a validated autonomous laboratory system.

The approved long-term [research charter](docs/PROJECT_CHARTER.md) includes conventional experiment-selection baselines, Bayesian/active-learning approaches, numerical reinforcement learning, SLM/tool-using scientific agents, and eventual prospective laboratory validation. These later methods are research goals, not completed capabilities.

## What has been implemented

- **Data/provenance and grouped evaluation:** Audited historical Exp3/Exp5 label-to-spectrum joins and a deterministic Exp3 18-fold leave-one-condition-group-out (LOGO) plan. Historical chemical labels remain provisional, and same-solution technical wells are kept together.
- **Experiment-selection engine:** Seeded Random and deterministic nominal factor-level **coverage** (a simple DoE baseline, **not** optimal statistical design), one whole prepared condition per acquisition, explicit unit proxy budget, one-time outcome revelation, disjoint evaluation groups and leakage-checking synthetic tests.
- **Logistic Regression:** A pinned, condition-equal-weighted, training-only-scaled binary TFA vs non-TFA baseline. Four fixed spectral representations: A Raw/Full (176), B Raw/Compact8 (8), C Area/Full (176), D Area/Compact8 (8). No Ce–ARS blank subtraction or 650–700 nm offset correction was performed in the measured pilot.
- **Synthetic Adaptive Selection V1.** The selector shifts each candidate's Raw/Full source prototype by the mean target-minus-source residual across acquired conditions. It ranks hypothetical spectra by the fixed Logistic Regression model's negative log probability of the nominal class. The learner refits only on source and acquired observations. [Protocol](docs/RESEARCH_LAB_NOTEBOOK.md#entry-041--2026-12-01--paper-ready-mathematical-specification-of-the-proposed-v1-adaptive-selector)
- **Retrospective measured Exp3 → Exp5 pilot:** 70 Exp3 training wells in 18 conditions, 35 Exp5 acquisition wells in 12 conditions, and 18 Exp5 fixed evaluation wells in six conditions, with the approved D6/D7/B7 exclusions. Four representations × (Random seeds 7/11/19 + coverage) yielded 16 trajectories, 208 fit checkpoints and 624 public aggregate scores. Costs are *proxy condition units*, not measured money or laboratory time.
- **Reproducible reporting:** Condition-aware Balanced Accuracy, TFA sensitivity and specificity at every budget 0–12; 300 dpi PNG/vector PDF plots, complete public aggregate CSV/JSON and figure notes, synthetic tests and CI workflows. The original raw workbooks, per-well predictions, fitted models and other private run artifacts are not published.

## Measured pilot observations (historical, not a new run)

| Representation | Balanced Accuracy, 0 → 12 acquired conditions | TFA sensitivity, 0 → 12 |
| --- | --- | --- |
| A Raw/Full | 0.933333 → 0.833333 | 1.000000 → 0.666667 |
| B Raw/Compact8 | 0.500000 → 0.500000 | 0 throughout |
| C Area/Full | 0.900000 → 0.600000 | 1.000000 → 0.333333 |
| D Area/Compact8 | 0.500000 → 0.500000 | 0 throughout |

Acquiring more conditions did **not** consistently improve fixed Exp5 performance. Exp5 was exposed in historical development and is not a pristine external holdout. The evaluator has only **one positive prepared condition** (TFA 10 ppm, three related technical wells), so sensitivity/BA estimates are fragile. Historical sample chemistry remains provisionally labeled. No selector superiority, causal Compact8 diagnosis, prospective benefit or unseen-batch generalization is established.

Details: [measured pilot results](docs/MEASURED_PILOT_RESULTS.md), [figure/method notes](docs/MEASURED_PILOT_FIGURE_NOTES.md), [figures](docs/figures/measured_pilot/), [aggregate JSON](docs/results/exp3-exp5-nes-2026-11-09-aggregate.json), and merged [PR #37](https://github.com/batuzunoglu/scientific-experiment-selection/pull/37).

## Current research direction and pending decisions

**Historical direction (D-021).** Logistic Regression was retained for the initial binary pilot. D-034/D-035 returned to the charter's coequal Phase 1 analytical objectives. No universal representation or learner winner established. [Issue #36](https://github.com/batuzunoglu/scientific-experiment-selection/issues/36)

**First adaptive benchmark (D-022, 2026-12-01).** Adaptive V1, Random (seeds 7, 11, 19), and DoE/Coverage all reached 1.000 balanced accuracy, TFA sensitivity, and specificity at every budget from 0 to 12. This synthetic fixture has one positive held-out condition, and the ceiling at budget zero leaves no room to distinguish policy performance. [Issue #39](https://github.com/batuzunoglu/scientific-experiment-selection/issues/39) · [Run record](docs/EXPERIMENT_TEMPLATE.md#run-record--synthetic-adaptive-selection-v1-2026-12-01) · [Full results](docs/results/adaptive-v1-synthetic.json) · [Performance-versus-budget plots](docs/figures/adaptive_v1/performance-versus-budget.png)

**Multi-scenario synthetic benchmark (D-023, 2026-12-01).** The full run completed 475 trajectories and 6,175 model checkpoints across 19 regimes and five paired scenario seeds. Adaptive V1 improved mean budget-averaged balanced accuracy relative to Random and Coverage in the moderate and strong analyte-dependent and combined regimes. The policies tied in 15 regimes, including 14 with perfect scores at all budgets. Strong combined stress produced early specificity failures and a final mean balanced accuracy of 0.731 for all policies. The evaluator used independent preparations within each synthetic target batch. [Issue #41](https://github.com/batuzunoglu/scientific-experiment-selection/issues/41) · [Methods and results](docs/RESEARCH_LAB_NOTEBOOK.md#entry-045--2026-12-01--issue-41-implementation-and-pre-evaluation-freeze) · [Run record](docs/EXPERIMENT_TEMPLATE.md#run-record--multi-scenario-synthetic-benchmark-issue-41-2026-12-01) · [Results and plots](docs/figures/multi_scenario/) · [Numerical exports](docs/results/multi_scenario/)

**Adaptive V1 ablation (D-025, 2026-12-02).** The fixed exposed grid yielded 760 trajectories and 9,880 checkpoints, with exact reproduction of all 475 Issue #41 trajectories. TFA-first + Coverage improved full-window mean BA over Coverage by 4.350 percentage points, essentially matching V1 across the grid. V1’s comparison with Updated LR / Zero Shift varied by regime. The results support exploratory mechanism diagnosis on simulated spectra. [Issue #45](https://github.com/batuzunoglu/scientific-experiment-selection/issues/45) · [Run record](docs/EXPERIMENT_TEMPLATE.md#run-record--adaptive-v1-ablation-issue-45-2026-12-02) · [Exports](docs/results/adaptive_ablation/) · [Figures](docs/figures/adaptive_ablation/)

**Data exposure update (D-037):** Exp8 was evaluated in a researcher-requested exploratory study and is no longer an untouched holdout. Do not use it for further method development. Exp5 is historically exposed and cannot be made pristine by refitting. See the [exploratory research record](docs/COORDINATOR_EXPLORATORY_RESULTS.md) and current scoped diagnostic. Any future validation must distinguish held-out group results, genuinely independent preparations and new batches.

## Run available synthetic checks / reproduce public figures

From the repository root after installing the project environment (see `uv.lock` and optional pinned requirements):

```bash
uv sync --locked
uv run python -m scientific_experiment_selection doctor
uv run python -m unittest discover -s tests -v
uv run python -m scientific_experiment_selection.selection_demo --seed 7 --budget 3
```

The synthetic selection demo uses fabricated data and is **not** a real experiment or measured result. To reproduce the existing **public-aggregate-only** figures, install `requirements/figures.txt` and run `scripts/plot_measured_pilot_results.py`; see the [figure/method notes](docs/MEASURED_PILOT_FIGURE_NOTES.md). Do not run a private measured-data fit without a separate approved protocol.

Reproduce the V1 synthetic comparison and plots from the repository root
using the pinned Logistic Regression and figure dependencies. The command
without `--plot` requires only the Logistic Regression dependencies.

```bash
uv pip install --python .venv/bin/python -r requirements/logistic.txt -r requirements/figures.txt
MPLCONFIGDIR=/tmp/nes-v1-matplotlib .venv/bin/python -m scientific_experiment_selection.adaptive_benchmark \
  --plot /tmp/adaptive-v1-performance-versus-budget.png > /tmp/adaptive-v1-synthetic.json
.venv/bin/python -m unittest discover -s tests -p test_adaptive_selection.py -v
```

Reproduce Issue #41 with the same pinned dependencies. The protocol command prints the frozen settings without fitting. The plot command reads the aggregate results without rerunning the models.

```bash
.venv/bin/python -m scientific_experiment_selection.multi_scenario_benchmark --protocol
.venv/bin/python -m scientific_experiment_selection.multi_scenario_benchmark --output-dir /tmp/nes-41/results
MPLCONFIGDIR=/tmp/nes-41-mpl .venv/bin/python -m scientific_experiment_selection.multi_scenario_plots \
  --results /tmp/nes-41/results --output-dir /tmp/nes-41/figures
```

Reproduce Issue #45 from the repository root with the same pins. The ablation command checks the published Issue #41 evidence before evaluating the fixed grid.

```bash
.venv/bin/python -m scientific_experiment_selection.ablation_benchmark --protocol
.venv/bin/python -m scientific_experiment_selection.ablation_benchmark --output-dir /tmp/nes-45/results
MPLCONFIGDIR=/tmp/nes-45-mpl .venv/bin/python -m scientific_experiment_selection.ablation_plots \
  --results /tmp/nes-45/results --output-dir /tmp/nes-45/figures
```

Issue #13's [synthetic calibration method](docs/SYNTHETIC_CALIBRATION_BENCHMARK.md) and [experiment record](docs/EXPERIMENT_TEMPLATE.md#run-record--synthetic-calibration-benchmark-issue-13) provide the frozen protocol, matched policies and archived evidence. The protocol can be inspected without generating scenario seeds.

## Project records

- [Current research state](docs/CURRENT_STATE.md) and [notebook navigation](docs/NOTEBOOK_INDEX.md): compact starting context and targeted retrieval for agents; the complete historical records remain authoritative.

- [Research charter](docs/PROJECT_CHARTER.md), [decisions](docs/DECISIONS.md), and the append-only [research notebook](docs/RESEARCH_LAB_NOTEBOOK.md)
- [Handoff checkpoints](docs/HANDOFF.md) and [agent workflow](docs/AGENT_WORKFLOW.md)
- [Dataset reconciliation and limitations](docs/DATASET_RECONCILIATION_REVIEW.md), [Exp3 LOGO protocol](docs/PHASE_B_LOGO_PLAN.md)
- [Synthetic experiment-selection specification](docs/SELECTION_MVP.md) and [Logistic Regression NES protocol](docs/SYNTHETIC_LOGISTIC_NES.md)

## Research integrity

Never present synthetic outputs as laboratory measurements or provisional labels as independently verified chemistry. Never choose a policy by tuning against an evaluator. Exp8 is already exposed and remains excluded from further model/selector development; protect genuinely new final test data. Keep original raw files unchanged and private; document permissions and provenance before publishing. Scientific/methodological changes require a dated notebook entry, researcher review and a scoped PR rather than direct pushes to `main`.
