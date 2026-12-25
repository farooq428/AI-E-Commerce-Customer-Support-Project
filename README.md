# Naya Support — AI E-Commerce Customer Support

Capstone demonstration for a Pakistani online store: bilingual intent and sentiment models, policy-grounded RAG, verified SQLite order tracking, human escalation, FastAPI, and a Streamlit admin/customer interface.

## Quick start

1. Use Python 3.11 or 3.12 and install `requirements.txt` in a virtual environment.
2. Copy `.env.example` to `.env`. No API key is required for offline mode.
3. Initialize: `python -m scripts.initialize`.
4. Start API: `uvicorn app.api.main:app --host 127.0.0.1 --port 8000`.
5. In another terminal: `streamlit run Home.py`.
6. Visit `http://127.0.0.1:8501`; API documentation is at `http://127.0.0.1:8000/docs`.

Run checks with `pytest` and generate held-out synthetic evaluation metrics with `python -m scripts.evaluate`.
Additional offline measurements: `python -m scripts.evaluate_rag` and `python -m scripts.evaluate_performance`.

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

Policy RAG can run without external credentials using local TF-IDF retrieval and exact evidence excerpts. Optional LLM answers require `OPENAI_API_KEY`; optional dense embeddings require `ENABLE_SENTENCE_TRANSFORMERS=true` and may download a model on first run. See [docs/installation.md](docs/installation.md).

This is a local capstone prototype, not a production-ready customer-data service. Review [docs/model_card.md](docs/model_card.md) and [docs/test_report.md](docs/test_report.md) for limitations.

Latest untouched synthetic golden-set snapshot: intent accuracy 53.57%, intent macro-F1 0.5420, sentiment accuracy 57.14% (below targets), critical escalation 4/4 on the four scripted critical cases. Ten policy retrieval probes hit the expected source at top-1. Local offline service p95 was 12.46 ms over 80 in-process samples; this excludes HTTP/UI and any hosted LLM. Human-rated answer correctness, semantic groundedness, handling-time reduction, and user usefulness were not measured.
