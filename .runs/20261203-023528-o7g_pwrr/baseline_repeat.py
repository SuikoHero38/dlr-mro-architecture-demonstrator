"""BEFORE: direct calls to the original MOCA API; fixed experiment inputs."""
import time
import brightway2 as bw
import moca_uncertainty_lca as ulca
from evidence import data_fingerprint, record, source_info

# Fixed scenario in the script, not loaded from an experiment configuration file.
CONFIG = {'model': 'moca',
 'project': 'moca_test_project',
 'database': 'foreground',
 'activity': 'fg_activity_0',
 'amount': 1,
 'demand_unit': 'kg',
 'method': ['EF v3.1 EN15804',
            'climate change',
            'global warming potential (GWP100)'],
 'impact_unit': 'kg CO2-Eq',
 'iterations': 100,
 'seed': 42,
 'run_parallel': False}

def main():
    cfg = CONFIG
    if cfg["project"] not in bw.projects:
        raise RuntimeError("Test project missing")
    bw.projects.set_current(cfg["project"])
    method = tuple(cfg["method"])
    fingerprint = data_fingerprint(bw, method)
    demand = {bw.Database(cfg["database"]).get(cfg["activity"]): cfg["amount"]}
    start = time.perf_counter()
    simulation = ulca.MonteCarloLCA(demand, lcia_methods=[method],
                                    run_parallel=False, num_cores=1)
    simulation.seed = cfg["seed"]
    simulation.execute_monte_carlo(iterations=cfg["iterations"])
    elapsed = time.perf_counter() - start
    record("results/before_repeat.json", cfg, simulation.mc_results, elapsed, fingerprint,
           data_fingerprint(bw, method), source_info(ulca))

if __name__ == "__main__":
    main()
