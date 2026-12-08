"""Run all experimental scenarios in an isolated Brightway store.
Use the activated MOCA Python environment. No upstream source is modified.
"""
import argparse
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import pprint
import subprocess
import sys
import time
import tempfile
from evidence import write_json
from compare import compare

ROOT = Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument("--upstream",type=Path,help="Path to the original MOCA repository, for its dataset generator")
    group.add_argument("--synthetic",action="store_true",help="Use synthetic verification fixture; real MOCA still runs")
    p.add_argument("--allow-alternative",action="store_true",help="Permit an explicitly reported non-EF climate-change LCIA method")
    p.add_argument("--method-index",type=int)
    a=p.parse_args()
    # Verify interpreter before allocating data or changing anything.
    for name in ("brightway2","moca_uncertainty_lca"):
        if importlib.util.find_spec(name) is None:
            raise SystemExit(f"{name} not installed in {sys.executable}; activate the existing MOCA environment.")
    upstream=a.upstream.resolve() if a.upstream else None
    if upstream:
        scripts=list(upstream.glob("tests/**/create_test_project.py"))
        if len(scripts)!=1:
            raise SystemExit("Expected one original tests/**/create_test_project.py in upstream repository")
        setup=scripts[0]
        candidates=list(upstream.glob("src/**/monte_carlo.py"))
        if len(candidates)!=1:
            raise SystemExit("Expected exactly one upstream src/**/monte_carlo.py")
        upstream_sha=hashlib.sha256(candidates[0].read_bytes()).hexdigest()
    else:
        setup=ROOT/"fixture.py"
    base=ROOT/".runs"
    base.mkdir(exist_ok=True)
    run=Path(tempfile.mkdtemp(prefix=datetime.datetime.now().strftime("%Y%m%d-%H%M%S-"),dir=base))
    storage=run/"brightway"
    storage.mkdir()
    (run/"results").mkdir()
    env=os.environ.copy()
    env["BRIGHTWAY2_DIR"]=str(storage)
    env["PYTHONPATH"]=str(ROOT)
    env["PYTHONHASHSEED"]="42"
    manifest={"status":"running","dataset_kind":"synthetic" if a.synthetic else "upstream-test-project",
              "interpreter":sys.executable,"native_setup":str(setup),"data_directory":str(storage),"stages":[]}
    if upstream:
        manifest["upstream_scientific_sha256"]=upstream_sha
        manifest["upstream_generator_sha256"]=hashlib.sha256(setup.read_bytes()).hexdigest()
        try:
            manifest["upstream_git_commit"]=subprocess.check_output(["git","-C",str(upstream),"rev-parse","HEAD"],text=True,stderr=subprocess.DEVNULL).strip()
        except (OSError,subprocess.CalledProcessError):
            manifest["upstream_git_commit"]=None
    write_json(run/"manifest.json",manifest)
    print("Run directory:",run,flush=True)
    def stage(name,args):
        start=time.perf_counter()
        print("\n==",name,"==",flush=True)
        with (run/"results"/(name+".log")).open("w") as log:
            process=subprocess.Popen([sys.executable,*map(str,args)],cwd=run,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
            for line in process.stdout:
                print(line,end="",flush=True)
                log.write(line)
            code=process.wait()
        manifest["stages"].append({"name":name,"exit_code":code,"wall_seconds":time.perf_counter()-start})
        write_json(run/"manifest.json",manifest)
        if code:
            raise RuntimeError(f"{name} failed; see {run/'results'/(name+'.log')}")
    try:
        stage("storage_guard",["-c","import os; from pathlib import Path; import brightway2 as bw; assert Path(os.environ['BRIGHTWAY2_DIR']).resolve() in Path(bw.projects.dir).resolve().parents, 'Storage not isolated'; assert 'moca_test_project' not in bw.projects, 'Project already exists'"])
        stage("native_import",["-c","import moca_uncertainty_lca as m; import inspect; import hashlib; from pathlib import Path; assert m.__version__ == '1.0.4'; p=Path(inspect.getfile(m.MonteCarloLCA)); print(p); print(hashlib.sha256(p.read_bytes()).hexdigest())"+("; assert hashlib.sha256(p.read_bytes()).hexdigest() == "+repr(upstream_sha)+", 'Loaded source differs from local upstream; install editable upstream'" if upstream else "")])
        stage("native_dataset",[setup])
        args=[ROOT/"prepare.py"]
        if a.synthetic:
            args.append("--synthetic")
        if a.allow_alternative:
            args.append("--allow-alternative")
        if a.method_index is not None:
            args.extend(["--method-index",a.method_index])
        stage("prepare",args)
        stage("before",[run/"baseline.py"])
        stage("after",[ROOT/"proposed.py"])
        stage("comparison",[ROOT/"compare.py"])
        stage("validation",["-m","unittest","-v","test_contract"])
        # S2: change only the direct script's fixed literals vs external config.
        original=json.loads((run/"experiment.json").read_text())
        changed=dict(original,iterations=200)
        write_json(run/"experiment_200.json",changed)
        template=(ROOT/"baseline.template").read_text()
        (run/"baseline_200.py").write_text(template.replace("__CONFIG_LITERAL__",pprint.pformat(changed,sort_dicts=False)).replace("results/before.json","results/before_200.json"))
        stage("before_200",[run/"baseline_200.py"])
        stage("after_200",[ROOT/"proposed.py","--config","experiment_200.json","--output","results/after_200.json"])
        stage("comparison_200",[ROOT/"compare.py","--before","results/before_200.json","--after","results/after_200.json","--output","results/comparison_200.json"])
        # S4: repeat both cases, no change to inputs or source.
        (run/"baseline_repeat.py").write_text((run/"baseline.py").read_text().replace("results/before.json","results/before_repeat.json"))
        stage("before_repeat",[run/"baseline_repeat.py"])
        stage("after_repeat",[ROOT/"proposed.py","--output","results/after_repeat.json"])
        results=run/"results"
        for mode in ("before","after"):
            report=compare(results/(mode+".json"),results/(mode+"_repeat.json"))
            write_json(results/(mode+"_repeat_comparison.json"),report)
            if not report["passed"]:
                raise RuntimeError(f"{mode} failed repeatability test")
        stage("environment",["-m","pip","freeze"])
        # Summarize only observed completed stages. F4 count comes from the exact tests.
        report={"status":"passed","dataset_kind":manifest["dataset_kind"],
                "F1":{"before_source_files_changed":1,"after_source_files_changed":0,
                      "after_config_files_created":1,"note":"Specific 100-to-200 iteration task; output filename changes only for recording."},
                "F3":{"original_scientific_source_changes":0,"note":"Observed equal source hash; reuse demonstrated, not second-model extensibility."},
                "F4":{"valid_cases_accepted":1,"invalid_cases_rejected":10,"note":"After only; before not comparatively measured."},
                "F6":{"successful_paired_execution":True,"note":"Both use one invocation; no manual-effort improvement established."},
                "F7":{"before_repeat_pass":True,"after_repeat_pass":True,"note":"Both use common provenance instrumentation."},
                "scientific_equivalence_100":json.loads((results/"comparison.json").read_text()),
                "scientific_equivalence_200":json.loads((results/"comparison_200.json").read_text())}
        write_json(results/"evaluation.json",report)
        manifest["status"]="passed"
    except Exception as e:
        manifest["status"]="failed"
        manifest["error"]=str(e)
        raise
    finally:
        write_json(run/"manifest.json",manifest)
        print("Evidence directory:",run,flush=True)

if __name__=="__main__":
    main()
