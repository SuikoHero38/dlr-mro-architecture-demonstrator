"""AFTER: configuration, registry, validation, adapter, orchestration and provenance."""
import argparse
import json
import math
import time
from pathlib import Path
from evidence import data_fingerprint, record, source_info

REGISTRY = {"moca": {"package": "moca_uncertainty_lca", "version": "1.0.4",
                     "adapter": "MocaAdapter"}}
REQUIRED = {"model","project","database","activity","amount","demand_unit",
            "method","impact_unit","iterations","seed","run_parallel"}

def validate_config(c):
    if not isinstance(c, dict) or set(c) != REQUIRED:
        raise ValueError("Configuration fields do not match the contract")
    for key in ("model","project","database","activity","demand_unit","impact_unit"):
        if not isinstance(c[key], str) or not c[key].strip():
            raise ValueError(f"Invalid {key}")
    if c["project"] != "moca_test_project" or c["database"] != "foreground":
        raise ValueError("Only the original test project and foreground database are supported in this pilot")
    if c["model"] not in REGISTRY:
        raise ValueError("Unknown model")
    if type(c["iterations"]) is not int or c["iterations"] <= 0:
        raise ValueError("iterations must be a positive integer")
    if type(c["seed"]) is not int or not 0 <= c["seed"] < 2**32:
        raise ValueError("seed must be an unsigned 32-bit integer")
    if type(c["amount"]) not in (int,float) or not math.isfinite(c["amount"]) or c["amount"] <= 0:
        raise ValueError("amount must be a positive finite number")
    if c["run_parallel"] is not False:
        raise ValueError("Only serial mode is supported in this controlled pilot")
    if not isinstance(c["method"], list) or len(c["method"]) < 2 or not all(isinstance(x,str) and x for x in c["method"]):
        raise ValueError("method must be a list of LCIA method identifier strings")

class MocaAdapter:
    def __init__(self):
        import brightway2 as bw
        import moca_uncertainty_lca as ulca
        self.bw, self.ulca = bw, ulca
        if ulca.__version__ != REGISTRY["moca"]["version"]:
            raise ValueError("Unexpected MOCA version")

    def validate_interface(self, c):
        bw = self.bw
        if c["project"] not in bw.projects:
            raise ValueError("Unknown Brightway project")
        bw.projects.set_current(c["project"])
        if c["database"] not in bw.databases:
            raise ValueError("Unknown demand database")
        act = bw.Database(c["database"]).get(c["activity"])
        if act["unit"] != c["demand_unit"]:
            raise ValueError("Demand unit mismatch")
        method = tuple(c["method"])
        if method not in bw.methods:
            raise ValueError("Unknown LCIA method")
        if bw.methods[method]["unit"] != c["impact_unit"]:
            raise ValueError("Impact unit mismatch")
        return act, method

    def run(self, c):
        act, method = self.validate_interface(c)
        fingerprint = data_fingerprint(self.bw, method)
        # The existing scientific implementation is reused, not rewritten.
        demand = {act:c["amount"]}
        start = time.perf_counter()
        simulation = self.ulca.MonteCarloLCA(demand, lcia_methods=[method],
                                              run_parallel=False, num_cores=1)
        simulation.seed = c["seed"]
        simulation.execute_monte_carlo(iterations=c["iterations"])
        elapsed = time.perf_counter() - start
        return {"scores":simulation.mc_results, "elapsed_seconds":elapsed,
                "data_sha256":fingerprint, "data_sha256_after":data_fingerprint(self.bw, method),
                "source":source_info(self.ulca)}

def execute(config_path, output):
    c = json.loads(Path(config_path).read_text())
    validate_config(c)
    adapters = {"moca": MocaAdapter}
    adapter = adapters[c["model"]]()
    result = adapter.run(c)
    record(output, c, result["scores"], result["elapsed_seconds"], result["data_sha256"],
           result["data_sha256_after"], result["source"])

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="experiment.json")
    p.add_argument("--output", default="results/after.json")
    a = p.parse_args()
    execute(a.config, a.output)
