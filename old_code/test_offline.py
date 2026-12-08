"""Pure-Python tests for demonstrator infrastructure, not native numerical validation."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from proposed import validate_config
from compare import compare

CONFIG={"model":"moca","project":"moca_test_project","database":"foreground","activity":"fg_activity_0",
        "amount":1,"demand_unit":"kg","method":["example","climate change"],"impact_unit":"kg CO2-eq",
        "iterations":2,"seed":42,"run_parallel":False}

class OfflineTests(unittest.TestCase):
    def test_valid_configuration(self):
        validate_config(CONFIG)

    def test_invalid_configuration(self):
        for key,val in [("iterations",0),("iterations","2"),("seed",-1),("amount",0),("model","bad"),
                        ("method","bad"),("run_parallel",True),("project","production"),("database","other")]:
            with self.subTest(key=key,value=val):
                c=dict(CONFIG,**{key:val})
                with self.assertRaises(ValueError):
                    validate_config(c)

    def pair(self):
        return {"config":CONFIG,"source":{"sha256":"mock","version":"1.0.4"},"data_sha256":"mock",
                "scores":{"fixture":[5.0,7.0]},"statistics":{"fixture":{"mean":6.0,"std":1.0}},
                "elapsed_seconds":0.0,"environment":{"python":"mock"}}

    def check(self,b,a):
        with tempfile.TemporaryDirectory() as t:
            x=Path(t)/"b.json"; y=Path(t)/"a.json"
            x.write_text(json.dumps(b)); y.write_text(json.dumps(a))
            return compare(x,y)

    def test_comparator_equal(self):
        b=self.pair()
        self.assertTrue(self.check(b,copy.deepcopy(b))["passed"])

    def test_comparator_different_scores(self):
        b=self.pair(); a=copy.deepcopy(b)
        a["scores"]["fixture"][0]=5.01
        self.assertFalse(self.check(b,a)["passed"])

    def test_comparator_rejects_different_data(self):
        b=self.pair(); a=copy.deepcopy(b); a["data_sha256"]="different"
        with self.assertRaises(SystemExit):
            self.check(b,a)

    def test_comparator_rejects_different_source(self):
        b=self.pair(); a=copy.deepcopy(b); a["source"]["sha256"]="different"
        with self.assertRaises(SystemExit):
            self.check(b,a)

    def test_comparator_rejects_different_config(self):
        b=self.pair(); a=copy.deepcopy(b); a["config"]["seed"]=1
        with self.assertRaises(SystemExit):
            self.check(b,a)

if __name__=="__main__":
    unittest.main()
