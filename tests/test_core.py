import math
import unittest

from motor_study.core import (
    CALIBRATION_BUDGET,
    DEV_PARTICIPANTS,
    PARTICIPANTS,
    POLICIES,
    TRIALS,
    TRUE_PARAMS,
    evaluate_model,
    fit_model,
    known_recovery_curve,
    make_participants,
    model_predict,
    recovery_half_life,
    simulate_calibration,
)


class MotorCoreTests(unittest.TestCase):
    def test_participants_pinned_split_and_determinism(self):
        first = make_participants()
        second = make_participants()
        self.assertEqual(first, second)
        self.assertEqual(len(first), PARTICIPANTS)
        dev = [p for p in first if p["split"] == "development"]
        held = [p for p in first if p["split"] == "held_out"]
        self.assertEqual(len(dev), DEV_PARTICIPANTS)
        self.assertEqual(len(held), PARTICIPANTS - DEV_PARTICIPANTS)
        self.assertTrue({p["participant_id"] for p in dev}.isdisjoint({p["participant_id"] for p in held}))
        for participant in first:
            self.assertEqual(len(participant["cues"]), TRIALS)
            self.assertEqual(len(participant["observed_errors"]), TRIALS)
            self.assertTrue(all(math.isfinite(value) for value in participant["observed_errors"]))
            self.assertTrue(all(cue in ("A", "B") for cue in participant["cues"]))
        self.assertTrue(any(p["params"] != list(TRUE_PARAMS) for p in held))

    def test_known_recovery_curve_and_preregistered_criterion(self):
        known = known_recovery_curve()
        self.assertTrue(known["checks"]["two_rate_reproduces_reference"])
        self.assertTrue(known["checks"]["contextual_reproduces_reference"])
        self.assertTrue(known["checks"]["known_recovery_curve_reproduced"])
        self.assertTrue(known["checks"]["preregistered_recovery_criterion_met"])
        self.assertEqual(known["checks"], known_recovery_curve()["checks"])
        self.assertLess(known["two_rate_max_abs_diff"], 1e-9)
        self.assertGreaterEqual(known["first_washout_abs_error"], 5.0)
        self.assertLessEqual(known["half_recovery_trials"], 10)

    def test_recovery_half_life_helper(self):
        curve = [0.0, 0.0, 10.0, 8.0, 4.0, 2.0]
        self.assertEqual(recovery_half_life(curve, start_index=2), 2)
        self.assertEqual(recovery_half_life([0.0, 0.0, 0.0], start_index=0), 0)
        self.assertEqual(recovery_half_life([0.0, 10.0, 9.0, 8.0], start_index=1), 3)

    def test_fit_and_held_out_model_comparison(self):
        participants = make_participants()
        development = [p for p in participants if p["split"] == "development"]
        held_out = [p for p in participants if p["split"] == "held_out"]
        fit_two = fit_model(development, contextual=False)
        fit_contextual = fit_model(development, contextual=True)
        self.assertEqual(tuple(fit_contextual["params"]), TRUE_PARAMS)
        self.assertNotEqual(tuple(fit_two["params"]), TRUE_PARAMS)
        eval_two = evaluate_model(held_out, fit_two["params"], contextual=False)
        eval_contextual = evaluate_model(held_out, fit_contextual["params"], contextual=True)
        self.assertLess(eval_contextual["held_out_mse"] * 4, eval_two["held_out_mse"])
        self.assertLess(eval_contextual["switch_trial_mse"] * 4, eval_two["switch_trial_mse"])
        for key in ("held_out_mse", "switch_trial_mse", "aftereffect_abs_error", "washout_mae"):
            self.assertTrue(math.isfinite(eval_contextual[key]))
            self.assertTrue(math.isfinite(eval_two[key]))
        self.assertEqual(fit_two, fit_model(development, contextual=False))

    def test_calibration_policies_equal_budget_and_effect(self):
        participants = make_participants()
        held_out = [p for p in participants if p["split"] == "held_out"]
        results = {
            policy: simulate_calibration(held_out, TRUE_PARAMS, policy) for policy in POLICIES
        }
        self.assertEqual(results["no_calibration"]["max_reports_used"], 0)
        self.assertEqual(results["fixed_schedule"]["max_reports_used"], CALIBRATION_BUDGET)
        self.assertLessEqual(results["active_large_error"]["max_reports_used"], CALIBRATION_BUDGET)
        self.assertTrue(all(row["participants"] == len(held_out) for row in results.values()))
        self.assertLess(
            results["fixed_schedule"]["post_baseline_mse"],
            results["no_calibration"]["post_baseline_mse"],
        )
        self.assertEqual(results["fixed_schedule"], simulate_calibration(held_out, TRUE_PARAMS, "fixed_schedule"))
        with self.assertRaises(ValueError):
            simulate_calibration(held_out, TRUE_PARAMS, "unknown")
        predictions = model_predict(held_out[0], TRUE_PARAMS, contextual=True)
        self.assertEqual(len(predictions), TRIALS)


if __name__ == "__main__":
    unittest.main()
