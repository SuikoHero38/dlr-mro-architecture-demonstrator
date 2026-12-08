"""Select one LCIA method and freeze the paired scenario on the original test project."""
import argparse
import pprint
from pathlib import Path
import brightway2 as bw
import moca_uncertainty_lca as ulca
from evidence import write_json, source_info

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--method-index", type=int)
    p.add_argument("--list", action="store_true")
    p.add_argument("--iterations", type=int, default=100)
    p.add_argument("--allow-alternative", action="store_true", help="Allow a clearly recorded non-EF climate-change method")
    p.add_argument("--synthetic", action="store_true", help="Use the explicit synthetic method and skip uncertainty preprocessing")
    a = p.parse_args()
    if a.iterations <= 0:
        p.error("iterations must be positive")
    if "moca_test_project" not in bw.projects:
        raise SystemExit("Run the original create_test_project.py first in your test environment.")
    bw.projects.set_current("moca_test_project")
    for name in ("foreground", "background", "biosphere3"):
        if name not in bw.databases:
            raise SystemExit(f"Original test database missing: {name}")
    act = bw.Database("foreground").get("fg_activity_0")
    methods = sorted((m for m in bw.methods if "climate change" in str(m).lower() and len(m)>1), key=str)
    for i, m in enumerate(methods):
        print(i, m, bw.methods[m].get("unit"))
    if a.list:
        return
    if a.method_index is None:
        preferred = [i for i, m in enumerate(methods) if "EF v3.1" in str(m)]
        if not preferred and not (a.allow_alternative or a.synthetic):
            raise SystemExit("No EF v3.1 climate change method. Select a listed method using --method-index N or use --allow-alternative.")
        if not methods:
            raise SystemExit("No climate-change method available.")
        i = preferred[0] if preferred else 0
    else:
        i = a.method_index
    if not 0 <= i < len(methods):
        p.error("Select a valid method index")
    method = methods[i]
    if ulca.__version__ != "1.0.4":
        raise SystemExit("Expected MOCA 1.0.4")
    # Original native preprocessing writes uncertainty to the fixture.
    # Only execute on the disposable original test project, never a production project.
    mc = ulca.MonteCarloLCA({act: 1}, lcia_methods=[method], run_parallel=False, num_cores=1)
    if not a.synthetic:
        mc.set_default_uncertainty()
    config = {"model":"moca", "project":"moca_test_project", "database":"foreground",
              "activity":"fg_activity_0", "amount":1, "demand_unit":act["unit"],
              "method":list(method), "impact_unit":bw.methods[method]["unit"],
              "iterations":a.iterations, "seed":42, "run_parallel":False}
    write_json("experiment.json", config)
    template = Path(__file__).with_name("baseline.template").read_text()
    Path("baseline.py").write_text(template.replace("__CONFIG_LITERAL__", pprint.pformat(config, sort_dicts=False)))
    write_json("results/preparation.json", {"config":config, "source":source_info(ulca),
               "dataset_kind":"synthetic" if a.synthetic else "upstream-test-project",
               "method_is_ef_v3_1":"EF v3.1" in str(method),
               "note":"Synthetic inventory uses explicit exchange uncertainty." if a.synthetic else "Original set_default_uncertainty executed once before paired runs."})
    print("Selected:", method, "| Original package:", source_info(ulca))

if __name__ == "__main__":
    main()
