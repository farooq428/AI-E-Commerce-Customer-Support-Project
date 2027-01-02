import csv
import hmac
import logging
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.core.config import ROOT, get_settings
from app.db.database import Database
from app.nlp.classifier import IntentClassifier, train_intent_model
from app.nlp.sentiment import SentimentAnalyzer, train_sentiment_model
from app.services.support import SupportService
from app.monitoring.telemetry import RequestSample, telemetry
from app.release.registry import BASELINE_VERSION, CANDIDATE_VERSION, active_release

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("support-api")
db = Database()
service: SupportService | None = None
versioned_services: dict[str, SupportService] = {}


def initialize_demo_assets() -> None:
    csv_path = ROOT / "data" / "synthetic_messages.csv"
    if not csv_path.exists():
        from scripts.generate_dataset import main as generate
        generate()
    if not (ROOT / "models" / "intent_model.joblib").exists():
        train_intent_model()
    if not (ROOT / "models" / "sentiment_model.joblib").exists():
        train_sentiment_model()
    db.initialize()
    with (ROOT / "data" / "orders.csv").open(encoding="utf-8", newline="") as file:
        db.seed_orders(list(csv.DictReader(file)))


@asynccontextmanager
async def lifespan(app: FastAPI):
    global service, versioned_services
    initialize_demo_assets()
    service = SupportService(db=db, classifier=IntentClassifier(use_rules=False), sentiment=SentimentAnalyzer(use_rules=False))
    versioned_services = {
        BASELINE_VERSION: service,
        CANDIDATE_VERSION: SupportService(db=db, classifier=IntentClassifier(use_rules=True), sentiment=SentimentAnalyzer(use_rules=True), retriever=service.retriever, generator=service.generator),
    }
    yield


app = FastAPI(title="Pakistani E-Commerce Support API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"], allow_credentials=False, allow_methods=["GET", "POST", "PATCH"], allow_headers=["Content-Type", "X-Admin-Token", "X-Order-Verification"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=2000)
    language: Literal["English", "Roman Urdu"] = "English"


class AiPredictRequest(BaseModel):
    text: str = Field(min_length=2, max_length=2000)
    model_version: Literal["1.0.0", "1.1.0"] = "1.0.0"


class TicketUpdate(BaseModel):
    status: Literal["open", "in_progress", "resolved"]


def require_admin(x_admin_token: str | None = Header(default=None)) -> None:
    settings = get_settings()
    expected = settings.admin_token
    if not expected and not settings.allow_unauthenticated_admin:
        raise HTTPException(status_code=503, detail="Admin access is not configured")
    if expected and (not x_admin_token or not hmac.compare_digest(x_admin_token, expected)):
        raise HTTPException(status_code=401, detail="Admin authentication required")


@app.get("/health")
def health():
    release = active_release()
    return {"status": "ok", "service": "support-api", "database": "sqlite", "vector_mode": service.retriever.mode if service else "starting", "active_model_version": release["active_model_version"], "api_version": "1.1.0"}


@app.middleware("http")
async def monitor_http_requests(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex)[:80]
    release = active_release()
    version = release["active_model_version"]
    started = time.perf_counter()
    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception:
        status_code = 500
        response = JSONResponse(status_code=500, content={"detail": "Internal service error", "request_id": request_id})
    latency_ms = (time.perf_counter() - started) * 1000
    version = getattr(request.state, "model_version", version)
    drift_score = float(getattr(request.state, "drift_score", 0.0))
    try:
        db.log_monitoring(request_id, version, status_code, latency_ms, drift_score)
    except Exception:
        logger.exception("Monitoring persistence failed request_id=%s", request_id)
    telemetry.record(RequestSample(request_id, version, status_code, latency_ms, drift_score))
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Model-Version"] = version
    logger.info("request_id=%s model_version=%s status=%s latency_ms=%.2f", request_id, version, status_code, latency_ms)
    return response


def _drift_score(text: str) -> float:
    if service is None or service.classifier.model is None:
        return 0.0
    vocabulary = service.classifier.model.named_steps["tfidf"].vocabulary_
    tokens = text.lower().split()
    return sum(1 for token in tokens if token.strip("!?.,;:'\"()") not in vocabulary) / max(1, len(tokens))


@app.post("/ai/predict")
def ai_predict(payload: AiPredictRequest, request: Request):
    if service is None:
        raise HTTPException(status_code=503, detail="AI model is still starting")
    version = payload.model_version
    request.state.model_version = version
    request.state.drift_score = _drift_score(payload.text)
    selected_service = versioned_services[version]
    classifier = selected_service.classifier
    sentiment = selected_service.sentiment
    intent_result = classifier.predict(payload.text)
    sentiment_result = sentiment.predict(payload.text)
    return {"model_version": version, "intent": intent_result["intent"], "intent_confidence": round(intent_result["confidence"], 4), "sentiment": sentiment_result["sentiment"], "sentiment_confidence": round(sentiment_result["confidence"], 4), "drift_score": round(request.state.drift_score, 4)}


@app.post("/chat")
def chat(payload: ChatRequest, request: Request):
    if service is None:
        raise HTTPException(status_code=503, detail="Support service is still starting")
    request_id = uuid.uuid4().hex
    release = active_release()
    request.state.model_version = release["active_model_version"]
    request.state.drift_score = _drift_score(payload.message)
    started = time.perf_counter()
    try:
        version = release["active_model_version"]
        active_service = versioned_services[version]
        result = active_service.process(payload.message, payload.language)
        duration_ms = (time.perf_counter() - started) * 1000
        db.log_request(result["intent"], result["sentiment"], duration_ms, result["escalated"], request_id)
        result["response_time_ms"] = round(duration_ms, 2)
        return result
    except Exception:
        logger.exception("Chat processing failed request_id=%s", request_id)
        raise HTTPException(status_code=500, detail="We couldn't process that message. Please try again or contact support.")


@app.get("/orders/{order_id}")
def get_order(order_id: str, x_order_verification: str = Header(min_length=4, max_length=12)):
    if not order_id.strip() or len(order_id) > 40:
        raise HTTPException(status_code=422, detail="Invalid order reference")
    order = db.get_order(order_id, x_order_verification)
    if order is None:
        # Same response for unknown ID and wrong code to avoid order enumeration.
        raise HTTPException(status_code=404, detail="Order not found or verification failed")
    return order


@app.get("/tickets", dependencies=[Depends(require_admin)])
def get_tickets(limit: int = Query(default=100, ge=1, le=200)):
    return {"tickets": db.list_tickets(limit)}


@app.patch("/tickets/{ticket_id}", dependencies=[Depends(require_admin)])
def update_ticket(ticket_id: str, payload: TicketUpdate):
    if not db.update_ticket(ticket_id, payload.status):
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"ticket_id": ticket_id, "status": payload.status}


@app.get("/admin/metrics", dependencies=[Depends(require_admin)])
def get_metrics():
    return db.metrics()


@app.get("/monitoring/summary", dependencies=[Depends(require_admin)])
def monitoring_summary():
    return telemetry.report()
