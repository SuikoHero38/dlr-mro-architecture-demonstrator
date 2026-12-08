# DLR MRO Architecture Demonstrator

**A lightweight proof of concept for professionalising scientific software through reusable integration mechanisms.**

Prepared by **Argianto Rahartomo** as an independent candidate demonstrator. It is not an official DLR product, endorsed maintenance policy, or production platform.

> Preserve what works. Integrate what adds value. Validate what matters. Evolve with research needs.

## 1. Purpose and scope

This prototype illustrates how two existing scientific software components can be integrated without rewriting their scientific implementations:

| Component | Responsibility | Upstream source |
|---|---|---|
| Application A — MOCA | Environmental impact calculation using Monte Carlo LCA | [DLR MOCA](https://github.com/DLR-MO/moca_uncertainty_lca), package version 1.0.4 |
| Application B — System Health Index (SHI) | Component degradation estimation | [DLR SHI](https://github.com/DLR-MO/system-health-index-framework), commit `55312c256051565a7bd585e6bcd55be5e2518c01` |

MOCA runs through its original Python API and Brightway2. SHI uses the original `Health_Index` class and `exponential_degradation` method; the adapter iterates the native degradation method over a simplified operation schedule. It does not execute the full upstream hierarchical Composite/Simulation workflow.

The demonstration links component condition to **additional replacement-related environmental impact**, not total life-cycle impact. All inputs and the decision threshold are synthetic.

## 2. Conceptual architecture

```mermaid
flowchart TD
    R[Researcher] --> A[Local CLI or optional API]
    A --> C[Experiment configuration]
    C --> V[Input contract and validation]
    D1[Baseline CSV] --> V
    D2[Alternative CSV] --> V
    V --> O[Experiment orchestrator]
    M[Component metadata] -.-> O
    O --> B[SHI adapter]
    B --> S[Application B: SHI]
    S --> Q[Illustrative replacement rule]
    Q --> L[MOCA adapter]
    L --> E[Application A: MOCA]
    E --> P[Experiment record and results]
    S -.-> P
    classDef existing fill:#bce3f1,stroke:#166887,color:#172c39
    classDef modified fill:#fae1d4,stroke:#ed7935,color:#172c39
    classDef reusable fill:#d7efcf,stroke:#49a52a,color:#172c39
    classDef newdata fill:#f0d0ed,stroke:#a32b91,color:#172c39
    class S,E,D1 existing
    class C modified
    class A,V,O,M,B,Q,L,P reusable
    class D2 newdata
```

Blue: existing scientific software / baseline data. Orange: configurable scenario. Green: reusable mechanism. Purple: alternative data source. Collaboration, testing, delivery, infrastructure and logging support the entire workflow.

### Five pillars

| Pillar | Implemented or prepared |
|---|---|
| Access | Local CLI; optional localhost HTTP endpoint with a single bearer token |
| Collaborate | Git-ready source structure and documentation; PR-triggered checks configured |
| Integrate | Configuration, metadata, adapters, data contracts and sequential orchestration |
| Validate & Deliver | Analytical reference tests, input and access tests; CI and Docker recipe supplied |
| Sustain & Evolve | Recorded inputs, component versions, source hash, output, timestamp, runtime; dependency pins and alternative data |

### Feature traceability

| ID | Feature | Scope |
|---|---|---|
| F1 | Experiment configuration | JSON scenario configuration |
| F2 | Component metadata | Static metadata file; no dynamic discovery |
| F3 | Scientific software integration | Two original scientific components through adapters |
| F4 | Interface validation | Basic numeric types, finite values, range and iteration checks |
| F5 | External data access | Local CSV data source |
| F6 | Experiment execution | Sequential SHI → decision rule → MOCA |
| F7 | Experiment recording | JSON record with inputs, source hash, component metadata and simulation scores |
| F8 | Standardised data exchange | Shared CSV fields and Python adapter interface; not a general interoperability standard |
| F9 | Controlled remote execution | Future extension; localhost API is not compute-to-data |
| F10 | Optimisation integration | Future extension |
| F11 | AI-based extensions | Future extension |

## 3. Installation

Use **Python 3.11** and run commands from the repository root (the folder containing this README). Python 3.9 cannot install MOCA; Python 3.15 is not recommended for these pinned legacy dependencies. The prototype was tested in a Linux Python 3.12 environment with the listed dependency versions; macOS installation and GitHub Actions Python 3.11 are not yet independently verified.

On macOS, if Homebrew requires Xcode Command Line Tools, install Python 3.11 using the [official python.org macOS installer](https://www.python.org/downloads/release/python-3119/). Then use the actual interpreter path:

```bash
/Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11 --version
/Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11 -m venv .venv311
./.venv311/bin/python --version
./.venv311/bin/python -m pip install --upgrade pip
./.venv311/bin/python -m pip install -r requirements.txt
```

On Linux or macOS with a working `python3.11` command, substitute `python3.11` for the long interpreter path. The direct virtual-environment path avoids shell aliases and PATH conflicts. Do not continue if the version is not 3.11.x. If installation needs a compiler, follow the dependency error and install the appropriate development tools; do not silently change the dependency versions.

## 4. Run the experiments

```bash
./.venv311/bin/python experiment.py experiments/baseline.json
./.venv311/bin/python experiment.py experiments/alternative.json
./.venv311/bin/python -m unittest
```

No cloud, Docker, API server or internet connection is required to execute the experiments after dependencies are installed. Each run writes to a dedicated local Brightway project called `moca_candidate_demo` and replaces only the named demo databases in that project. Run sequentially, not concurrently. Each scenario overwrites its own JSON output in `results/`.

### Input contract

Each input CSV contains one scenario row:

| Field | Unit | Meaning |
|---|---|---|
| initial_health | Dimensionless [0,1] | Initial component condition |
| cycles | Count, non-negative integer | Number of operation cycles |
| replacement_emissions_kg | kg CO2 | Synthetic emissions for replacing one component |

Configuration JSON selects the CSV path, threshold in [0,1], and positive integer Monte Carlo iteration count.

### Process and output

1. Read the configuration and input CSV.
2. Validate inputs.
3. Run the native SHI degradation method.
4. Apply the illustrative rule: replace if final health is strictly below the threshold.
5. Run MOCA on a synthetic single-activity inventory and characterisation factor of 1 kg CO2-eq/kg CO2.
6. Record the scenario, health index, decision, impact scores, source SHA-256, component metadata, timestamp and elapsed seconds.

The expected results, confirmed in local tests, are:

| Metric | Baseline | Alternative |
|---|---:|---:|
| Initial health | 0.95 | 0.85 |
| Operation cycles | 100 | 100 |
| Threshold | 0.80 | 0.80 |
| Final health (rounded) | 0.85 | 0.75 |
| Replacement | No | Yes |
| Additional replacement impact | 0 kg CO2-eq | 20 kg CO2-eq |
| Monte Carlo iterations | 10 | 10 |

Example actual records are in `example-results/`. The generated records and console logs are basic provenance/monitoring, not a complete reproducibility or observability platform. Inputs have no uncertainty distributions: MOCA executes its actual Monte Carlo algorithm but returns identical scores for this deterministic reference case.

To try another scenario, copy a CSV and its configuration, change the source path and values, and run the new configuration. Preserve the two reference scenarios so the regression tests remain meaningful.

## 5. Validation

Four automated tests cover:

- SHI deterministic degradation against an analytical reference.
- Rejection of an invalid input.
- End-to-end integration for both scenarios, including every MOCA score.
- Local HTTP endpoint authentication (invalid token rejected; valid token accepted).

Expected: `Ran 4 tests ... OK`. These tests validate the prototype integration, not the general scientific correctness of the upstream models or an operational maintenance decision. Execution time varies by machine.

## 6. Optional local API

The CLI is sufficient for the presentation. To demonstrate access control, start a server:

```bash
export DEMO_TOKEN="$(./.venv311/bin/python -c 'import secrets; print(secrets.token_urlsafe(24))')"
echo "$DEMO_TOKEN"
./.venv311/bin/python access.py
```

Open a second terminal and set `DEMO_TOKEN` to the same temporary value shown in the first terminal. Then:

```bash
curl -X POST -H "Authorization: Bearer $DEMO_TOKEN" http://127.0.0.1:8080/experiments/baseline
```

Use `/experiments/alternative` for the other scenario. Stop the server with Ctrl+C. The server binds to loopback only, has two allowlisted routes and a single shared token, and must not be exposed publicly. It does not implement TLS, SSO, RBAC or production error handling. Never commit tokens or credentials.

## 7. Repository organisation

| File / directory | Architectural responsibility |
|---|---|
| `experiment.py` | CLI, orchestration, CSV ingestion, result recording |
| `access.py` | Optional authenticated local endpoint |
| `contracts.py` | Shared input checks |
| `components.json` | Static component identification |
| `adapters/health.py` | Calls native SHI degradation method |
| `adapters/moca.py` | Prepares Brightway inventory and invokes native MOCA |
| `vendor/` | Two unchanged upstream SHI modules and MIT licence |
| `experiments/`, `data/` | Configurations and synthetic inputs |
| `test_experiment.py`, `test_access.py` | Automated validation |
| `example-results/` | Actual example outputs and test log |
| `results/` | Generated outputs, ignored by Git |
| `requirements.txt`, `setup.sh` | Dependency definition and local setup |
| `.github/workflows/test.yml` | GitHub Actions checks on push and pull request |
| `Dockerfile` | Optional container build recipe |

CI is configured but not yet executed on GitHub. Docker is prepared but not built/tested. No production deployment, remote data access, or central monitoring is claimed.

## 8. Attribution and licensing

The original SHI modules remain under their upstream MIT licence, included in `vendor/LICENSE`. See `vendor/UPSTREAM.md` for provenance. MOCA is installed separately from PyPI and remains subject to its upstream licence; its source is not redistributed here. No licence is asserted for the new demonstrator code unless its author explicitly chooses one. The DLR name identifies the upstream scientific projects and does not imply affiliation or endorsement.

## 9. Suggested two-minute demonstration

Show the architecture, open the two scenario configurations, run both commands, show the three-line SHI → decision → MOCA integration in `experiment.py`, and run the automated tests. The central message is that compatible new data can be introduced without rewriting either scientific core.
