import json
import tempfile
import unittest
from pathlib import Path

from motor_study import study
from motor_study.core import PARTICIPANTS, POLICIES, TRUE_PARAMS


class MotorStudyTests(unittest.TestCase):
    def test_protocol_declares_synthetic_boundary_and_criterion(self):
        protocol = study.collect_protocol()
        self.assertEqual(protocol["pinned_simulation"]["participants"], PARTICIPANTS)
        self.assertEqual(
            protocol["pinned_simulation"]["true_population_params"],
            dict(zip(("a_fast", "b_fast", "a_slow", "b_slow"), TRUE_PARAMS)),
        )
        self.assertEqual(set(protocol["models"]), {"two_rate_state_space", "contextual_learner", "scoring", "known_recovery_criterion", "mechanism_distinction_rule"})
        self.assertIn("no human", " ".join(protocol["limitations"]))
        self.assertIn("No remote", protocol["release_boundary"])

    def test_generate_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "evidence"
            study.generate_all(target)
            analysis = json.loads((target / "analysis.json").read_text())
            results = json.loads((target / "results.json").read_text())
            trial_data = json.loads((target / "trial-data.json").read_text())
            gate = analysis["gate_checks"]
            self.assertTrue(gate["pilot_gate_satisfied"])
            self.assertTrue(gate["participant_split_disjoint"])
            self.assertTrue(gate["known_recovery_curve_reproduced"])
            self.assertTrue(gate["preregistered_recovery_criterion_met"])
            self.assertTrue(gate["contextual_parameter_recovery_exact"])
            self.assertTrue(gate["mechanism_distinguished"])
            self.assertTrue(gate["calibration_budget_respected"])
            self.assertTrue(gate["calibration_fixed_beats_none"])
            self.assertEqual(gate["participants"], len(trial_data["participants"]))
            self.assertEqual(set(results["calibration_simulation"]), set(POLICIES))
            old = study.EVIDENCE_DIR
            try:
                study.EVIDENCE_DIR = target
                result = study.verify_existing()
                self.assertTrue(result["ok"])
                self.assertEqual(result["replayed_files"], 5)
            finally:
                study.EVIDENCE_DIR = old


if __name__ == "__main__":
    unittest.main()
