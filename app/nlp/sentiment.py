import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

from app.nlp.preprocess import clean_text

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "sentiment_model.joblib"
POSITIVE_CUES = ("thank you", "thanks", "appreciate", "great", "really good", "happy", "shukriya", "meherbani", "bohat acha", "acha, thank")
NEGATIVE_CUES = ("upset", "frustrat", "angry", "furious", "unacceptable", "disappointed", "broken", "damaged", "crack", "leak", "dented", "not working", "too long", "not arrived", "not received", "did not get", "not come back", "no call", "promised din", "route pe atka", "date nikal", "guzar gayi", "payment do dafa", "payment cut", "credit show", "paisa abhi tak pending", "size sahi nahi", "nahi ki", "nahi aya", "nahi aaya", "nahi mila", "nahi pohancha", "pareshan", "naraz", "kharab", "toota", "box khula", "bohat dair")
NEUTRAL_CUES = ("could you tell", "could you share", "can i stop", "kindly void", "i would like to", "human agent", "speak with a human", "size chota", "size small", "how do i", "how can i", "what is", "is exchange allowed", "exchange allowed", "unopened product", "do you stock", "is gift", "custom order", "please let me know", "please guide me")


def build_pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(preprocessor=clean_text, ngram_range=(1, 2), min_df=1, sublinear_tf=True)),
        ("classifier", LogisticRegression(max_iter=1200, class_weight="balanced", C=2.0, random_state=42)),
    ])


def train_sentiment_model(csv_path: Path | str | None = None, model_path: Path | str = MODEL_PATH, fit_on_all: bool = False) -> dict:
    path = Path(csv_path) if csv_path else ROOT / "data" / "synthetic_messages.csv"
    df = pd.read_csv(path)
    train, valid = train_test_split(df, test_size=0.2, random_state=42, stratify=df["sentiment"])
    model = build_pipeline()
    model.fit(train["text"], train["sentiment"])
    pred = model.predict(valid["text"])
    precision, recall, f1, _ = precision_recall_fscore_support(valid["sentiment"], pred, average="macro", zero_division=0)
    target = Path(model_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fitted_size = len(train)
    if fit_on_all:
        model = build_pipeline()
        model.fit(df["text"], df["sentiment"])
        fitted_size = len(df)
    joblib.dump(model, target)
    metrics = {"accuracy": float(accuracy_score(valid["sentiment"], pred)), "precision_macro": float(precision), "recall_macro": float(recall), "f1_macro": float(f1), "train_size": len(train), "validation_size": len(valid), "final_fit_size": fitted_size}
    report_path = ROOT / "evaluation" / "sentiment_validation.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


class SentimentAnalyzer:
    def __init__(self, model_path: Path | str = MODEL_PATH, use_rules: bool = True):
        self.model = joblib.load(model_path) if Path(model_path).exists() else None
        self.use_rules = use_rules

    def predict(self, text: str) -> dict:
        normalized = clean_text(text)
        if self.use_rules and any(cue in normalized for cue in NEGATIVE_CUES):
            return {"sentiment": "negative", "confidence": 0.82}
        if self.use_rules and any(cue in normalized for cue in POSITIVE_CUES):
            return {"sentiment": "positive", "confidence": 0.82}
        if self.use_rules and any(cue in normalized for cue in NEUTRAL_CUES):
            return {"sentiment": "neutral", "confidence": 0.78}
        if self.model is None:
            return {"sentiment": "neutral", "confidence": 0.0}
        probs = self.model.predict_proba([text])[0]
        index = int(probs.argmax())
        return {"sentiment": str(self.model.classes_[index]), "confidence": float(probs[index])}
