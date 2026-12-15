"""Render saved synthetic calibration summaries without executing selections."""
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from . import synthetic_calibration as sim


LABELS = {
    "uniform": "Uniform", "balanced": "Balanced", "higher_level": "Higher level",
    "residual_priority": "Residual priority", "uncertainty": "Uncertainty",
    "bayesian_design": "Bayesian design",
}
REGIME_LABELS = {
    "control": "Control", "intercept": "Intercept", "slope": "Slope",
    "matched_linear": "Matched linear", "common_shift": "Common shift",
    "heterogeneous": "Heterogeneous", "nonlinear_misspecification": "Nonlinear",
    "noisy_misspecification": "High noise", "pooled": "Equal-weight pooled",
}
STYLES = dict(zip(sim.POLICIES, (
    ("#555555", "-", "o"), ("#0072B2", "--", "s"), ("#009E73", ":", "v"),
    ("#8C4799", "-.", "^"), ("#D55E00", "--", "D"), ("#AD7E00", "-", "P"),
), strict=True))


def save(fig, root, name):
    fig.savefig(root / f"{name}.png", dpi=300)
    fig.savefig(root / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def format_budget_axis(ax):
    ax.set(xlim=(0, 12), xticks=range(0, 13, 2))
    ax.grid(alpha=0.22)
    ax.spines[["top", "right"]].set_visible(False)


def add_legend(fig, handles):
    fig.legend(handles, list(LABELS.values()), loc="outside lower center", ncols=3,
               frameon=False)


def curves_panel(lookup, regime, metric, ax):
    handles = []
    for policy, (color, style, marker) in STYLES.items():
        points = [lookup[regime, policy, str(k), metric] for k in range(13)]
        # Undefined slots stay gaps. Coverage probabilities are drawn on [0,1].
        y = [p["mean"] if p["mean"] is not None else float("nan") for p in points]
        line, = ax.plot(range(13), y, color=color, linestyle=style, marker=marker,
                        markersize=3.7, linewidth=1.45)
        handles.append(line)
    format_budget_axis(ax)
    return handles


def plot_curves(summary, out):
    lookup = {(p["regime"], p["policy"], p["window"], p["metric"]): p
              for p in summary["curves_and_windows"]}
    regimes = (*sim.REGIMES, "pooled")
    for metric in ("mae", "rmse"):
        fig, axes = plt.subplots(3, 3, figsize=(12, 8.8), layout="constrained")
        for ax, regime in zip(axes.flat, regimes, strict=True):
            handles = curves_panel(lookup, regime, metric, ax)
            ax.set_title(REGIME_LABELS[regime], loc="left", fontsize=10, fontweight="bold")
        fig.suptitle(f"Synthetic calibration error by budget · {metric.upper()}", fontsize=16)
        fig.supxlabel("Acquired reference preparations (one proxy unit each)")
        fig.supylabel(f"Mean {metric.upper()} (ppm)")
        add_legend(fig, handles)
        save(fig, out, f"{metric}-by-budget-and-regime")

    for name, metrics in {
        "deterioration": (
            ("mae_worse_baseline", "MAE above budget zero"),
            ("mae_worse_previous", "MAE above previous step"),
            ("rmse_worse_baseline", "RMSE above budget zero"),
            ("rmse_worse_previous", "RMSE above previous step"),
        ),
        "coverage-and-uncertainty": (
            ("coverage_95", "Empirical 95% predictive coverage"),
            ("mean_interval_width", "Mean predictive interval width (ppm)"),
            ("latent_variance", "Mean latent variance (ppm²)"),
            ("predictive_variance", "Mean predictive variance (ppm²)"),
        ),
    }.items():
        fig, axes = plt.subplots(2, 2, figsize=(10, 7.5), layout="constrained")
        for ax, (metric, title) in zip(axes.flat, metrics, strict=True):
            handles = curves_panel(lookup, "pooled", metric, ax)
            ax.set_title(title, loc="left", fontsize=10, fontweight="bold")
            if metric == "coverage_95":
                ax.axhline(0.95, color="black", linewidth=0.9, alpha=0.65)
                ax.set_ylim(0, 1.02)
            if "worse" in metric:
                ax.set_ylim(0, 1.02)
                ax.set_ylabel("Probability across runs")
        fig.suptitle(("Deterioration" if name == "deterioration" else "Coverage and uncertainty")
                     + " · equal-weight regime average", fontsize=15)
        fig.supxlabel("Acquired reference preparations (one proxy unit each)")
        add_legend(fig, handles)
        save(fig, out, name)


def plot_contrasts(summary, out):
    pairs = [p for p in summary["paired"] if p["metric"] == "mae"
             and p["window"] == "primary_1_11"]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7), layout="constrained")
    groups = dict.fromkeys((p["left"], p["right"]) for p in pairs)
    regimes = (*sim.REGIMES, "pooled")
    for ax, (left, right) in zip(axes.flat, groups, strict=True):
        values = {p["regime"]: p for p in pairs if (p["left"], p["right"]) == (left, right)}
        for j, regime in enumerate(regimes):
            p = values[regime]
            if p["n"]:
                ax.errorbar(p["mean"], j, xerr=p["mcse"], fmt="o", capsize=2.5,
                            color="#0072B2" if regime != "pooled" else "#9E3D00")
        ax.axvline(0, color="black", lw=0.85)
        ax.set(yticks=range(len(regimes)), yticklabels=[REGIME_LABELS[r] for r in regimes])
        ax.invert_yaxis()
        ax.grid(axis="x", alpha=0.22)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title(f"{LABELS[left]} minus {LABELS[right]}", fontsize=10, fontweight="bold")
    fig.suptitle("Synthetic paired MAE contrasts · budgets 1–11", fontsize=15)
    fig.supxlabel("Seed-paired difference ± 1 Monte Carlo standard error (ppm)")
    save(fig, out, "paired-regime-contrasts")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    summary = json.loads((args.results / "summary.json").read_text(encoding="utf-8"))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    plot_curves(summary, args.output_dir)
    plot_contrasts(summary, args.output_dir)


if __name__ == "__main__":
    main()
