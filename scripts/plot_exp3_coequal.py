"""Build public-safe Exp3 figure families and source tables from aggregate JSON."""
import argparse
import csv
from itertools import product
import json
from pathlib import Path

from scientific_experiment_selection.nes_protocol import ARMS, LEVELS, SPECIES

LABELS = {"A": "A  Raw / Full", "B": "B  Raw / Compact8", "C": "C  Area / Full",
          "D": "D  Area / Compact8", "mean": "Training mean"}
ARM_COLORS = ("#245d75", "#c46a33", "#397c64", "#795c94", "#66666b")


def csv_rows(path, rows, fields):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export_tables(data, target):
    arms = data["arms"]
    summary, identities, confusion, concentration = [], [], [], []
    for arm in ARMS:
        for task, result in arms[arm].items():
            metrics = result["metrics"] or {}
            summary.append({
                "arm": arm, "task": task, "status": result["status"],
                "expected_fits": result["planned_fits"], "completed_fits": result["completed_fits"],
                "scored_conditions": result["scored_conditions"], "scored_wells": result["scored_wells"],
                "failure": (result["failure"] or {}).get("kind"),
                **{name: metrics.get(name) for name in ("balanced_accuracy", "macro_f1", "mae_ppm", "rmse_ppm")},
            })
        if (metrics := arms[arm]["identity"]["metrics"]) is not None:
            identities.extend({"arm": arm, **row} for row in metrics["conditions"])
            confusion.extend({"arm": arm, "true_species": s, "predicted_species": p,
                              "condition_weight": metrics["confusion"][s][p]} for s, p in product(SPECIES, repeat=2))
    for arm in (*ARMS, "mean"):
        metrics = data["mean_reference"] if arm == "mean" else arms[arm]["concentration"]["metrics"]
        if metrics is None:
            continue
        for axis, rows in (("overall", {"all": metrics}), ("species", metrics["by_species"]),
                           ("nominal_ppm", metrics["by_nominal_ppm"])):
            concentration.extend({"arm": arm, "axis": axis, "level": level,
                                  **{k: row.get(k) for k in ("conditions", "mae_ppm", "rmse_ppm",
                                                            "mean_signed_error_ppm", "design")}}
                                 for level, row in rows.items())
        concentration.extend({
            "arm": arm, "axis": "condition", "level": f"{row['species']} {row['nominal_ppm']}",
            "conditions": 1, "mae_ppm": row["mae_ppm"], "rmse_ppm": row["mse_ppm2"] ** .5,
            "mean_signed_error_ppm": row["mean_signed_error_ppm"], "design": row["design"],
        } for row in metrics["condition_summaries"])
    csv_rows(target / "arm_summary.csv", summary, (
        "arm", "task", "status", "expected_fits", "completed_fits", "scored_conditions", "scored_wells",
        "failure", "balanced_accuracy", "macro_f1", "mae_ppm", "rmse_ppm"))
    csv_rows(target / "identity_conditions.csv", identities, ("arm", "species", "nominal_ppm", "wells", "accuracy"))
    csv_rows(target / "identity_confusion.csv", confusion, ("arm", "true_species", "predicted_species", "condition_weight"))
    csv_rows(target / "concentration_summaries.csv", concentration, (
        "arm", "axis", "level", "conditions", "mae_ppm", "rmse_ppm", "mean_signed_error_ppm", "design"))


def save_figure(fig, directory, stem):
    fig.savefig(directory / f"{stem}.pdf")
    fig.savefig(directory / f"{stem}.png", dpi=300)


