from app.db.database import Database


def test_order_lookup_requires_matching_code(tmp_path):
    db = Database(tmp_path / "test.sqlite3")
    db.initialize()
    db.seed_orders([{"order_id": "ORD-TEST", "verification_code": "1234", "item_name": "Demo Item", "order_date": "2026-01-01", "order_status": "shipped", "delivery_status": "in transit"}])
    assert db.get_order("ORD-TEST", "1234")["item_name"] == "Demo Item"
    assert db.get_order("ORD-TEST", "0000") is None
    assert db.get_order("ORD-OTHER", "1234") is None


def test_ticket_and_operational_log_exclude_message_from_metrics(tmp_path):
    db = Database(tmp_path / "test.sqlite3")
    db.initialize()
    ticket = db.create_ticket("payment_issue", "private test message", "high")
    db.log_request("refund", "negative", 24.0, True)
    assert ticket["ticket_id"].startswith("TKT-")
    metrics = db.metrics()
    assert metrics["total_queries"] == 1
    assert "private test message" not in repr(metrics)
