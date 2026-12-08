# Planned capabilities and feature traceability

The IDs correspond to Appendix B. This prototype deliberately targets the minimum viable subset rather than claiming implementation of the complete proposed architecture.

| ID | Capability / feature | Implementation and evidence | Scope |
|---|---|---|---|
| F1 | Configurability — experiment configuration | `experiment.json`, S2 | Implemented; run required |
| F2 | Component management — identification and metadata | `REGISTRY`, version/digest record | Single component; limited |
| F3 | Extensibility — scientific software integration | `MocaAdapter`, native source digest | Reuse demonstrated by successful run; extra model not evaluated |
| F4 | Compatibility — interface validation | Config contract, database/method/unit validation, S3 | Implemented; native tests pending |
| F5 | Data integration — external data access | No external data adapter | Out of scope |
| F6 | Automation — experiment execution | `execute()`, `run_demo.py` | Both variants automated; no labor saving measured |
| F7 | Reproducibility — experiment recording | Common evidence instrumentation, S4 | Implemented for both variants |
| F8 | Interoperability — standardised exchange | Structured scores and metadata JSON | Partial, one-model envelope |
| F9 | Restricted data integration — controlled remote execution | No compute-to-data execution | Out of scope |
| F10 | Optimisation — optimisation integration | No optimiser | Out of scope |
| F11 | AI integration — AI-based extensions | No AI model | Out of scope |

No security/privacy improvement is inferred solely from separation of concerns or local data isolation. The next extension is a second **verified native** model (e.g. SHI), with separate interface and scientific compatibility evaluation.