def identity_plot(plt, data, target):
    import numpy as np

    fig, (ax, recall_ax) = plt.subplots(1, 2, figsize=(10.4, 4.0), width_ratios=(1, 1.4), layout="constrained")
    fig.suptitle("Exp3 · single-analyte identity", fontsize=15, fontweight="semibold")
    recalls = np.full((len(ARMS), len(SPECIES)), np.nan)
    ax.axvline(1/6, color="#68767f", ls=":", lw=1.2, label="Uniform chance (BA)")
    for pos, arm in enumerate(ARMS):
        result = data["arms"][arm]["identity"]
        metrics = result["metrics"]
        if metrics is None:
            ax.text(.04, pos, f"Incomplete ({result['completed_fits']}/18 fits)", va="center")
            continue
        ax.scatter(metrics["balanced_accuracy"], pos - .12, marker="o", c="#245d75",
                   label="Balanced accuracy" if pos == 0 else None)
        ax.scatter(metrics["macro_f1"], pos + .12, marker="s", c="#c46a33", label="Macro-F1" if pos == 0 else None)
        recalls[pos] = [metrics["recall"][species] for species in SPECIES]
    ax.set(xlim=(-.035, 1.04), xlabel="Condition-weighted score", title="A  Pooled out-of-fold scores")
    ax.set_yticks(range(len(ARMS)), [LABELS[a] for a in ARMS])
    ax.invert_yaxis()
    ax.legend(loc="lower right", fontsize=8)
    image = recall_ax.imshow(recalls, vmin=0, vmax=1, aspect="auto", cmap="Blues")
    for j, i in product(range(len(ARMS)), range(len(SPECIES))):
        value = recalls[j, i]
        recall_ax.text(i, j, "—" if np.isnan(value) else f"{value:.2f}", ha="center", va="center",
                       color="white" if value > .63 else "#203543", fontsize=8)
    recall_ax.set_xticks(range(len(SPECIES)), SPECIES, rotation=30, ha="right")
    recall_ax.set_yticks(range(len(ARMS)), ARMS)
    recall_ax.set(title="B  Recall by nominal species", xlabel="Three held-out conditions per species")
    fig.colorbar(image, ax=recall_ax, shrink=.82, label="Recall")
    save_figure(fig, target, "fig1_exp3_identity")
    plt.close(fig)


def concentration_plot(plt, data, target):
    fig, (ax, bias) = plt.subplots(1, 2, figsize=(10.4, 4.0), width_ratios=(1, 1.3), layout="constrained")
    fig.suptitle("Exp3 · concentration with nominal identity supplied", fontsize=15, fontweight="semibold")
    for pos, (arm, color) in enumerate(zip((*ARMS, "mean"), ARM_COLORS, strict=True)):
        reference = arm == "mean"
        result = {} if reference else data["arms"][arm]["concentration"]
        metrics = data["mean_reference"] if reference else result["metrics"]
        if metrics is None:
            ax.text(.02, pos, f"Incomplete ({result['completed_fits']}/18 fits)", va="center", transform=ax.get_yaxis_transform())
            continue
        ax.scatter(metrics["mae_ppm"], pos - .13, marker="o", c="#245d75", label="MAE" if reference else None)
        ax.scatter(metrics["rmse_ppm"], pos + .13, marker="s", c="#c46a33", label="RMSE" if reference else None)
        errors = [metrics["by_nominal_ppm"][str(n)]["mean_signed_error_ppm"] for n in LEVELS]
        bias.plot(range(3), errors, marker="o", color=color, ls=":" if reference else "-", label=arm if not reference else "Mean")
    ax.set(xlabel="Condition-equal error (ppm)", title="A  Pooled out-of-fold errors")
    ax.set_yticks(range(5), [LABELS[a] for a in (*ARMS, "mean")])
    ax.invert_yaxis()
    ax.legend(loc="upper right", fontsize=8)
    bias.axhline(0, color="#67737a", ls=":", lw=1)
    bias.set_xticks(range(3), ["5\nExtrapolation", "10\nInterpolation", "20\nExtrapolation"])
    bias.set(ylabel="Mean prediction − nominal (ppm)", title="B  Signed error by held-out level")
    bias.legend(ncol=3, fontsize=8)
    save_figure(fig, target, "fig2_exp3_concentration")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aggregate", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titleweight": "semibold"})
    data = json.loads(args.aggregate.read_text(encoding="utf-8"))
    args.output.mkdir()
    figures = args.output / "figures"
    figures.mkdir()
    export_tables(data, args.output)
    identity_plot(plt, data, figures)
    concentration_plot(plt, data, figures)


if __name__ == "__main__":
    main()
