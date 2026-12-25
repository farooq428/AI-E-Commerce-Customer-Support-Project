# Installation and Local Run

Requirements: Python 3.11 or 3.12 and internet access for initial package installation. Windows PowerShell examples assume the repository root as the current directory.

1. Create and activate a virtual environment: `py -3.12 -m venv .venv` then ` .venv\Scripts\Activate.ps1`.
2. Install dependencies: `python -m pip install --upgrade pip` then `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env`. Leave `OPENAI_API_KEY` blank for offline evidence-extract mode. Set `ADMIN_TOKEN` to a long random value before exposing admin routes beyond localhost.
4. Initialize generated data, train both models, create SQLite tables, seed demo orders, and prepare policy indexing: `python -m scripts.initialize`.
5. In terminal 1, start API: `uvicorn app.api.main:app --host 127.0.0.1 --port 8000`.
6. In terminal 2, start frontend: `streamlit run Home.py`.
7. Visit `http://127.0.0.1:8501`. API docs are available at `http://127.0.0.1:8000/docs`.
8. Tests and evaluation: `pytest` and `python -m scripts.evaluate`.

You may start the API directly; its lifespan initializes missing synthetic data, models, tables, and demo orders. For the preferred embedding index, set `ENABLE_SENTENCE_TRANSFORMERS=true`; this may download the configured model on first run. If that model or ChromaDB is unavailable, the built-in TF-IDF semantic retrieval remains available. The optional OpenAI integration requires a valid key and outbound network access.

The API and frontend are independently startable. Configure `API_BASE_URL` when the frontend needs to point at another local backend. Do not run this demo as a public production service without stronger authentication, HTTPS, rate limiting, retention controls, and an organization-approved privacy review.
