# Appendix D. GitHub Repository and Technical Demonstrator

This demonstrator compares direct invocation of DLR's [MOCA 1.0.4](https://github.com/DLR-MO/moca_uncertainty_lca) with configuration-driven execution through component metadata, interface validation, a reusable model adapter, and orchestration. Both variants reuse the same scientific implementation and are evaluated under equivalent experimental conditions.

![Direct and configuration-driven execution of MOCA](figures/Figure_D1.svg)

*Figure D1. Comparative experimental design using the original MOCA scientific implementation.*

| Scenario | Evaluated feature | Measure |
|---|---|---|
| S1 | Scientific validity; F3, F6 | Maximum numerical deviation |
| S2 | F1 — Configurability | Source files requiring modification |
| S3 | F4 — Interface validation | Invalid inputs detected |
| S4 | F7 — Reproducibility | Consistency of repeated results |

The accompanying repository includes source code, configurations, tests, and evaluation scripts. Native numerical outcomes are reported only after successful execution; the demonstrator is a preliminary feasibility assessment rather than a comprehensive architectural evaluation.

**Repository:** [insert verified demonstrator GitHub URL].
