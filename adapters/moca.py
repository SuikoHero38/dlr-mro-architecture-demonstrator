"""Translate a small, synthetic inventory into MOCA's native interface."""
import brightway2 as bw
from moca_uncertainty_lca import MonteCarloLCA

def run_moca(emissions, quantity, iterations):
    bw.projects.set_current("moca_candidate_demo")
    flow = ("demo_biosphere", "co2")
    activity = ("demo_inventory", "part")
    bw.Database(flow[0]).write({flow: {
        "name": "Carbon dioxide", "unit": "kg", "type": "emission"
    }})
    bw.Database(activity[0]).write({activity: {
        "name": "Synthetic aircraft part", "unit": "unit", "type": "process",
        "exchanges": [
            {"input": activity, "amount": 1, "type": "production"},
            {"input": flow, "amount": emissions, "type": "biosphere"},
        ]
    }})
    method = ("Demo", "Climate change", "kg CO2-eq")
    if method not in bw.methods:
        bw.Method(method).register(unit="kg CO2-eq")
    bw.Method(method).write([(flow, 1.0)])
    model = MonteCarloLCA(
        {bw.get_activity(activity): quantity},
        lcia_methods=method, run_parallel=False
    )
    model.execute_monte_carlo(iterations=iterations)
    return [float(x) for x in next(iter(model.mc_results.values()))]
