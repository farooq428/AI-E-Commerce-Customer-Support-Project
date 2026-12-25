import csv
import hmac
import logging
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.core.config import ROOT, get_settings
from app.db.database import Database
from app.nlp.classifier import IntentClassifier, train_intent_model
from app.nlp.sentiment import SentimentAnalyzer, train_sentiment_model
from app.services.support import SupportService

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("support-api")
db = Database()
service: SupportService | None = None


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
    global service
    initialize_demo_assets()
    service = SupportService(db=db, classifier=IntentClassifier(), sentiment=SentimentAnalyzer())
    yield


app = FastAPI(title="Pakistani E-Commerce Support API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"], allow_credentials=False, allow_methods=["GET", "POST", "PATCH"], allow_headers=["Content-Type", "X-Admin-Token", "X-Order-Verification"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=2000)
    language: Literal["English", "Roman Urdu"] = "English"


class TicketUpdate(BaseModel):
    status: Literal["open", "in_progress", "resolved"]


def require_admin(x_admin_token: str | None = Header(default=None)) -> None:
    expected = get_settings().admin_token
    if expected and (not x_admin_token or not hmac.compare_digest(x_admin_token, expected)):
        raise HTTPException(status_code=401, detail="Admin authentication required")


@app.get("/health")
def health():
    return {"status": "ok", "service": "support-api", "database": "sqlite", "vector_mode": service.retriever.mode if service else "starting"}


@app.post("/chat")
def chat(payload: ChatRequest):
    if service is None:
        raise HTTPException(status_code=503, detail="Support service is still starting")
    request_id = uuid.uuid4().hex
    started = time.perf_counter()
    try:
        result = service.process(payload.message, payload.language)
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
