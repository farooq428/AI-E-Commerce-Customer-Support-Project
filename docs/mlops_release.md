# MLOps, Monitoring, Release Gate, and Rollback

## Versions and inference API

`VERSION` is semantic version `1.1.0` (candidate). The runtime supports baseline `1.0.0` and candidate `1.1.0`; `app/release/active_version.json` controls the chatbot's active model. The AI endpoint is `POST /ai/predict` with JSON fields `text` (2–2000 chars) and `model_version` (`1.0.0` or `1.1.0`). Invalid text and unsupported versions return 422. `GET /health` reports API version and active model version.

Example valid request: `{"text":"Mera order kahan hai?","model_version":"1.1.0"}`. The response includes intent, sentiment, confidences, version, and lexical OOV drift score.

## MLflow

Install with `pip install -r requirements-mlops.txt`; MLflow is intentionally excluded from the lean default requirements. Run `python -m scripts.run_mlflow_experiments`. It records two runs (`baseline-1.0.0`, `candidate-1.1.0`) in `storage/mlruns`, with parameters for model/config/version, Python and library versions, dataset hashes, Git revision, metrics, the trained model artifacts, golden-set report, and dataset artifact. The compact run comparison is exported to `evaluation/mlflow_run_comparison.json`. Open the UI with `mlflow ui --backend-store-uri ./storage/mlruns`.

The baseline uses the trained TF-IDF + Logistic Regression estimators directly. The candidate adds explicit bilingual cue rules before the estimator fallback. Both use the same fixed training data and golden data, so only the routing layer differs.

## Golden evaluation and release thresholds

The fixed `evaluation/golden_scenarios.csv` has 28 manually authored synthetic cases and is not included in the training loader. `python -m scripts.evaluate` calculates intent accuracy, macro-F1, sentiment accuracy, confusion matrix, and critical escalation checks. Thresholds are stored in `evaluation/release_thresholds.json`: 90% intent accuracy, 0.85 macro-F1, 80% sentiment accuracy, at least 20 cases, and 4/4 critical escalations. `python -m scripts.release_gate` exits non-zero when a candidate fails and does not change the active-version pointer. `--expect-blocked` is used in CI to assert the current underperforming candidate is correctly rejected.

Latest held-out snapshot: intent accuracy 53.57%, macro-F1 0.5420 on the 28-case synthetic support set; the candidate remains **blocked**. Sentiment is now a separate model fit on all 45,615 real TweetEval training posts and scored 59.50% accuracy / 0.5922 macro-F1 on the official held-out test split. That is general English social-media performance, not e-commerce support validation. The active baseline and routing quality remain constrained; see `evaluation/real_world_sentiment_report.json`.

## Monitoring, alerting, and drift

FastAPI middleware writes a generated/provided request ID, active or explicitly requested model version, HTTP status, latency, and lexical out-of-vocabulary score to SQLite table `request_monitoring`; it does not persist request bodies in that table. The process also keeps a bounded in-memory telemetry window. `GET /monitoring/summary` exposes request count, error rate, p95 latency, drift score, and threshold alerts; set `ADMIN_TOKEN` to protect this endpoint outside localhost.

Thresholds used by the demo monitor: error rate >5%, p95 >8 seconds, average OOV drift >0.30. To send 36 real local HTTP calls with three schema errors and a 12-request OOV-heavy phase, run `python -m scripts.simulate_monitoring`. The resulting per-request evidence and alert summary are written to `evaluation/monitoring_simulation.json`. These are deliberately injected demo events, not production incidents.

## CI and rollback

`.github/workflows/ci.yml` runs initialization, Pytest, golden evaluation, MLflow comparisons, an expected blocked release gate, active baseline verification, and semver syntax validation on pushes and pull requests.

To demonstrate rollback against a running API, run `python -m scripts.demo_rollback`. It temporarily activates candidate 1.1.0, verifies that health reports it, restores baseline 1.0.0, verifies recovery, and writes `evaluation/rollback_report.json`. The separate `python -m scripts.rollback` command always points to baseline. Do not treat the toy JSON pointer as a production deployment controller.

## Evidence limitations

Monitoring samples are synthetic and local. The lexical OOV score is a simple input-drift indicator, not a statistical drift test. The MLflow results and release threshold outcome are reproducible but small-data estimates. Production alert delivery, model registry permissions, deployment orchestration, real traffic baselines, screenshots, and a production rollback were not part of this local demo.
