"""Download, record provenance, and train sentiment on real TweetEval posts.

TweetEval sentiment is real English Twitter text with human sentiment labels. It is
not e-commerce-specific or bilingual, so results must not be read as store-support
accuracy. The official training split fits the model; validation/test splits are
kept held out and only used for measurement.
"""
import hashlib
import json
from pathlib import Path

import pandas as pd
import requests
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score

from app.core.config import ROOT
from app.nlp.sentiment import train_sentiment_model

REPO_COMMIT = "3eb5e91dd5070b5a5931df4e70cbab5978e3c50c"
BASE_URL = f"https://raw.githubusercontent.com/cardiffnlp/tweeteval/{REPO_COMMIT}/datasets/sentiment"
LABELS = {0: "negative", 1: "neutral", 2: "positive"}
DATA_DIR = ROOT / "data" / "external" / "tweeteval_sentiment"
TRAIN_CSV = ROOT / "data" / "real_world_sentiment.csv"
MODEL_PATH = ROOT / "models" / "sentiment_model.joblib"
REPORT_PATH = ROOT / "evaluation" / "real_world_sentiment_report.json"


def fetch_split(split: str) -> tuple[list[str], list[int], dict[str, str]]:
    artifacts = {}
    values = {}
    for suffix in ("text", "labels"):
        name = f"{split}_{suffix}.txt"
        response = requests.get(f"{BASE_URL}/{name}", timeout=60)
        response.raise_for_status()
        content = response.content
        (DATA_DIR / name).write_bytes(content)
        artifacts[name] = hashlib.sha256(content).hexdigest()
        values[suffix] = content.decode("utf-8-sig").splitlines()
    if len(values["text"]) != len(values["labels"]):
        raise ValueError(f"TweetEval {split}: text/label row counts differ")
    texts = [line.strip().strip('"') for line in values["text"]]
    labels = [int(value.strip()) for value in values["labels"]]
    unknown = sorted(set(labels) - LABELS.keys())
    if unknown:
        raise ValueError(f"Unexpected TweetEval label values: {unknown}")
    if any(not text for text in texts):
        raise ValueError(f"TweetEval {split}: empty text encountered")
    return texts, labels, artifacts


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    train_text, train_labels, train_hashes = fetch_split("train")
    val_text, val_labels, val_hashes = fetch_split("val")
    test_text, test_labels, test_hashes = fetch_split("test")

    training = pd.DataFrame({"text": train_text, "sentiment": [LABELS[n] for n in train_labels]})
    training.to_csv(TRAIN_CSV, index=False, encoding="utf-8")
    # Internal validation is recorded by the trainer; final artifact fits on the
    # complete official train split only. Official val/test remain unseen.
    metrics = train_sentiment_model(csv_path=TRAIN_CSV, model_path=MODEL_PATH, fit_on_all=True)

    # Evaluate without fitting on the official validation/test partitions.
    from app.nlp.sentiment import SentimentAnalyzer
    model = SentimentAnalyzer(model_path=MODEL_PATH, use_rules=False)
    report = {
        "dataset": "TweetEval / SemEval-2017 Task 4 sentiment",
        "source_url": f"https://github.com/cardiffnlp/tweeteval/tree/{REPO_COMMIT}/datasets/sentiment",
        "dataset_card": "https://huggingface.co/datasets/cardiffnlp/tweet_eval",
        "source_commit": REPO_COMMIT,
        "license": "CC BY 3.0 Unported for the sentiment subset; Twitter terms also apply",
        "domain_and_language": "Real English-language social-media posts; general Twitter sentiment, not specifically e-commerce or customer support.",
        "training_examples": len(train_text),
        "final_model_fit_examples": metrics["final_fit_size"],
        "validation_examples": len(val_text),
        "test_examples": len(test_text),
        "train_split_sha256": train_hashes,
        "validation_split_sha256": val_hashes,
        "test_split_sha256": test_hashes,
        "model_validation_metrics_from_training_function": metrics,
        "held_out_validation": evaluate(model, val_text, val_labels),
        "held_out_test": evaluate(model, test_text, test_labels),
        "caveat": "This retrains sentiment only. Intent labels for e-commerce support cannot be reliably mapped from this corpus; those still require authentic, consented, human-labeled support tickets. Do not treat TweetEval scores as in-domain customer-support performance.",
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key not in {"train_split_sha256", "validation_split_sha256", "test_split_sha256"}}, indent=2))


def evaluate(model, texts: list[str], labels: list[int]) -> dict:
    expected = [LABELS[label] for label in labels]
    predicted = [model.predict(text)["sentiment"] for text in texts]
    classes = ["negative", "neutral", "positive"]
    return {
        "accuracy": float(accuracy_score(expected, predicted)),
        "macro_f1": float(f1_score(expected, predicted, labels=classes, average="macro", zero_division=0)),
        "confusion_matrix_labels": classes,
        "confusion_matrix": confusion_matrix(expected, predicted, labels=classes).tolist(),
        "classification_report": classification_report(expected, predicted, labels=classes, output_dict=True, zero_division=0),
    }


if __name__ == "__main__":
    main()
