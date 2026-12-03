# DLR MRO — Scientific Software Architecture Demonstrator

An independent candidate-assignment prototype demonstrating non-invasive integration of **MOCA 1.0.4**, an existing DLR scientific software package for Monte Carlo Life Cycle Assessment. The same native implementation is executed directly and through a small configuration-driven architecture. This is not an official DLR project or an assertion about DLR's current architecture.

[Original MOCA repository](https://github.com/DLR-MO/moca_uncertainty_lca) · [MOCA 1.0.4 release](https://pypi.org/project/moca-uncertainty-lca/1.0.4/) · [Appendix D draft](docs/APPENDIX_D.md) · [Feature traceability](docs/TRACEABILITY.md) · [Evaluation protocol](docs/EVALUATION.md)

## 1. Architecture

**Before:** a direct experiment script couples input literals and the native simulation call.
**After:** external configuration → registry → contract validation → adapter → the same MOCA scientific implementation → recorded results.

```mermaid
flowchart TD
  B["Direct experiment script"] --> M["Original MOCA 1.0.4"]
  C["Experiment JSON · F1"] --> O["Registry and orchestration · F2/F6"]
  O --> V["Interface validation · F4"]
  V --> A["MOCA adapter · F3"]
  A --> M
  M --> R["Recorded result and provenance · F7"]
```

Both variants use common evidence instrumentation to make the comparison fair. The adapter returns a result envelope rather than exposing the native simulator object. No upstream scientific code is copied into this repository.

## 2. Run everything

### Existing MOCA environment (recommended)

On the user's Mac, activate the environment that already imports MOCA. Extract this demonstrator folder next to or within the original repository. The default example assumes it is in Downloads.

```bash
source ~/Downloads/dlr-moca-env/bin/activate
cd ~/Downloads/moca_uncertainty_lca-main
python3 -m pip install -e . --no-deps
python3 -c "import brightway2; import moca_uncertainty_lca as m; print(m.__version__)"
cd ~/Downloads/dlr-mro-architecture-demonstrator
python3 run_demo.py --upstream ~/Downloads/moca_uncertainty_lca-main --allow-alternative
```

If the demonstrator has been placed inside the original repository instead, change the second `cd` accordingly. Keep the same activated environment.

The runner verifies that the loaded MOCA scientific source file has the same SHA-256 digest as the local upstream source, executes the upstream dataset generator in a **new isolated Brightway data store**, and stops on failed stages. It never deletes your existing Brightway projects. It prefers an EF v3.1 climate-change method; the explicit `--allow-alternative` flag permits another available method with its exact identifier recorded. Remove the flag if EF v3.1 is mandatory. A non-EF result is not equivalent to the published upstream EF test scenario.

### Install only if the existing environment is unavailable

Python 3.10 is recommended for the original pinned dependencies. From this demonstrator folder, using a Python 3.10 interpreter:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-macos.txt
python3 -m pip check
```

The macOS requirements are the supplied upstream pins with the previously identified Qt runtime adjustment (5.15.2 → 5.15.11) and MOCA pinned to 1.0.4. This setup is not a tested cross-platform lock file. If using the local repository, install it editable as above.

### Optional isolated verification without upstream data

```bash
python3 run_demo.py --synthetic
```

This uses the real MOCA algorithm but a deliberately synthetic LCA inventory and characterization factor. It is not the DLR test dataset or a scientifically validated aircraft LCA. Use it if upstream dataset initialization or LCIA methods are unavailable; clearly distinguish the resulting evidence.

## 3. What the runner does

| Stage | Evidence |
|---|---|
| Native source + dataset | Verifies source digest; invokes original dataset generator |
| S1 — 100 iterations | Direct and architecture-based native simulation; paired numerical comparison |
| S2 — 200 iterations | Changes literal in a copied baseline script vs external config; runs and compares both |
| S3 — Validation | Positive configuration and 10 negative cases |
| S4 — Repeatability | Repeats both variants; compares raw scores and conditions |
| Provenance | Exact experiment, model version/hash, input dataset hash, environment, raw results, logs |

Each run creates a unique `.runs/<run-id>/` directory. The terminal prints the exact evidence path. Open `results/evaluation.json`, `results/comparison.json`, and `manifest.json` within that directory. A failed run retains logs, but does not emit a passing evaluation report.

## 4. Source map

| File | Responsibility |
|---|---|
| `run_demo.py` | Safe end-to-end experiment runner |
| `prepare.py` | Select method, prepare dataset once, freeze identical inputs |
| `baseline.template` | Direct native MOCA invocation; generated as baseline.py for a run |
| `proposed.py` | Config contract, metadata, adapter, orchestration |
| `evidence.py` | Shared recording and dataset/source fingerprints |
| `compare.py` | Conditions check and per-score numerical comparison |
| `test_contract.py` | Native interface validation tests |
| `test_offline.py` | Pure-Python unit tests; no simulator or data required |
| `fixture.py` | Optional synthetic verification fixture |
| `docs/` | Report-ready Appendix D, traceability, evaluation protocol |

## 5. Verification and limitations

```bash
python3 -m unittest -v test_offline
```

The pure-Python tests check the configuration validator and comparator. They are not scientific execution evidence. The native run requires the MOCA/Brightway environment. The development environment lacks Brightway2, so the actual numerical pairs and contract tests using the native database are **not yet verified here**. Do not report results until a successful run supplies the evidence.

This pilot demonstrates F1/F2/F3/F4/F6/F7 and a limited F8 JSON envelope. F3 second-model extensibility and cross-model F8 interoperability are not established. F5, F9, F10 and F11 remain outside scope. Native wall times are descriptive, not proof of a speedup. No confidentiality/security benefit is claimed merely from adding an adapter.

## 6. Sharing

Keep `.runs/`, Brightway data, environment directories and local paths out of Git. Review provenance records before sharing. The upstream source and data are not redistributed. This independent demonstrator is not affiliated with or endorsed by DLR; cite the official MOCA project. No license is assigned to this new demonstrator by default.
