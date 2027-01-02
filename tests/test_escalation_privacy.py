import re

from app.db.database import Database
from app.services.support import SupportService


class FakeClassifier:
    def predict(self, text):
        return {"intent": "damaged_item" if "broken" in text.lower() else "refund", "confidence": .95}


class LowConfidenceClassifier:
    def predict(self, text):
        return {"intent": "return", "confidence": .22}


class FakeSentiment:
    def predict(self, text):
        return {"sentiment": "negative", "confidence": .9}


class FakeRetriever:
    mode = "test"
    def retrieve(self, query):
        return [{"source": "refunds.md", "chunk": 0, "score": .8, "text": "Refunds are reviewed after return inspection."}]


class FakeGenerator:
    last_question = None
    def generate(self, question, passages, language):
        self.last_question = question
        return "Refunds are reviewed after return inspection.", "test", True


def test_payment_and_sensitive_messages_escalate_without_sensitive_logs(tmp_path):
    db = Database(tmp_path / "privacy.sqlite3")
    db.initialize()
    service = SupportService(db, FakeClassifier(), FakeSentiment(), FakeRetriever(), FakeGenerator())
    for message in ["I was charged twice for this payment", "My password and OTP are 123456"]:
        result = service.process(message)
        assert result["escalated"] is True
        assert result["ticket_id"]
    with db.connect() as conn:
        log = conn.execute("SELECT COUNT(*) FROM operational_logs").fetchone()[0]
        stored = conn.execute("SELECT message FROM support_tickets").fetchall()
    assert log == 0
    assert len(stored) == 2
    assert "123456" not in repr(stored)


def test_damaged_items_escalate_for_human_review(tmp_path):
    db = Database(tmp_path / "escalation.sqlite3")
    db.initialize()
    service = SupportService(db, FakeClassifier(), FakeSentiment(), FakeRetriever(), FakeGenerator())
    response = service.process("The headphones arrived broken")
    assert response["intent"] == "damaged_item"
    assert response["escalated"] is True
    assert response["escalation_reason"] == "damaged_item_review"


def test_ambiguous_message_requests_clarification_without_creating_ticket(tmp_path):
    db = Database(tmp_path / "clarification.sqlite3")
    db.initialize()
    service = SupportService(db, LowConfidenceClassifier(), FakeSentiment(), FakeRetriever(), FakeGenerator())

    result = service.process("hello how to some items", "English")

    assert result["clarification_required"] is True
    assert result["escalated"] is False
    assert result["ticket_id"] is None
    assert "Which one" in result["response"]
    with db.connect() as conn:
        assert conn.execute("SELECT COUNT(*) FROM support_tickets").fetchone()[0] == 0


def test_ambiguous_roman_urdu_message_gets_roman_urdu_clarification(tmp_path):
    db = Database(tmp_path / "clarification-roman.sqlite3")
    db.initialize()
    service = SupportService(db, LowConfidenceClassifier(), FakeSentiment(), FakeRetriever(), FakeGenerator())

    result = service.process("Salam, mujhe madad chahiye", "Roman Urdu")

    assert result["clarification_required"] is True
    assert result["escalated"] is False
    assert "Aapko kis cheez" in result["response"]


def test_personal_data_is_redacted_before_generator_call(tmp_path, monkeypatch):
    # Keep this test focused on the downstream scrubber; normal service policy
    # escalates detected contact details before any hosted-model call.
    monkeypatch.setattr("app.services.support.SENSITIVE_PATTERN", re.compile(r"password", re.I))
    db = Database(tmp_path / "provider-privacy.sqlite3")
    db.initialize()
    generator = FakeGenerator()
    service = SupportService(db, FakeClassifier(), FakeSentiment(), FakeRetriever(), generator)
    service.process("Please explain the refund policy; email me at user@example.com or call 03001234567")
    assert "user@example.com" not in generator.last_question
    assert "03001234567" not in generator.last_question
    assert "[redacted email]" in generator.last_question
    assert "[redacted phone]" in generator.last_question
