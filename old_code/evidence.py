"""Common measurement instrumentation, not simulation logic."""
import hashlib
import inspect
import json
import platform
from pathlib import Path
from importlib.metadata import version

def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")

def normalized(x):
    if isinstance(x, dict):
        return [[repr(k), normalized(v)] for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))]
    if isinstance(x, (tuple, list)):
        return [normalized(v) for v in x]
    if isinstance(x, (str, int, float, bool)) or x is None:
        return x
    return repr(x)

def data_fingerprint(bw, method):
    # Fixture dependencies: the original test project has these three databases.
    data = {name: bw.Database(name).load() for name in ("foreground", "background", "biosphere3")}
    data["LCIA"] = bw.Method(method).load()
    data["LCIA unit"] = bw.methods[method]["unit"]
    raw = json.dumps(normalized(data), separators=(",", ":"), allow_nan=True)
    return hashlib.sha256(raw.encode()).hexdigest()

def source_info(ulca):
    path = Path(inspect.getfile(ulca.MonteCarloLCA)).resolve()
    return {"package": ulca.__name__, "version": ulca.__version__,
            "source_file": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

def record(path, config, raw_scores, elapsed, fingerprint, after, source):
    import math
    import statistics
    scores = {str(k): [float(v) for v in values] for k, values in raw_scores.items()}
    if len(scores) != 1 or any(len(v) != config["iterations"] or not all(map(math.isfinite, v)) for v in scores.values()):
        raise ValueError("Unexpected score shape or non-finite scores")
    if fingerprint != after:
        raise RuntimeError("Scientific dataset changed during execution")
    result = {"config": config, "source": source, "data_sha256": fingerprint,
              "elapsed_seconds": elapsed, "scores": scores,
              "statistics": {k: {"mean": statistics.mean(v), "std": statistics.pstdev(v)}
                             for k, v in scores.items()},
              "environment": {"python": platform.python_version(), "platform": platform.platform(),
                              "dependencies": {x: version(x) for x in ("brightway2","bw2calc","bw2data","numpy","stats_arrays")}}}
    write_json(path, result)
    print(json.dumps({"output": str(path), "statistics": result["statistics"], "elapsed_seconds": elapsed}, indent=2))
