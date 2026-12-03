# DLR MRO — Scientific Software Architecture Demonstrator

An independent technical demonstrator comparing direct and configuration-driven execution of [MOCA 1.0.4](https://pypi.org/project/moca-uncertainty-lca/1.0.4/), an existing DLR scientific software package. Both variants reuse the same original scientific implementation.

## Quick start (macOS)

**Prerequisites:** Python 3.10, Git and Internet access.

1. Clone this repository using the HTTPS URL from GitHub's **Code** menu. From its parent folder, clone the [original MOCA repository](https://github.com/DLR-MO/moca_uncertainty_lca):

```bash
git clone https://github.com/DLR-MO/moca_uncertainty_lca.git moca_uncertainty_lca-main
cd dlr-mro-architecture-demonstrator
```

2. Create an environment and install dependencies:

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-macos.txt
python3 -m pip install -e ../moca_uncertainty_lca-main --no-deps
```

If an existing Python 3.10 MOCA environment works, activate it instead of reinstalling everything. The demonstrator expects MOCA 1.0.4; use a matching upstream source revision.

3. Run the complete demonstrator:

```bash
python3 run_demo.py --upstream ../moca_uncertainty_lca-main --allow-alternative
```

The MOCA source digest is checked against the local upstream repository. The runner prepares an isolated test dataset, runs both variants, compares the results, and performs configuration, validation and repeatability tests. An alternative available LCIA method is explicitly recorded if EF v3.1 is unavailable. If it fails, inspect the stage log printed by the runner.

4. Inspect the generated evidence in `.runs/<run-id>/results/`, particularly `evaluation.json`, `comparison.json`, `validation.log`, and `environment.log`.

## Architecture and evaluation

![Direct and configuration-driven execution of MOCA](docs/figures/Figure_D1.svg)

| Scenario | Evaluation measure |
|---|---|
| S1: Equivalent experiments | Maximum numerical deviation, source/data equality |
| S2: Configuration change | Source files requiring modification |
| S3: Invalid inputs | Invalid configurations rejected |
| S4: Repeated execution | Numerical consistency and provenance |

**Documentation:** [Appendix D](docs/APPENDIX_D.md) · [Evaluation protocol](docs/EVALUATION.md) · [Feature traceability](docs/TRACEABILITY.md) · [Verification status](docs/VERIFICATION.md).

## Verification and limitations

Run infrastructure tests without Brightway2:

```bash
python3 -m unittest -v test_offline
```

The seven offline unit tests passed during preparation. Native numerical results must be verified using an actual run. The optional `python3 run_demo.py --synthetic` invokes real MOCA on a synthetic verification inventory, not the upstream test dataset.

This is a one-model feasibility pilot, not evidence of general extensibility or cross-model interoperability. No original scientific code or Brightway data is redistributed. Run data and local environments are excluded from Git.
