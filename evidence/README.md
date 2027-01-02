# Local MLOps Evidence

Generated reproducible evidence files live in `evaluation/`:

- `mlflow_run_comparison.json` — baseline/candidate run IDs, parameters' versions, hashes, metrics and deltas.
- `release_gate.json` — fixed thresholds, observed scores, block/promote decision and active version before/after.
- `monitoring_simulation.json` — 36 HTTP request outcomes, request IDs, versions, drift/error phases, latency and alerts.
- `rollback_report.json` — candidate activation, baseline rollback, and recovered health status.
- `results.json` — 28-case fixed golden set.
- `performance_results.json` and `rag_results.json` — separate local measurements.

Screenshot capture is not automated in this environment. The running pages remain available at localhost during the demo; see `docs/mlops_release.md` for exact reproducible steps.
