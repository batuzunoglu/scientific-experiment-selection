"""Frozen Stage B descriptive calculations. No file access or model fitting."""
from collections import defaultdict
from itertools import combinations
from math import comb, fsum, hypot, isfinite, sqrt
from statistics import median

from scientific_experiment_selection.nes_protocol import ACQUISITION, SPECIES
from scientific_experiment_selection.spectral import GRID
from scripts.audit_dataset_feasibility import require

PAIR_COUNTS = {
    "exp3_same_level": 45,
    "exp3_same_species": 18,
    "exp3_exp5_acquisition": 12,
    "exp3_exp4_single_component": 6,
    "exp4_mixture": 253,
}
REAGENT = "Ce–ARS blank"


def raw_rms(left, right):
    return hypot(*(x - y for x, y in zip(left, right, strict=True))) / sqrt(len(GRID))


def spectrum_summary(values):
    return {
        "signed_area": fsum(left + right for left, right in zip(values, values[1:])),
        "baseline_mean": fsum(values[150:176]) / 26,
    }


def distribution(values):
    values = list(values)
    require(all(isfinite(value) for value in values), "A descriptive metric is not finite.")
    return {
        "count": len(values),
        "min": min(values, default=None),
        "median": median(values) if values else None,
        "max": max(values, default=None),
    }


def group_metrics(vectors):
    center = tuple(median(column) for column in zip(*vectors, strict=True)) if vectors else None
    return {
        "wells": len(vectors),
        "center": center,
        "repeatability": distribution(raw_rms(x, y) for x, y in combinations(vectors, 2)),
        **(spectrum_summary(center) if center is not None else {"signed_area": None, "baseline_mean": None}),
    }


def group_rollup(groups, technical_pairs):
    return {
        "expected_groups": len(groups),
        "wells": sum(g["wells"] for g in groups),
        "valid_center_groups": sum(g["center"] is not None for g in groups),
        "expected_technical_pairs": technical_pairs,
        "technical_pairs": sum(g["repeatability"]["count"] for g in groups),
        "valid_repeatability_groups": sum(g["repeatability"]["count"] > 0 for g in groups),
        "technical_pair_range": {
            "min": min((g["repeatability"]["min"] for g in groups if g["repeatability"]["count"]), default=None),
            "max": max((g["repeatability"]["max"] for g in groups if g["repeatability"]["count"]), default=None),
        },
        "within_group_distance": distribution(g["repeatability"]["median"] for g in groups
                                              if g["repeatability"]["median"] is not None),
        "signed_area": distribution(g["signed_area"] for g in groups if g["signed_area"] is not None),
        "baseline_mean": distribution(g["baseline_mean"] for g in groups if g["baseline_mean"] is not None),
    }


def contrast_pairs(keys, provenance):
    exp3 = sorted(key for key in keys if key[:2] == ("Exp3", "source individual"))
    exp4 = sorted(key for key in keys if key[:2] == ("Exp4", "mixture development"))
    exp3_pairs = list(combinations(exp3, 2))
    return {
        "exp3_same_level": [(a, b) for a, b in exp3_pairs if a[2].split("_")[1] == b[2].split("_")[1]],
        "exp3_same_species": [(a, b) for a, b in exp3_pairs if a[2].split("_")[0] == b[2].split("_")[0]],
        "exp3_exp5_acquisition": [(("Exp3", "source individual", c), ("Exp5", "acquisition individual", c))
                                   for c in ACQUISITION],
        "exp3_exp4_single_component": [
            (("Exp3", "source individual", f"{s}_10"),
             ("Exp4", "mixture development", provenance["exp4_single_component"][f"{s}_10"]))
            for s in SPECIES
        ],
        "exp4_mixture": list(combinations(exp4, 2)),
    }


def contrast(pairs, full, include):
    def distances(groups):
        return {
            (left, right): raw_rms(groups[left]["center"], groups[right]["center"])
            for left, right in pairs
            if groups[left]["center"] is not None and groups[right]["center"] is not None
        }

    def summarize(dist, groups):
        within = ([groups[pair[side]]["repeatability"]["median"] for pair in dist] for side in (0, 1))
        left, right = [distribution(v for v in values if v is not None) for values in within]
        return {"valid_pairs": len(dist), "distance": distribution(dist.values()),
                "left_within_group_median": left, "right_within_group_median": right}

    full_dist, include_dist = distances(full), distances(include)
    jointly_valid = full_dist.keys() & include_dist.keys()
    return {
        "expected_pairs": len(pairs),
        "full": summarize(full_dist, full),
        "include_only": summarize(include_dist, include),
        "paired_change": {
            "valid_pairs": len(jointly_valid),
            "distance": distribution(include_dist[key] - full_dist[key] for key in jointly_valid),
        },
    }


