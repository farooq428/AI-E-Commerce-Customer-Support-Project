# Naya Support — AI E-Commerce Customer Support

Naya Support is a local capstone prototype for Pakistani online stores. It demonstrates how an AI-assisted support workflow can answer common policy questions from approved store documents, direct customers to a verified order lookup, and send sensitive or uncertain cases to a human agent.

> **Prototype warning:** This project is not ready for production or real customer data. Use the included synthetic orders and messages only. The intent model is trained on synthetic examples, and the real-data sentiment model is general English social-media sentiment—not e-commerce support sentiment.

## What problem does it address?

Small online stores receive repeated questions about delivery, returns, refunds, cancellations, and order status. Handling each manually can be time-consuming, while a generic chatbot can misunderstand bilingual messages, invent policy details, or reveal order information improperly.

Naya Support demonstrates a safer first step: classify and route the request, search approved policy text for evidence, avoid guessing order details, and escalate exceptions. It aims to help staff respond more consistently; it has **not** been shown to reduce support workload or improve customer outcomes.

## How it works

1. A customer sends a short English or Roman Urdu message through the Streamlit chat page.
2. The FastAPI service validates it and runs intent and sentiment classification plus safety checks.
3. Policy questions are matched against the store's Markdown policy files using local TF-IDF retrieval by default. Responses use retrieved evidence and identify its source; requests that cannot be answered from available evidence can be escalated.
4. Order status is handled separately: the customer must enter an order reference and verification code on the tracking page. Chat does not guess or disclose order facts.
5. Payment complaints, sensitive-data signals, damaged items, unclear requests, and other exceptions can be sent to a support ticket queue for human follow-up.
6. SQLite stores the demo orders, support tickets, and limited operational metrics. Admin routes require a configured token unless an isolated local-demo override is deliberately enabled.

An OpenAI response generator and dense Sentence Transformers/Chroma retrieval are optional. The normal local setup can run without an API key or external model service.

## Features

- Streamlit customer chat, order tracking, admin dashboard, and ticket queue.
- FastAPI endpoints for chat, order lookup, ticket operations, metrics, and model inference.
- TF-IDF + Logistic Regression intent and sentiment classifiers.
- Local policy retrieval with source metadata; optional dense vector retrieval.
- Human escalation for selected sensitive, high-risk, low-confidence, and unsupported cases.
- SQLite demo persistence and basic request monitoring.
- Model version comparison, evaluation gate, and rollback demonstrations.
- A complete 17-slide [PowerPoint presentation](Naya_Support_Project_Presentation.pptx).

## Requirements

- Python **3.11 or 3.12** for local installation.
- Windows PowerShell, macOS, or Linux.
- Internet access for package installation. The optional TweetEval training step also downloads its public dataset.
- Optional: Docker Desktop / Docker Compose for containerized setup.

## Install and run locally

Run these commands from the repository root.

### Windows PowerShell

1. Create and activate a virtual environment:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use the Python executable inside `.venv` directly, or follow your organization's approved PowerShell execution policy; do not change machine-wide security settings just for this project.

2. Install the core dependencies:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

3. Create local configuration and choose an admin credential:

   ```powershell
   Copy-Item .env.example .env
   ```

   Open `.env` and set `ADMIN_TOKEN` to a long, unique secret. Admin and staff endpoints fail closed if no token is configured. Keep `.env` private and never commit or share it. The setting `ALLOW_UNAUTHENTICATED_ADMIN=true` is only for a private, isolated demo and must never be enabled on a network-facing service.

4. (Recommended) Download and train the real-data sentiment model, then initialize the project:

   ```powershell
   python -m scripts.train_real_world_sentiment
   python -m scripts.initialize
   ```

   The first command downloads the official TweetEval/SemEval-2017 sentiment splits, trains on the training split, and reports held-out validation/test results. It requires internet access. The source corpus and derived training CSV are kept locally and excluded from Git. To skip downloading the external corpus, omit the first command; initialization then trains sentiment from the synthetic demo data instead. Initialization prepares the example dataset, trains the intent model, trains sentiment using the local real-data CSV if present, initializes SQLite, seeds synthetic orders, and prepares the local policy index.

