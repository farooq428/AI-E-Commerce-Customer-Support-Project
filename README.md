# Naya Support — AI E-Commerce Customer Support

Capstone demonstration for a Pakistani online store: a synthetic bilingual intent model, a real English social-media sentiment model, policy-grounded RAG, verified SQLite order tracking, human escalation, FastAPI, and a Streamlit admin/customer interface.

## Quick start

1. Use Python 3.11 or 3.12 and install `requirements.txt` in a virtual environment. Optional groups: `requirements-llm.txt` for hosted OpenAI answers, `requirements-rag.txt` for dense retrieval, and `requirements-mlops.txt` for experiment tracking.
2. Copy `.env.example` to `.env`. No API key is required for offline mode.
3. Set a long random `ADMIN_TOKEN` in `.env` before using staff/admin routes. Those routes fail closed by default. `ALLOW_UNAUTHENTICATED_ADMIN=true` is only for an isolated local demo and must never be enabled on a network-facing deployment.
4. Optional real-world sentiment training: `python -m scripts.train_real_world_sentiment` (requires internet access).
5. Initialize: `python -m scripts.initialize`.
6. Start API: `uvicorn app.api.main:app --host 127.0.0.1 --port 8000`.
7. In another terminal: `streamlit run Home.py`.
8. Visit `http://127.0.0.1:8501`; API documentation is at `http://127.0.0.1:8000/docs`.

Run checks with `pytest` and generate held-out synthetic evaluation metrics with `python -m scripts.evaluate`.
Additional offline measurements: `python -m scripts.evaluate_rag` and `python -m scripts.evaluate_performance`.

## Real-world sentiment training

`python -m scripts.train_real_world_sentiment` downloads and pins the real English TweetEval/SemEval-2017 sentiment splits, trains sentiment on 45,615 training posts, and evaluates on separate official validation and test splits. Provenance, hashes, license notes, and metrics are written to `evaluation/real_world_sentiment_report.json`; downloaded source data and the derived training CSV are intentionally not committed. `python -m scripts.initialize` preserves this sentiment dataset when the derived CSV exists. This is general social-media sentiment, not e-commerce support data; the intent model remains trained on synthetic examples until the project has consented, human-labeled store-support cases. Do not treat these results as customer-support accuracy.

## Versioned inference and release workflow

- `VERSION` is `1.1.0` (candidate); baseline is `1.0.0`.
- AI endpoint: `POST /ai/predict` with `{"text":"Mera order kahan hai?","model_version":"1.0.0"}` or `1.1.0`.
- For MLflow comparison run `python -m scripts.run_mlflow_experiments`; local tracking is stored under ignored runtime state `storage/mlruns` and a JSON comparison is exported.
- Run `python -m scripts.evaluate` and `python -m scripts.release_gate`. The current candidate is intentionally blocked by the fixed golden-set thresholds; baseline stays active.
- With the API running, run `python -m scripts.simulate_monitoring` (36 HTTP requests, invalid inputs, and OOV drift) and `python -m scripts.demo_rollback`.
- CI workflow: `.github/workflows/ci.yml`. Detailed evidence/limitations: [docs/mlops_release.md](docs/mlops_release.md).

## Demo records

- ORD-1001 / verification code 2471 — Wireless Earbuds.
- ORD-1003 / verification code 4916 — Insulated Water Bottle.

All customer messages and orders are synthetic. Do not enter real personal, payment, password, OTP, or identity data.

## Architecture and documentation

- `app/api`: FastAPI endpoints and startup initialization.
- `app/nlp`: TF-IDF + Logistic Regression intent/sentiment models.
- `app/rag`: policy loading, chunking, retrieval, optional Sentence Transformers + ChromaDB.
- `app/db`: SQLite persistence and privacy-limited operational metrics.
- `pages`: chat, tracking, admin dashboard, and ticket queue.
- `docs`: academic report, installation, user manual, model card, test report, presentation, demo, and viva answers.
- `evaluation`: disjoint golden scenarios and measured output.
- `Naya_Support_Project_Presentation.pptx`: complete project presentation; regenerate with `python -m scripts.generate_presentation` after installing `requirements-presentation.txt`.

Policy RAG can run without external credentials using local TF-IDF retrieval and exact evidence excerpts. Optional LLM answers require `OPENAI_API_KEY`; optional dense embeddings require `ENABLE_SENTENCE_TRANSFORMERS=true` and may download a model on first run. See [docs/installation.md](docs/installation.md).

This is a hardened local capstone prototype, not a production-ready customer-data service. Admin routes now fail closed unless configured, best-effort PII scrubbing is applied before ticket/provider paths, policy-vector content changes trigger refresh, and the container runs non-root. The sentiment corpus is authentic public English social-media data, but it does not make the models representative of e-commerce support; the intent model remains synthetic. Rate limiting, production identity, consented real-customer evaluation, retention governance, and other controls remain outstanding. Review [docs/model_card.md](docs/model_card.md) and [docs/test_report.md](docs/test_report.md) for limitations.

Intent on the 28-case synthetic golden set: 53.57% accuracy and 0.5420 macro-F1 (below targets); critical escalation 4/4 on four scripted cases. Sentiment on the official TweetEval real English social-media test split: 59.50% accuracy and 0.5922 macro-F1, but this is not e-commerce support validation. Ten authored policy retrieval probes hit the expected source at top-1. Local offline service p95 was 12.46 ms over 80 in-process samples; this excludes HTTP/UI and any hosted LLM. Human-rated answer correctness, semantic groundedness, handling-time reduction, and user usefulness were not measured. See [evaluation results](evaluation/results.json), [real-world sentiment report](evaluation/real_world_sentiment_report.json), and [MLOps evidence](evidence/README.md).
