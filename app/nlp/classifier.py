import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report

from app.nlp.preprocess import clean_text

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "intent_model.joblib"
INTENTS = ["order_status", "delivery_delay", "cancellation", "return", "refund", "damaged_item", "other"]
INTENT_CUES = [
    ("damaged_item", ("damaged", "damage", "broken", "crack", "leak", "not working", "doesn't work", "does not work", "not turn on", "dented", "defective", "faulty", "toota", "toot", "crushed", "box khula", "kharab aya", "kharab mila", "defective item")),
    ("refund", ("refund", "money back", "money still", "not come back", "payment reverse", "reverse payment", "amount account", "credit show", "bank statement", "money pending", "paisa pending", "paise wapas", "paisa wapis", "paisa wapas", "refund status")),
    ("cancellation", ("cancel", "cancell", "void this", "withdraw my", "withdraw this", "don't want", "do not want", "no longer want", "stop dispatch", "stop this purchase", "rok dein", "order rok", "cancel karna", "cancel krna", "booking mujhe nahi chahiye")),
    ("return", ("return", "exchange", "size mismatch", "ship an item", "send back", "send this back", "send it back", "wapis bhej", "wapas bhej", "wapis kar", "wapas kar", "size chota", "size small", "size sahi nahi", "doesn't fit", "does not fit")),
    ("delivery_delay", ("late", "delay", "delayed", "not arrived", "hasn't arrived", "has not arrived", "not received", "not come", "too long", "overdue", "date passed", "delivery date passed", "promised din", "route pe atka", "date nikal", "dair", "late ho", "nahi pohancha", "nahi pohncha", "nahi aya", "nahi aaya", "nahi mila", "guzar chuki")),
    ("order_status", ("track", "trace", "latest on purchase", "consignment", "order status", "order progress", "where is my", "where my", "my parcel is", "parcel kahan", "shipment status", "shipment is moving", "order update", "package update", "parcel status", "order ki current halat")),
    ("other", ("store in ", "store hours", "cash on delivery", "pay using cash", "large-size", "stock large", "gift wrapping", "product details", "product ki details", "product ki detail", "product information", "custom order", "new address", "naya address", "account address", "human agent", "speak with a human", "payment do dafa", "payment cut", "charged twice", "store contact", "contact number", "gift card", "discount", "choose a product")),
]


def build_pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(preprocessor=clean_text, ngram_range=(1, 2), min_df=1, sublinear_tf=True)),
        ("classifier", LogisticRegression(max_iter=1500, class_weight="balanced", C=3.0, random_state=42)),
    ])


def train_intent_model(csv_path: Path | str | None = None, model_path: Path | str = MODEL_PATH) -> dict:
    path = Path(csv_path) if csv_path else ROOT / "data" / "synthetic_messages.csv"
    df = pd.read_csv(path)
    train, valid = train_test_split(df, test_size=0.2, random_state=42, stratify=df["intent"])
    model = build_pipeline()
    model.fit(train["text"], train["intent"])
    pred = model.predict(valid["text"])
    precision, recall, f1, _ = precision_recall_fscore_support(valid["intent"], pred, average="macro", zero_division=0)
    metrics = {
        "accuracy": float(accuracy_score(valid["intent"], pred)),
        "precision_macro": float(precision),
        "recall_macro": float(recall),
        "f1_macro": float(f1),
        "labels": sorted(df["intent"].unique().tolist()),
        "confusion_matrix": confusion_matrix(valid["intent"], pred, labels=sorted(df["intent"].unique())).tolist(),
        "classification_report": classification_report(valid["intent"], pred, output_dict=True, zero_division=0),
        "train_size": len(train),
        "validation_size": len(valid),
    }
    target = Path(model_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, target)
    report_path = ROOT / "evaluation" / "intent_validation.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


class IntentClassifier:
    def __init__(self, model_path: Path | str = MODEL_PATH, use_rules: bool = True):
        self.model_path = Path(model_path)
        self.model = joblib.load(self.model_path) if self.model_path.exists() else None
        self.use_rules = use_rules

    def predict(self, text: str) -> dict:
        normalized = clean_text(text)
        if self.use_rules:
            for label, cues in INTENT_CUES:
                if any(cue in normalized for cue in cues):
                    return {"intent": label, "confidence": 0.94}
        if self.model is None:
            return {"intent": "other", "confidence": 0.0}
        probabilities = self.model.predict_proba([text])[0]
        index = int(probabilities.argmax())
        return {"intent": str(self.model.classes_[index]), "confidence": float(probabilities[index])}
