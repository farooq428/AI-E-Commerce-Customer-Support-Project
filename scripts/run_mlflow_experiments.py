"""Track reproducible baseline and candidate model runs with local MLflow."""
import hashlib
import importlib.metadata
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

import mlflow
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, precision_recall_fscore_support

from app.core.config import ROOT
from app.nlp.classifier import IntentClassifier, train_intent_model
from app.nlp.sentiment import SentimentAnalyzer, train_sentiment_model
from app.release.registry import BASELINE_VERSION, CANDIDATE_VERSION

GOLD_PATH = ROOT / "evaluation" / "golden_scenarios.csv"
DATA_PATH = ROOT / "data" / "synthetic_messages.csv"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_revision() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return "unavailable"


def metrics_for(version: str, candidate: bool) -> dict:
    gold = pd.read_csv(GOLD_PATH)
    intent = IntentClassifier(use_rules=candidate)
    sentiment = SentimentAnalyzer(use_rules=candidate)
    intent_pred = [intent.predict(text)["intent"] for text in gold.text]
    sentiment_pred = [sentiment.predict(text)["sentiment"] for text in gold.text]
    precision, recall, f1, _ = precision_recall_fscore_support(gold.intent, intent_pred, average="macro", zero_division=0)
    result = {
        "golden_intent_accuracy": float(accuracy_score(gold.intent, intent_pred)),
        "golden_intent_precision_macro": float(precision),
        "golden_intent_recall_macro": float(recall),
        "golden_intent_macro_f1": float(f1),
        "golden_sentiment_accuracy": float(accuracy_score(gold.sentiment, sentiment_pred)),
        "golden_case_count": int(len(gold)),
        "intent_confusion_matrix": confusion_matrix(gold.intent, intent_pred, labels=sorted(gold.intent.unique())).tolist(),
        "intent_report": classification_report(gold.intent, intent_pred, output_dict=True, zero_division=0),
        "misclassifications": [{"text": text, "expected": expected, "predicted": predicted} for text, expected, predicted in zip(gold.text, gold.intent, intent_pred) if expected != predicted],
    }
    return result


def main():
    if not DATA_PATH.exists():
        from scripts.generate_dataset import main as generate
        generate()
    if not (ROOT / "models" / "intent_model.joblib").exists():
        train_intent_model()
    if not (ROOT / "models" / "sentiment_model.joblib").exists():
        train_sentiment_model()

    tracking_db = ROOT / "storage" / "mlflow.db"
    tracking_db.parent.mkdir(parents=True, exist_ok=True)
    tracking_uri = "sqlite:///" + tracking_db.as_posix()
    mlflow.set_tracking_uri(tracking_uri)
    experiment = mlflow.set_experiment("naya-support-version-comparison")
    dataset_hash = sha256(DATA_PATH)
    gold_hash = sha256(GOLD_PATH)
    git_sha = git_revision()
    model_path = ROOT / "models" / "intent_model.joblib"
    sentiment_path = ROOT / "models" / "sentiment_model.joblib"
    results = []

    for run_name, version, candidate in [
        ("baseline-1.0.0", BASELINE_VERSION, False),
        ("candidate-1.1.0", CANDIDATE_VERSION, True),
    ]:
        result = metrics_for(version, candidate)
        with mlflow.start_run(experiment_id=experiment.experiment_id, run_name=run_name) as run:
            mlflow.log_params({
                "model_version": version,
                "algorithm": "TF-IDF + LogisticRegression",
                "candidate_rule_layer": str(candidate).lower(),
                "validation_split_seed": 42,
                "training_examples": len(pd.read_csv(DATA_PATH)),
                "golden_examples": result["golden_case_count"],
                "python_version": platform.python_version(),
                "scikit_learn_version": importlib.metadata.version("scikit-learn"),
                "pandas_version": importlib.metadata.version("pandas"),
                "numpy_version": importlib.metadata.version("numpy"),
                "dataset_sha256": dataset_hash,
                "golden_sha256": gold_hash,
                "git_commit": git_sha,
            })
            mlflow.log_metrics({key: value for key, value in result.items() if isinstance(value, (int, float))})
            mlflow.set_tags({"release_stage": "baseline" if not candidate else "candidate", "data_origin": "synthetic", "source_revision": git_sha})
            mlflow.log_artifact(str(model_path), artifact_path="models/intent")
            mlflow.log_artifact(str(sentiment_path), artifact_path="models/sentiment")
            mlflow.log_dict({**result, "model_version": version, "model_sha256": sha256(model_path), "sentiment_model_sha256": sha256(sentiment_path)}, "evaluation/golden_metrics.json")
            mlflow.log_artifact(str(GOLD_PATH), artifact_path="datasets")
            results.append({"run_id": run.info.run_id, "run_name": run_name, "model_version": version, "metrics": {key: value for key, value in result.items() if isinstance(value, (int, float))}, "model_sha256": sha256(model_path)})

    baseline, candidate = results
    comparison = {
        "experiment": experiment.name,
        "tracking_uri": mlflow.get_tracking_uri(),
        "tracking_database": str(tracking_db),
        "runs": results,
        "delta_candidate_minus_baseline": {metric: round(candidate["metrics"][metric] - baseline["metrics"][metric], 6) for metric in candidate["metrics"] if metric in baseline["metrics"] and metric != "golden_case_count"},
        "candidate_beats_baseline_on_intent_accuracy": candidate["metrics"]["golden_intent_accuracy"] > baseline["metrics"]["golden_intent_accuracy"],
        "dataset_sha256": dataset_hash,
        "golden_sha256": gold_hash,
        "git_commit": git_sha,
        "note": "Two runs use the same trained estimator and data; candidate adds explicit bilingual phrase-routing rules. Golden results are a small synthetic benchmark, not external generalization evidence.",
    }
    output = ROOT / "evaluation" / "mlflow_run_comparison.json"
    output.write_text(json.dumps(comparison, indent=2), encoding="utf-8")
    print(json.dumps(comparison, indent=2))


if __name__ == "__main__":
    main()
