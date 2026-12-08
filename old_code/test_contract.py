"""Run after prepare.py. Validation tests without executing the simulator."""
import copy
import json
import unittest
from pathlib import Path
from proposed import validate_config, MocaAdapter

class ContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.valid = json.loads(Path("experiment.json").read_text())

    def test_valid(self):
        validate_config(self.valid)
        MocaAdapter().validate_interface(self.valid)

    def test_invalid_inputs(self):
        for key, value in [("iterations",0),("iterations","100"),("seed",-1),
                           ("amount",0),("model","unknown"),("method","incorrect"),("run_parallel",True)]:
            with self.subTest(key=key,value=value):
                c = copy.deepcopy(self.valid)
                c[key] = value
                with self.assertRaises(ValueError):
                    validate_config(c)

    def test_unit_and_method_mismatch(self):
        for key, value in [("demand_unit","invalid-unit"),("impact_unit","invalid-unit"),("method",["invalid","method"])]:
            with self.subTest(key=key):
                c = copy.deepcopy(self.valid)
                c[key] = value
                with self.assertRaises(ValueError):
                    MocaAdapter().validate_interface(c)

if __name__ == "__main__":
    unittest.main()
