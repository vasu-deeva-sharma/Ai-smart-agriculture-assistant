import unittest

from research.calibrated_gate import fit_temperature, gate_prediction, negative_log_likelihood


class CalibratedGateTests(unittest.TestCase):
    def test_temperature_scaling_lowers_nll_for_overconfident_logits(self):
        logits = [[9.0, 0.0], [0.2, 0.0]]
        labels = [1, 0]
        temperature = fit_temperature(logits, labels)
        self.assertGreater(temperature, 1.0)
        self.assertLess(negative_log_likelihood(logits, labels, temperature), negative_log_likelihood(logits, labels))

    def test_gate_abstains_with_top_two_candidates(self):
        result = gate_prediction([2.0, 1.0, 0.0], temperature=2.0, threshold=0.8)
        self.assertEqual(result["action"], "ask")
        self.assertIsNone(result["class_index"])
        self.assertEqual(result["candidate_indices"], [0, 1])

    def test_gate_advises_when_threshold_is_zero(self):
        result = gate_prediction([1.0, 1.0], temperature=1.0, threshold=0.0)
        self.assertEqual(result["action"], "advise")
        self.assertEqual(result["class_index"], 0)

    def test_temperature_must_be_positive(self):
        with self.assertRaises(ValueError):
            gate_prediction([1.0, 0.0], temperature=0, threshold=0.5)

    def test_labels_must_match_logits(self):
        with self.assertRaises(ValueError):
            fit_temperature([[1.0, 0.0]], [2])


if __name__ == "__main__":
    unittest.main()
