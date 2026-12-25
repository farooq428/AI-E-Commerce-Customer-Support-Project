import hashlib
import hmac
import json
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.core.config import get_settings


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Database:
    def __init__(self, path: Path | str | None = None):
        self.path = Path(path or get_settings().db_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys=ON")
        return connection

    @contextmanager
    def session(self):
        connection = self.connect()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.session() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    verification_hash TEXT NOT NULL,
                    item_name TEXT NOT NULL,
                    order_date TEXT NOT NULL,
                    order_status TEXT NOT NULL,
                    delivery_status TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS support_tickets (
                    ticket_id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    message TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'open',
                    priority TEXT NOT NULL DEFAULT 'normal',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS operational_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    intent TEXT NOT NULL,
                    sentiment TEXT NOT NULL,
                    response_ms REAL NOT NULL,
                    escalated INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS request_monitoring (
                    request_id TEXT PRIMARY KEY,
                    model_version TEXT NOT NULL,
                    status_code INTEGER NOT NULL,
                    latency_ms REAL NOT NULL,
                    drift_score REAL NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_ticket_created ON support_tickets(created_at);
                CREATE INDEX IF NOT EXISTS idx_log_created ON operational_logs(created_at);
                CREATE INDEX IF NOT EXISTS idx_monitoring_created ON request_monitoring(created_at);
            """)

    @staticmethod
    def _hash_code(code: str) -> str:
        return hashlib.sha256(code.strip().encode("utf-8")).hexdigest()

    def seed_orders(self, rows: list[dict[str, Any]]) -> None:
        with self.session() as conn:
            conn.executemany("""
                INSERT OR IGNORE INTO orders(order_id, verification_hash, item_name, order_date, order_status, delivery_status)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [(
                row["order_id"], self._hash_code(row["verification_code"]), row["item_name"],
                row["order_date"], row["order_status"], row["delivery_status"]
            ) for row in rows])

    def get_order(self, order_id: str, verification_code: str) -> dict[str, Any] | None:
        with self.session() as conn:
            row = conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id.strip().upper(),)).fetchone()
        if row is None or not hmac.compare_digest(row["verification_hash"], self._hash_code(verification_code)):
            return None
        return {key: row[key] for key in ("order_id", "item_name", "order_date", "order_status", "delivery_status")}

    def create_ticket(self, category: str, message: str, priority: str = "normal") -> dict[str, Any]:
        now = utc_now()
        ticket = {"ticket_id": f"TKT-{uuid.uuid4().hex[:8].upper()}", "category": category, "message": message[:2000], "status": "open", "priority": priority, "created_at": now, "updated_at": now}
        with self.session() as conn:
            conn.execute("INSERT INTO support_tickets VALUES (?, ?, ?, ?, ?, ?, ?)", tuple(ticket.values()))
        return ticket

    def list_tickets(self, limit: int = 100) -> list[dict[str, Any]]:
        with self.session() as conn:
            rows = conn.execute("SELECT ticket_id, category, message, status, priority, created_at, updated_at FROM support_tickets ORDER BY created_at DESC LIMIT ?", (min(max(limit, 1), 200),)).fetchall()
        return [dict(row) for row in rows]

    def update_ticket(self, ticket_id: str, status: str) -> bool:
        with self.session() as conn:
            cursor = conn.execute("UPDATE support_tickets SET status=?, updated_at=? WHERE ticket_id=?", (status, utc_now(), ticket_id))
        return cursor.rowcount > 0

    def log_request(self, intent: str, sentiment: str, response_ms: float, escalated: bool, request_id: str | None = None) -> None:
        # Store operational metadata only; customer message text is deliberately excluded.
        with self.session() as conn:
            conn.execute("INSERT INTO operational_logs(request_id, intent, sentiment, response_ms, escalated, created_at) VALUES (?, ?, ?, ?, ?, ?)", (request_id or uuid.uuid4().hex, intent, sentiment, response_ms, int(escalated), utc_now()))

    def log_monitoring(self, request_id: str, model_version: str, status_code: int, latency_ms: float, drift_score: float = 0.0) -> None:
        with self.session() as conn:
            conn.execute("INSERT OR REPLACE INTO request_monitoring(request_id, model_version, status_code, latency_ms, drift_score, created_at) VALUES (?, ?, ?, ?, ?, ?)", (request_id, model_version, status_code, latency_ms, drift_score, utc_now()))

    def monitoring_rows(self, limit: int = 1000) -> list[dict[str, Any]]:
        with self.session() as conn:
            rows = conn.execute("SELECT request_id, model_version, status_code, latency_ms, drift_score, created_at FROM request_monitoring ORDER BY created_at DESC LIMIT ?", (min(max(limit, 1), 5000),)).fetchall()
        return [dict(row) for row in rows]

    def metrics(self) -> dict[str, Any]:
        with self.session() as conn:
            total = conn.execute("SELECT COUNT(*) FROM operational_logs").fetchone()[0]
            intent_rows = conn.execute("SELECT intent, COUNT(*) AS count FROM operational_logs GROUP BY intent").fetchall()
            sentiment_rows = conn.execute("SELECT sentiment, COUNT(*) AS count FROM operational_logs GROUP BY sentiment").fetchall()
            ticket_count = conn.execute("SELECT COUNT(*) FROM support_tickets WHERE status='open'").fetchone()[0]
            avg = conn.execute("SELECT AVG(response_ms) FROM operational_logs").fetchone()[0]
            recent = conn.execute("SELECT intent, sentiment, response_ms, escalated, created_at FROM operational_logs ORDER BY id DESC LIMIT 20").fetchall()
            tickets = conn.execute("SELECT ticket_id, category, status, priority, created_at FROM support_tickets ORDER BY created_at DESC LIMIT 10").fetchall()
        return {"total_queries": total, "intent_distribution": {r["intent"]: r["count"] for r in intent_rows}, "sentiment_distribution": {r["sentiment"]: r["count"] for r in sentiment_rows}, "open_tickets": ticket_count, "average_response_ms": round(avg or 0, 2), "recent_queries": [dict(r) for r in recent], "recent_tickets": [dict(r) for r in tickets]}
