# Changelog

## [1.1.0] — 2026-12-25 (candidate; gated, not promoted)
- Added explicit versioned AI inference endpoint with baseline 1.0.0 and candidate 1.1.0.
- Added local MLflow experiment tracking for reproducible model comparisons.
- Added fail-closed golden-set release thresholds and active-version rollback controls.
- Added request-ID/version/status/latency monitoring, error alerts, and input-drift simulation.
- Added CI workflow for tests, evaluation, experiment logging, blocked-candidate verification, and semantic-version validation.
- Candidate is blocked unless the fixed evaluation thresholds pass; baseline remains the active release.

## [1.0.0] — 2026-12-25 (baseline)
- Initial local customer-support capstone: FastAPI, Streamlit, SQLite, bilingual NLP, offline policy retrieval, ticket escalation, synthetic dataset, tests, and academic documentation.
