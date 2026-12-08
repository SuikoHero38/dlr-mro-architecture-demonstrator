"""Local entry point, experiment orchestration and provenance."""
import csv
import hashlib
import json
import logging
import sys
from pathlib import Path
from statistics import mean
from time import perf_counter
from datetime import datetime, timezone
from contracts import validate
from adapters.health import run_health
from adapters.moca import run_moca

def run(config_path):
    start = perf_counter()
    config = json.loads(Path(config_path).read_text())
    source = Path(config["source"])
    raw = source.read_bytes()
    row = next(csv.DictReader(raw.decode().splitlines()))
    data = tuple(float(row[k]) for k in
                 ("initial_health", "cycles", "replacement_emissions_kg"))
    validate(data, config)
    initial, cycles, emissions = data
    final = run_health(initial, int(cycles))
    if not 0 <= final <= 1:
        raise ValueError("Health output outside demo contract")
    # Illustrative decision policy, NOT a DLR maintenance recommendation.
    replace = final < config["threshold"]
    scores = run_moca(emissions if replace else 0.0, 1, config["iterations"])
    record = {
        "configuration": config, "input": row,
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "components": json.loads(Path("components.json").read_text()),
        "health_index": final, "replacement": replace,
        "replacement_impact_kg_CO2e": mean(scores), "scores": scores,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": perf_counter() - start,
    }
    output = Path("results") / (Path(config_path).stem + ".json")
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(record, indent=2))
    logging.info("Completed %s in %.3fs", config_path, record["elapsed_seconds"])
    return record

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(json.dumps(run(sys.argv[1]), indent=2))
