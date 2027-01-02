import re
import hmac
from typing import Any

from app.db.database import Database
from app.nlp.classifier import IntentClassifier
from app.nlp.sentiment import SentimentAnalyzer
from app.rag.retriever import PolicyRetriever
from app.services.llm import ResponseGenerator, INJECTION_PATTERNS

PAYMENT_PATTERN = re.compile(r"\b(payment failed|payment issue|payment problem|payment do dafa|charged twice|double charge|charged|money deducted|amount deducted|paid but|payment not|payment cut|payment nahi|do dafa cut|transaction|card details|bank account|credit card|debit card|fraud|unauthorized transaction)\b", re.I)
SENSITIVE_PATTERN = re.compile(r"\b(password|passcode|otp|one[- ]time code|national id|cnic|identity number|bank pin|bank account|account number|card number|card details|iban|cvv|security code|email address|phone number)\b|\b(?:\+?92|0)?3\d{2}[- ]?\d{7}\b|\b\d{5}-\d{7}-\d\b|\b\d{13}\b|\b(?:\d[ -]*?){13,19}\b|\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", re.I)
COMPLAINT_PATTERN = re.compile(r"\b(supervisor|manager|complaint|legal action|lawyer|unacceptable|angry|furious|frustrated|disappointed)\b", re.I)
DAMAGED_INTENTS = {"damaged_item"}
POLICY_INTENTS = {"delivery_delay", "cancellation", "return", "refund"}


def redact_personal_data(text: str) -> str:
    """Best-effort PII scrubbing before ticket persistence or hosted model calls."""
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", "[redacted email]", text)
    text = re.sub(r"\b\d{5}-\d{7}-\d\b", "[redacted identity number]", text)
    text = re.sub(r"\b(?:\+?92|0)?3\d{2}[- ]?\d{7}\b", "[redacted phone]", text)
    text = re.sub(r"\b(?:\d[ -]*?){13,19}\b", "[redacted payment number]", text)
    return text[:2000]


class SupportService:
    def __init__(self, db: Database | None = None, classifier: IntentClassifier | None = None, sentiment: SentimentAnalyzer | None = None, retriever: PolicyRetriever | None = None, generator: ResponseGenerator | None = None):
        self.db = db or Database()
        self.classifier = classifier or IntentClassifier()
        self.sentiment = sentiment or SentimentAnalyzer()
        self.retriever = retriever or PolicyRetriever()
        self.generator = generator or ResponseGenerator()

    def process(self, message: str, language: str = "English") -> dict[str, Any]:
        intent = self.classifier.predict(message)
        sentiment = self.sentiment.predict(message)
        text = message.strip()
        payment = bool(PAYMENT_PATTERN.search(text))
        sensitive = bool(SENSITIVE_PATTERN.search(text))
        injection = bool(INJECTION_PATTERNS.search(text))
        reason = None
        needs_clarification = False
        if payment:
            reason = "payment_issue"
        elif sensitive:
            reason = "sensitive_information"
        elif intent["intent"] in DAMAGED_INTENTS:
            reason = "damaged_item_review"
        elif intent["confidence"] < 0.30:
            needs_clarification = True
        elif sentiment["sentiment"] == "negative" and COMPLAINT_PATTERN.search(text):
            reason = "unresolved_complaint"

        sources = []
        generation_mode = "routing"
        if reason:
            safe_message = "[Sensitive request redacted; agent follow-up required]" if sensitive else redact_personal_data(text)
            ticket = self.db.create_ticket(reason, safe_message, "high" if payment or sensitive else "normal")
            response = f"I've sent this to our human support team for review. Your ticket is {ticket['ticket_id']}. Please don't share passwords, OTPs, or full payment details here."
            if language.lower().startswith("roman"):
                response = f"Yeh mamla human support ko bhej diya hai. Aapka ticket {ticket['ticket_id']} hai. Password, OTP ya mukammal payment details yahan share na karein."
            escalated = True
        elif needs_clarification:
            response = "I can help with an order, delivery, cancellation, return, or refund. Which one do you need help with?"
            if language.lower().startswith("roman"):
                response = "Main order, delivery, cancellation, return, ya refund mein madad kar sakta hun. Aapko kis cheez mein madad chahiye?"
            escalated = False
        elif intent["intent"] == "order_status":
            response = "I can check order status securely on the Order Tracking page. Enter your order reference and its verification code there; I won't guess or disclose order details in chat."
            if language.lower().startswith("roman"):
                response = "Order status secure tareeqe se Order Tracking page par check karein. Wahan order reference aur verification code dein; main chat mein order details guess ya disclose nahi karunga."
            escalated = False
        elif intent["intent"] == "other":
            ticket = self.db.create_ticket("unclear_or_other", redact_personal_data(text), "normal")
            response = f"I couldn't resolve that from the available store policies, so I've asked a human agent to follow up. Ticket: {ticket['ticket_id']}."
            if language.lower().startswith("roman"):
                response = f"Available store policy se yeh masla solve nahi hua, is liye human agent follow up karega. Ticket: {ticket['ticket_id']}."
            escalated = True
        else:
            retrieved_query = text
            # Roman Urdu lexical queries may not align with English policy terms. Add a category hint.
            if language.lower().startswith("roman"):
                retrieved_query += " " + intent["intent"].replace("_", " ")
            sources = self.retriever.retrieve(retrieved_query)
            response, generation_mode, grounded = self.generator.generate(redact_personal_data(text), sources, "Roman Urdu" if language.lower().startswith("roman") else "English")
            escalated = not grounded
            if escalated:
                ticket = self.db.create_ticket("policy_information_unavailable", redact_personal_data(text), "normal")
                response += f" Ticket: {ticket['ticket_id']}."
        return {"response": response, "intent": intent["intent"], "intent_confidence": round(intent["confidence"], 4), "sentiment": sentiment["sentiment"], "sentiment_confidence": round(sentiment["confidence"], 4), "escalated": escalated, "escalation_reason": reason, "clarification_required": needs_clarification, "ticket_id": ticket["ticket_id"] if escalated else None, "sources": [{"source": p["source"], "chunk": p["chunk"], "score": p["score"]} for p in sources], "generation_mode": generation_mode, "retrieval_mode": self.retriever.mode}