def reagent_contrast(pairs, sample_groups, blank_reference, evidence):
    raw, paired_raw, residual = [], [], []
    for left, right in pairs:
        a, b = sample_groups[left]["center"], sample_groups[right]["center"]
        if a is None or b is None:
            continue
        sample_shift = tuple(y - x for x, y in zip(a, b, strict=True))
        unchanged_raw = raw_rms(sample_shift, (0,) * len(GRID))
        raw.append(unchanged_raw)
        if left[2] not in evidence:
            continue
        refs = evidence[left[2]]
        blank_a, blank_b = (blank_reference[(key[0], REAGENT, refs[key[0]]["blank_condition"])]["center"]
                            for key in (left, right))
        if blank_a is not None and blank_b is not None:
            blank_shift = tuple(y - x for x, y in zip(blank_a, blank_b, strict=True))
            paired_raw.append(unchanged_raw)
            residual.append(raw_rms(sample_shift, blank_shift))
    return {
        "expected_pairs": len(pairs),
        "evidence_pairs": len(evidence),
        "supported_pairs": len(residual),
        "raw_no_blank": distribution(raw),
        "raw_on_supported_pairs": distribution(paired_raw),
        "residual": distribution(residual),
    }


def describe(manifest, spectra, provenance):
    """Summarize validated in-memory vectors, discarding well and condition IDs."""
    by_group = defaultdict(list)
    for plate, entry in manifest.items():
        require(set(spectra[plate]) == {r["well"] for r in entry["records"]},
                "Spectra and frozen membership differ.")
        for record in entry["records"]:
            values = spectra[plate][record["well"]]
            require(len(values) == len(GRID) and all(isfinite(x) for x in values), "Invalid selected vector.")
            by_group[(plate, record["role"], record["condition"])].append((record["qc"], values))

    full = {key: group_metrics([values for _, values in records]) for key, records in by_group.items()}
    include = {key: group_metrics([values for qc, values in records if qc == "include"])
               for key, records in by_group.items()}
    keys_by_role = defaultdict(list)
    for key in by_group:
        keys_by_role[key[:2]].append(key)
    groups = defaultdict(dict)
    for (plate, role), keys in keys_by_role.items():
        changes = (include[k]["repeatability"]["median"] - full[k]["repeatability"]["median"]
                   for k in keys if include[k]["repeatability"]["median"] is not None)
        groups[plate][role] = {
            "full": group_rollup([full[k] for k in keys], sum(comb(len(by_group[k]), 2) for k in keys)),
            "include_only": group_rollup([include[k] for k in keys],
                                         sum(comb(sum(qc == "include" for qc, _ in by_group[k]), 2) for k in keys)),
            "paired_repeatability_change": distribution(changes),
        }

    pairs = contrast_pairs(by_group.keys(), provenance)
    require({name: len(p) for name, p in pairs.items()} == PAIR_COUNTS, "Nominal contrast denominators changed.")
    for comparison in pairs.values():
        require(all(a in full and b in full for a, b in comparison), "A nominal comparison group is missing.")
    blank_pairs = pairs["exp3_exp5_acquisition"]
    return {
        "groups": dict(groups),
        "contrasts": {name: contrast(comparison, full, include) for name, comparison in pairs.items()},
        "matched_reagent_blank": reagent_contrast(blank_pairs, full, include, provenance["blank_matches"]),
        "matched_reagent_blank_include_only": reagent_contrast(blank_pairs, include, include,
                                                               provenance["blank_matches"]),
        # Documentary finding from the frozen Stage A proposal. No cross-plate
        # mixture spectra are compared and composition is not inferred here.
        "exact_cross_plate_mixture_matches": {"Exp4–Exp5": 0, "Exp4–Exp7": 0, "Exp5–Exp7": 0},
    }
