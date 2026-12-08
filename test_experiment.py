import unittest
from contracts import validate
from experiment import run
from adapters.health import run_health

class TestIntegration(unittest.TestCase):
    def test_health_reference(self):
        self.assertAlmostEqual(run_health(0.95, 100), 0.85)
    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            validate((1.2, 100.0, 20.0), {"threshold":0.8,"iterations":10})
    def test_end_to_end(self):
        for name, expected_health, replacement, impact in [
            ("baseline", 0.85, False, 0), ("alternative", 0.75, True, 20)
        ]:
            r = run(f"experiments/{name}.json")
            self.assertAlmostEqual(r["health_index"], expected_health)
            self.assertEqual(r["replacement"], replacement)
            self.assertEqual(len(r["scores"]), 10)
            for score in r["scores"]:
                self.assertAlmostEqual(score, impact)
