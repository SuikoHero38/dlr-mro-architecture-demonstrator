"""Compare paired native results; reject mismatched experimental conditions."""
import argparse
import json
import math
from pathlib import Path
from evidence import write_json

def compare(before, after):
    b = json.loads(Path(before).read_text())
    a = json.loads(Path(after).read_text())
    conditions = {"same_config": b["config"] == a["config"],
                  "same_source": b["source"]["sha256"] == a["source"]["sha256"] and b["source"]["version"] == a["source"]["version"],
                  "same_input_data": b["data_sha256"] == a["data_sha256"],
                  "same_environment": b["environment"] == a["environment"],
                  "same_categories": b["scores"].keys() == a["scores"].keys()}
    if not all(conditions.values()):
        raise SystemExit(f"Invalid comparison: {conditions}")
    if not b["scores"]:
        raise SystemExit("No score categories")
    results = {}
    for key, x in b["scores"].items():
        y = a["scores"][key]
        if len(x) != len(y) or len(x) != b["config"]["iterations"] or not all(math.isfinite(v) for v in x+y):
            raise SystemExit("Invalid scores")
        results[key] = {"samples":len(x),"before_mean":b["statistics"][key]["mean"],
                        "after_mean":a["statistics"][key]["mean"],
                        "before_std":b["statistics"][key]["std"],"after_std":a["statistics"][key]["std"],
                        "max_absolute_difference":max(abs(i-j) for i,j in zip(x,y)),
                        "equivalent":all(math.isclose(i,j,rel_tol=1e-9,abs_tol=1e-9) for i,j in zip(x,y))}
    report = {"conditions":conditions,"categories":results,"before_seconds":b["elapsed_seconds"],
              "after_seconds":a["elapsed_seconds"],"passed":all(r["equivalent"] for r in results.values()),
              "timing_note":"One run per variant; descriptive only, not a performance benchmark."}
    return report

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--before", default="results/before.json")
    p.add_argument("--after", default="results/after.json")
    p.add_argument("--output", default="results/comparison.json")
    a = p.parse_args()
    report = compare(a.before, a.after)
    write_json(a.output, report)
    print(json.dumps(report, indent=2))
    if not report["passed"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
