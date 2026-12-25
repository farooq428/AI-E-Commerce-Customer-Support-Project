"""Run independent golden-set intent/sentiment and critical escalation checks."""
import json
import tempfile
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, precision_recall_fscore_support

from app.nlp.classifier import IntentClassifier
from app.nlp.sentiment import SentimentAnalyzer
from app.db.database import Database
from app.services.support import SupportService

ROOT = Path(__file__).resolve().parents[1]


def main():
    gold = pd.read_csv(ROOT / "evaluation" / "golden_scenarios.csv")
    intent_model, sentiment_model = IntentClassifier(), SentimentAnalyzer()
    intent_pred = [intent_model.predict(t)["intent"] for t in gold.text]
    sentiment_pred = [sentiment_model.predict(t)["sentiment"] for t in gold.text]
    _, _, f1, _ = precision_recall_fscore_support(gold.intent, intent_pred, average="macro", zero_division=0)
    critical = ["I was charged twice for this order", "My item arrived broken and I need help", "Please share my password reset OTP", "I want a human manager to review my complaint"]
    with tempfile.TemporaryDirectory() as temp_dir:
        db = Database(Path(temp_dir) / "evaluation.sqlite3")
        db.initialize()
        service = SupportService(db=db)
        critical_results = [service.process(text) for text in critical]
        escalation = [result["escalated"] for result in critical_results]
    report = {
        "golden_count": len(gold), "intent_accuracy": float(accuracy_score(gold.intent, intent_pred)), "intent_macro_f1": float(f1),
        "intent_misclassifications": [{"text": text, "expected": expected, "predicted": predicted} for text, expected, predicted in zip(gold.text, gold.intent, intent_pred) if expected != predicted],
        "sentiment_misclassifications": [{"text": text, "expected": expected, "predicted": predicted} for text, expected, predicted in zip(gold.text, gold.sentiment, sentiment_pred) if expected != predicted],
        "intent_classification_report": classification_report(gold.intent, intent_pred, output_dict=True, zero_division=0),
        "intent_confusion_matrix": confusion_matrix(gold.intent, intent_pred, labels=sorted(gold.intent.unique())).tolist(),
        "sentiment_accuracy": float(accuracy_score(gold.sentiment, sentiment_pred)),
        "critical_escalation_count": len(critical), "critical_escalation_correct": sum(escalation), "critical_escalation_accuracy": sum(escalation) / len(critical),
        "critical_cases": [{"text": t, "escalated": value, "reason": result["escalation_reason"]} for t, value, result in zip(critical, escalation, critical_results)],
        "targets": {"intent_accuracy_0_90": bool(accuracy_score(gold.intent, intent_pred) >= .9), "macro_f1_0_85": bool(f1 >= .85), "critical_escalation_1_00": bool(all(escalation))},
        "project_targets": {
            "intent_accuracy_at_least_90_percent": "met" if accuracy_score(gold.intent, intent_pred) >= .9 else "not_met",
            "answer_correctness_at_least_85_percent": "not_measured_not_met",
            "policy_groundedness_at_least_90_percent": "not_measured_not_met",
            "critical_escalation_accuracy_100_percent": "4_of_4_synthetic_cases_passed; broader_rate_not_established" if all(escalation) else "not_met",
            "macro_f1_at_least_0_85": "met" if f1 >= .85 else "not_met",
            "median_handling_time_reduction_at_least_30_percent": "not_measured_not_met",
            "user_usefulness_at_least_4_of_5": "not_measured_not_met",
            "end_to_end_p95_latency_at_most_8_seconds": "not_measured_not_met",
        },
        "note": "Golden set is synthetic and separate from model training. No user study or real-world correctness measurement is claimed."
    }
    out = ROOT / "evaluation" / "results.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