5. Start the API in one terminal:

   ```powershell
   uvicorn app.api.main:app --host 127.0.0.1 --port 8000
   ```

6. Start the Streamlit UI in a second terminal (activate the same virtual environment first):

   ```powershell
   streamlit run Home.py
   ```

7. Open the UI at <http://127.0.0.1:8501>. The API health check is <http://127.0.0.1:8000/health>; interactive API documentation is at <http://127.0.0.1:8000/docs>.

Enter the same `ADMIN_TOKEN` in the UI sidebar's Admin access field to view the staff pages. The token is sent by the UI to the API; do not use this shared-token prototype as a substitute for an organization identity provider or role-based access control.

### macOS / Linux

The same steps apply. Create and activate the virtual environment with:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Then use `python -m pip install -r requirements.txt`, copy `.env.example` to `.env`, initialize, and start the API and Streamlit commands above.

## Run with Docker Compose

1. Install Docker Desktop or Docker Engine with the Compose plugin.
2. Create `.env` from `.env.example` and set a strong `ADMIN_TOKEN` if you need staff/admin pages. Keep the optional local-demo override disabled.
3. From the project root, build and start both services:

   ```powershell
   docker compose up --build
   ```

   On macOS/Linux, run the same `docker compose up --build` command.

4. Open <http://127.0.0.1:8501>. The API is bound to localhost at <http://127.0.0.1:8000>.
5. Stop the services with `Ctrl+C`; run `docker compose down` to remove the containers. The Compose setup mounts `storage/` for local persistence.

The container runs as a non-root user. Hosted OpenAI support is not installed into the image by default. To include its optional SDK, set `INSTALL_LLM=true` in `.env`, provide an approved `OPENAI_API_KEY`, and rebuild. Do not expose these demo containers publicly without a separate production deployment and security review.

## Optional capabilities

Install only the optional dependencies you plan to use:

| Capability | Install / configure |
| --- | --- |
| Hosted OpenAI response generation | `python -m pip install -r requirements-llm.txt`; set `OPENAI_API_KEY` in `.env`. This sends scrubbed customer text to the configured external provider; review disclosure and privacy requirements first. |
| Dense policy retrieval | `python -m pip install -r requirements-rag.txt`; set `ENABLE_SENTENCE_TRANSFORMERS=true`. The first run may download the embedding model. If dense retrieval is unavailable, the app falls back to local TF-IDF retrieval. |
| MLOps experiments | `python -m pip install -r requirements-mlops.txt`; run `python -m scripts.run_mlflow_experiments`. |
| Regenerate the PowerPoint | `python -m pip install -r requirements-presentation.txt`; run `python -m scripts.generate_presentation`. |

See [.env.example](.env.example) for supported settings and [docs/installation.md](docs/installation.md) for additional setup notes.

## Demo data

The included example orders are synthetic:

- `ORD-1001` / verification code `2471` — Wireless Earbuds.
- `ORD-1003` / verification code `4916` — Insulated Water Bottle.

Use these only for the local demo. Never enter real personal data, payment-card information, passwords, OTPs, identity numbers, or private order details.

## Data and model provenance

