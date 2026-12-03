# Appendix D. GitHub Repository and Technical Demonstrator

## D.1. Objective and scope

A preliminary technical demonstrator investigates the feasibility of incremental architectural adjustments using MOCA, an existing scientific software package developed at DLR for uncertainty quantification in life cycle assessment. A direct invocation of the original Monte Carlo simulation is compared with an alternative implementation incorporating experiment configuration, component metadata, interface validation, a model adapter, and experiment orchestration. Both variants reuse the same scientific implementation and exchange the same input data under equivalent conditions. The direct baseline is an experimental integration scenario rather than a representation of the current internal architecture at DLR.

**Software:** [MOCA 1.0.4](https://pypi.org/project/moca-uncertainty-lca/1.0.4/) · [Original DLR repository](https://github.com/DLR-MO/moca_uncertainty_lca)
**Demonstrator repository:** [insert verified GitHub URL after publication]
**Status:** implemented and infrastructure tests executed; native numerical evaluation pending verified execution.

## D.2. Architectural adjustment

```mermaid
flowchart TD
    B["Before: Direct experiment"] --> M["Existing scientific software: MOCA"]
    C["After: Experiment configuration"] --> O["Orchestration and integration"]
    O --> V["Interface validation"]
    V --> A["Model interface and adapter"]
    A --> M
    M --> R["Results and provenance"]
```

*Figure D1. Direct and configuration-driven execution of the same scientific implementation.*

In the baseline, model-specific input parameters and the invocation of MOCA are contained in an experiment script. In the adjusted implementation, configuration and interface validation are separated from the simulation through a reusable adapter. The original algorithm is not rewritten. Both variants receive identical inputs; common measurement instrumentation records comparable results and provenance.

## D.3. Evaluation scenarios

| Scenario | Capability (Appendix B) | Evaluation measure |
|---|---|---|
| S1. Run the same experiment | F3, F6; scientific validity | Successful executions, source and dataset fingerprint match, maximum numerical deviation |
| S2. Change 100 to 200 iterations | F1 | Number of source code files requiring modification; successful execution |
| S3. Submit incompatible inputs | F4 | Number of invalid inputs rejected; valid control accepted |
| S4. Repeat the same experiment | F7 | Recorded provenance fields and numerical consistency on repetition |
| S5. Inspect model metadata and outputs | F2, partial F8 | Model version availability; structured result availability |

The study uses one exact LCIA method, the same demand activity, equivalent input data, identical iteration counts within each paired scenario, and a fixed random seed in serial mode. The original test dataset is generated in an isolated Brightway2 environment. An explicitly labelled synthetic fixture is supported for infrastructure verification if access to the native test data or methods is unavailable.

## D.4. Results (populate only after native execution)

| Measure | Direct baseline | Proposed implementation |
|---|---|---|
| MOCA execution success (S1) | Pending | Pending |
| Maximum pairwise score difference (S1) | Reference | Pending |
| Mean / standard deviation (S1) | Pending | Pending |
| Source files changed (S2) | Pending run | Pending run |
| Invalid cases rejected (S3) | Not measured comparatively | Pending (10 cases planned) |
| Repeatability (S4) | Pending | Pending |
| Original scientific source changes | 0 by design; verify hash | 0 by design; verify hash |

Source and dataset fingerprints, complete experiment configurations, raw scores, logs and environment details accompany the results. A successful paired run supports numerical consistency for the evaluated scenario only. A small one-model demonstrator cannot establish generic extensibility or semantic interoperability; these require integration of another independent scientific model. Additional performance repetition and representative datasets would be needed for broader conclusions.

## Suggested main-text sentence

Appendix D presents a preliminary technical demonstrator comparing direct and configuration-driven execution of existing DLR scientific software, with source code, experiment configurations, validation tests, and comparative evaluation scripts available in the accompanying repository.
