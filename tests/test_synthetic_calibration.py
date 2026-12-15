"""Fabricated fixtures only. Never use the Issue #13 reserved benchmark seeds."""
import csv
from dataclasses import FrozenInstanceError, replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from scientific_experiment_selection import calibration_audit as audit
    from scientific_experiment_selection import calibration_benchmark as bench
    from scientific_experiment_selection import synthetic_calibration as sim


@unittest.skipIf(np is None, "NumPy required")
class SyntheticCalibrationTests(unittest.TestCase):
    def setUp(self):
        self.scenario, self.manifest = sim.generate_scenario("matched_linear", 43)

    def run_trajectory(self, policy, scenario=None, tie_seed=7):
        return bench.trajectory(scenario or self.scenario, {
            "regime": "fabricated", "seed": 43, "policy": policy, "tie_seed": tie_seed,
        })

    def test_sequential_matches_batch_and_permuted_order(self):
        observations = [(-0.5, -8.0), (1.0, 3.5)]
        mean, covariance = audit.batch_posterior(observations)
        for order in (observations, observations[::-1]):
            post = sim.Posterior()
            for x, y in order:
                post = post.update(x, y)
                cov = np.array([[post.var_intercept, post.covariance],
                                [post.covariance, post.var_slope]])
                self.assertTrue(np.isfinite(cov).all())
                self.assertGreaterEqual(np.linalg.eigvalsh(cov).min(), 0.0)
            np.testing.assert_allclose([post.intercept, post.slope], mean, atol=1e-12, rtol=0)
            np.testing.assert_allclose(cov, covariance, atol=1e-12, rtol=0)

    def test_utility_is_direct_integrated_covariance_reduction(self):
        for post in (sim.Posterior(), sim.Posterior().update(-0.5, 7.0)):
            for x in sim.TARGET_X:
                updated = post.update(x, -100.0)
                direct = sum(post.variance(t) - updated.variance(t) for t in sim.TARGET_X) / 18
                self.assertAlmostEqual(direct, post.utility(x), places=13)
                self.assertGreater(post.utility(x), 0)

    def test_prior_policies_choose_distinct_levels(self):
        state = sim.initial_state()
        al = sim.select("uncertainty", state, sim.rng_for(43, 3, 7))
        bayesian = sim.select("bayesian_design", state, sim.rng_for(43, 3, 7))
        self.assertEqual({d.level for d in al.eligible}, {20})
        self.assertEqual({d.level for d in bayesian.eligible}, {10})
        self.assertAlmostEqual(al.score, 5.0)
        self.assertAlmostEqual(bayesian.score, 48 / (18 * 4.25))
        self.assertEqual(tuple(sorted(d.group_id for d in bayesian.eligible)),
                         tuple(d.group_id for d in bayesian.eligible))

    def test_scenario_roles_and_exact_stream_layout(self):
        s, m = sim.generate_scenario("matched_linear", 43)
        self.assertEqual(s, self.scenario)
        self.assertEqual(m, self.manifest)
        self.assertEqual(len(s.candidate_outcomes), 12)
        self.assertEqual(len(s.evaluator), 36)
        self.assertTrue({o.group_id for o in s.candidate_outcomes}.isdisjoint(
            o.group_id for o in s.evaluator))
        np.testing.assert_array_equal(m["candidate_standard_normals"],
            np.random.Generator(np.random.PCG64(np.random.SeedSequence([20261214, 43, 1])))
            .standard_normal(12))
        np.testing.assert_array_equal(m["evaluator_standard_normals"],
            np.random.Generator(np.random.PCG64(np.random.SeedSequence([20261214, 43, 2])))
            .standard_normal(36))
        _, other = sim.generate_scenario("noisy_misspecification", 43)
        for field in ("latent", "candidate", "evaluator"):
            self.assertEqual(m[f"{field}_standard_normals"], other[f"{field}_standard_normals"])
        self.assertNotEqual(m["candidate_standard_normals"], m["evaluator_standard_normals"][:12])
        self.assertEqual(m["intercepts"], other["intercepts"])
        self.assertEqual(m["slopes"], other["slopes"])
        audit.validate_manifest(m)
        self.assertNotIn(43, sim.BENCHMARK_SEEDS)

    def test_state_and_oracle_boundaries(self):
        state = sim.initial_state()
        oracle = sim.make_oracle(self.scenario)
        design = state.remaining[0]
        with self.assertRaises(FrozenInstanceError):
            state.remaining = ()
        with self.assertRaises(ValueError):
            oracle.reveal(self.scenario.evaluator[0].group_id)
        obs = oracle.reveal(design.group_id)
        next_state = sim.apply_observation(state, obs)
        self.assertEqual(next_state.budget.spent, 1)
        self.assertEqual(next_state.acquired, (obs,))
        self.assertEqual(len(state.remaining), 12)
        self.assertNotIn(design, next_state.remaining)
        with self.assertRaises(ValueError):
            oracle.reveal(design.group_id)
        with self.assertRaises(ValueError):
            sim.apply_observation(next_state, obs)

    def test_hidden_outcomes_and_evaluator_noninterference(self):
        s = self.scenario
        eval_changed = replace(s, evaluator=tuple(replace(o, residual=o.residual + 500)
                                                  for o in s.evaluator))
        cand_changed = replace(s, candidate_outcomes=tuple(
            replace(o, residual=i * 100.0) for i, o in enumerate(s.candidate_outcomes)
        ))
        for policy in sim.POLICIES:
            _, checkpoints, original, _, _ = self.run_trajectory(policy)
            _, changed_checkpoints, evaluator, _, _ = self.run_trajectory(policy, eval_changed)
            _, _, candidate, _, _ = self.run_trajectory(policy, cand_changed)
            self.assertEqual(original["action_order"], evaluator["action_order"])
            self.assertNotEqual(checkpoints[-1]["mae"], changed_checkpoints[-1]["mae"])
            prefix = 6 if policy == "residual_priority" else 12
            self.assertEqual(original["action_order"].split("|")[:prefix],
                             candidate["action_order"].split("|")[:prefix])

    def test_first_pass_equality_then_residual_adaptation(self):
        first = self.run_trajectory("balanced")[4][6]
        original = sim.select("residual_priority", first, sim.rng_for(43, 3, 11))
        altered_design = next(o.design for o in first.acquired
                              if o.design.species != original.design.species)
        acquired = tuple(replace(o, residual=500) if o.design == altered_design else o
                         for o in first.acquired)
        altered = replace(first, acquired=acquired)
        candidate = sim.select("residual_priority", altered, sim.rng_for(43, 3, 11))
        self.assertEqual(candidate.design.species, altered_design.species)
        for tie_seed in sim.TIE_SEEDS:
            balanced = self.run_trajectory("balanced", tie_seed=tie_seed)
            adapted = self.run_trajectory("residual_priority", tie_seed=tie_seed)
            self.assertEqual(balanced[4][6], adapted[4][6])

    def test_endpoints_and_full_budget(self):
        reference = None
        for policy in sim.POLICIES:
            actions, checkpoints, row, failures, states = self.run_trajectory(policy)
            self.assertEqual(row["completed_actions"], 12)
            self.assertEqual(row["valid_checkpoints"], 13)
            self.assertFalse(failures)
            self.assertEqual(len(set(a["candidate_id"] for a in actions)), 12)
            self.assertEqual([s.budget.spent for s in states], list(range(13)))
            self.assertEqual([p["budget"] for p in checkpoints], list(range(13)))
            self.assertIsNone(checkpoints[0]["mae_worse_previous"])
            self.assertEqual(checkpoints[0]["mae_worse_baseline"], 0)
            if reference is None:
                reference = states[0], states[-1]
            for match, actual in zip(reference, (states[0], states[-1])):
                self.assertLessEqual(bench.compare_states(match, actual, self.scenario.evaluator), 1e-12)
            self.assertEqual(self.run_trajectory(policy)[2], row)

    def test_coverage_and_deterioration_definitions(self):
        s = sim.score(sim.PRIOR, self.scenario)
        self.assertEqual(s["predictive_variance"] - s["latent_variance"], .25)
        self.assertAlmostEqual(s["mae"], np.mean(np.abs(self.manifest["evaluator_residuals"])))
        self.assertEqual(s["working_expected_coverage_95"], .95)
        self.assertTrue(0 <= s["generating_expected_coverage_95"] <= 1)
        control, _ = sim.generate_scenario("control", 43)
        self.assertGreater(sim.score(sim.PRIOR, control)["generating_expected_coverage_95"], .95)
        self.assertEqual(bench.worse(1 + 1e-13, 1), 0)
        self.assertEqual(bench.worse(1 + 1e-11, 1), 1)

    def test_injected_invalid_action_preserves_missing_slots(self):
        initial = sim.initial_state()
        with patch.object(sim, "select", return_value=sim.Decision(initial.remaining[0], (), None)):
            actions, checkpoints, row, failures, _ = self.run_trajectory("uniform")
        self.assertEqual(row["invalid_actions"], 1)
        self.assertEqual(row["status"], "incomplete")
        self.assertEqual(failures[0]["stage"], "select")
        self.assertEqual(actions[0]["status"], "failed")
        self.assertEqual(actions[1]["status"], "unavailable")
        self.assertEqual(checkpoints[0]["status"], "complete")
        self.assertEqual(checkpoints[-1]["status"], "unavailable")
        self.assertIsNone(row["primary_1_11_mae"])

    def test_exports_have_stable_headers_and_verify_fabricated_rows(self):
        actions, checkpoints, row, _, _ = self.run_trajectory("uncertainty")
        with TemporaryDirectory() as tmp:
            for name, rows, fields in (
                ("actions", actions, bench.ACTION_FIELDS),
                ("checkpoints", checkpoints, bench.CHECKPOINT_FIELDS),
                ("trajectories", [row], bench.TRAJECTORY_FIELDS),
            ):
                path = Path(tmp) / f"{name}.csv"
                bench.write_csv(path, rows, fields)
                with path.open(newline="", encoding="utf-8") as handle:
                    self.assertEqual(tuple(next(csv.reader(handle))), fields)
            actions = list(audit.load_csv(Path(tmp) / "actions.csv", bench.ACTION_FIELDS))
            checks = list(audit.load_csv(Path(tmp) / "checkpoints.csv", bench.CHECKPOINT_FIELDS))
            trajectory, = audit.load_csv(Path(tmp) / "trajectories.csv", bench.TRAJECTORY_FIELDS)
            order, endpoints = audit.audit_trajectory(trajectory, actions, checks, self.manifest)
            self.assertEqual(len(order), 12)
            self.assertEqual(len(endpoints), 2)

    def test_paired_aggregation_averages_orders_and_regimes_within_seed(self):
        rows = []
        for regime in ("fixture_a", "fixture_b"):
            for seed in (43, 44):
                for i, tie in enumerate(sim.TIE_SEEDS):
                    for policy in sim.POLICIES:
                        offset = (2 * (seed - 42) if regime == "fixture_a" else 0)
                        value = i + (offset if policy == "uncertainty" else 0)
                        rows.append({"regime": regime, "seed": seed, "tie_seed": tie,
                                     "policy": policy, "primary_1_11_mae": value})
        regimes, seeds = ("fixture_a", "fixture_b"), (43, 44)
        _, contrasts, pairs = bench.summarize([], rows, regimes, seeds)
        selected = [p for p in contrasts if p["left"] == "uncertainty" and p["right"] == "uniform"
                    and p["regime"] == "pooled" and p["metric"] == "mae"
                    and p["window"] == "primary_1_11"]
        p, = selected
        self.assertEqual(p["mean"], 1.5)
        self.assertEqual(p["n"], 2)
        self.assertAlmostEqual(p["mcse"], .5)
        self.assertTrue(any(p["status"] == "undefined" for p in pairs))
        _, contrasts, _ = bench.summarize([], rows[1:], regimes, seeds)
        p, = [p for p in contrasts if p["left"] == "uncertainty" and p["right"] == "uniform"
              and p["regime"] == "pooled" and p["metric"] == "mae"
              and p["window"] == "primary_1_11"]
        self.assertEqual(p["n"], 1)
        self.assertEqual(p["mean"], 2)
        self.assertIsNone(p["mcse"])