- **Intent:** 168 generated English/Roman Urdu training examples. This is not real customer-support training data. The separate 28-case golden set is also synthetic and small.
- **Sentiment:** official TweetEval/SemEval-2017 Task 4 English sentiment corpus. The final model uses 45,615 training posts; official validation and test splits are kept separate for evaluation. Latest held-out test: **59.50% accuracy**, **0.5922 macro-F1**. This general Twitter/social-media benchmark is not an e-commerce support benchmark and does not cover Roman Urdu.
- **Dataset use:** sentiment subset carries its own license and platform terms. Review the [TweetEval sentiment source](https://github.com/cardiffnlp/tweeteval/tree/3eb5e91dd5070b5a5931df4e70cbab5978e3c50c/datasets/sentiment) and its [dataset card](https://huggingface.co/datasets/cardiffnlp/tweet_eval) before reuse, especially for commercial purposes. The script records the pinned source revision, file hashes, license notes, and metrics in [evaluation/real_world_sentiment_report.json](evaluation/real_world_sentiment_report.json).
- **Intent evaluation:** 53.57% accuracy and 0.5420 macro-F1 on the current 28-case synthetic golden set; below the project's release targets. Four scripted critical scenarios escalated correctly, but this is too small to establish general safety performance.
- **Policy retrieval:** 10/10 authored probes returned the expected source at top-1. This is not a measurement of answer correctness or semantic groundedness.

Run `python -m scripts.train_real_world_sentiment` to download and train the real sentiment model. Run `python -m scripts.initialize` afterward to prepare the rest of the app; if the downloaded training CSV exists, initialization uses it and fits the final model on the full TweetEval training split. Dataset snapshots, derived CSV, and model artifacts are local generated files and are intentionally not committed.

## API overview

The API listens on `http://127.0.0.1:8000` by default:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Service and active-model health summary. |
| `POST` | `/chat` | Classify, retrieve policy evidence, answer, or escalate a support message. |
| `POST` | `/ai/predict` | Run version-selected intent and sentiment inference. |
| `GET` | `/orders/{order_id}` | Retrieve a demo order after supplying the verification code in `X-Order-Verification`. |
| `GET` | `/tickets` | List support tickets; requires admin authentication. |
| `PATCH` | `/tickets/{ticket_id}` | Update a ticket status; requires admin authentication. |
| `GET` | `/admin/metrics` | View aggregate operations metrics; requires admin authentication. |
| `GET` | `/monitoring/summary` | View local monitoring summary; requires admin authentication. |

Use <http://127.0.0.1:8000/docs> for request schemas and interactive API exploration. Do not send real customer messages to this demo.

## Tests, evaluation, and MLOps

Run the automated test suite:

```powershell
python -m pytest -q
```

Regenerate the support golden-set evaluation and optional local measurements:

```powershell
python -m scripts.evaluate
python -m scripts.evaluate_rag
python -m scripts.evaluate_performance
```

The model candidate is intentionally blocked by the current release thresholds; baseline `1.0.0` remains active. To run the release gate after evaluation, use `python -m scripts.release_gate`. It will return a failing exit status when the candidate does not pass. Additional MLOps, monitoring simulation, and rollback instructions are in [docs/mlops_release.md](docs/mlops_release.md).

## Repository map

| Path | Contents |
| --- | --- |
| `app/api/` | FastAPI application and endpoints. |
| `app/core/` | Environment-based configuration. |
| `app/db/` | SQLite schema, seed, and data access. |
| `app/nlp/` | Text preprocessing, intent classifier, sentiment model. |
| `app/rag/` | Policy chunking and retrieval. |
| `app/services/` | Support orchestration and response generation. |
| `pages/`, `Home.py` | Streamlit customer and staff UI. |
| `knowledge_base/policies/` | Approved example policy Markdown files. |
| `scripts/` | Initialization, training, evaluation, release and presentation scripts. |
| `data/`, `evaluation/` | Synthetic demo data and generated evaluation/provenance reports. |
| `docs/` | Installation, user guide, model card, reports, presentation outline, and MLOps guide. |

## Documentation and presentation

- [Installation guide](docs/installation.md)
- [User manual](docs/user_manual.md)
- [Model card](docs/model_card.md)
- [Test report](docs/test_report.md)
- [MLOps and release guide](docs/mlops_release.md)
- [Presentation slide narrative](docs/presentation_slides.md)
- [PowerPoint presentation](Naya_Support_Project_Presentation.pptx)

## Security, privacy, and production limitations

This repository is a local educational prototype, **not an industry-ready customer-data service**. Existing safeguards include fail-closed admin routes by default, parameterized SQLite queries, limited operational logging, best-effort PII scrubbing on selected storage/provider paths, verified demo order lookups, and a non-root container. These controls are incomplete and are not security guarantees.

Before any real customer pilot, the project still needs representative consented and reviewed support data; reliable intent/sentiment validation for English, Roman Urdu, and code-switching; proper staff identity and role controls; rate limiting and order-lookup abuse monitoring; retention/deletion rules; provider and privacy review; production database migrations and backups; readiness checks, alerting, load testing, and independent security testing. Do not deploy this prototype publicly or make consequential customer decisions from its model outputs.
