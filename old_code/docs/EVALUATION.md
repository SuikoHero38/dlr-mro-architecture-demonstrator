# Evaluation protocol

## Controlled comparisons

- One installed MOCA version, scientific source file digest, demand activity, LCIA method, dataset fingerprint, amount, iteration count, random seed and runtime environment per pair.
- Serial calculation, seed 42. The preparation step executes the original uncertainty-setting function once on the disposable upstream test dataset, before both variants.
- Scores are collected from the real native `MonteCarloLCA.mc_results` property, with a finite-value and expected-count check.
- The comparator rejects mismatched configurations, datasets, source digests, environments and result categories. It compares every score using absolute and relative tolerances of 1e-9, a pilot tolerance not yet validated for other models.
- Timing covers native construction and calculation only, not complete end-to-end orchestration. A single timing is descriptive; no speedup claim.

## Measures

| Measure | How measured |
|---|---|
| Scientific equivalence | Paired raw scores; maximum absolute deviation; mean and population standard deviation |
| Configurability | Count distinct source files requiring edit for 100→200 iterations, versus a data-only config change |
| Reuse | Compare loaded scientific source digest to upstream local file and across both implementations |
| Validation | One valid and ten invalid cases: 7 structural, 3 method/unit mismatches |
| Repeatability | Repeat 100-iteration before and after separately with the same input |
| Recording | Config, source version/file hash, database/method fingerprint, Python/platform, dependency versions, raw scores, summary stats |
| Native execution time | Wall time in seconds, for model construction and simulation only |

If failure occurs, the manifest and stage logs retain the exit code. A failed run is not counted as successful and must not be replaced by fabricated example numbers.

## Verification state

The offline unit suite ran successfully during preparation of this repository. Native scientific tests are pending because the development environment does not contain Brightway2. The existing installation on the user's Mac is intended for real runs. Synthetic runs and upstream test-dataset runs must be labelled separately.
