"""One-command setup for local synthetic data, models, SQLite and policy index."""
import csv
from pathlib import Path

from app.core.config import ROOT
from app.db.database import Database
from app.nlp.classifier import train_intent_model
from app.nlp.sentiment import train_sentiment_model
from app.rag.retriever import ingest_policies
from scripts.generate_dataset import main as generate_data


def main():
    generate_data()
    intent_metrics = train_intent_model()
    real_sentiment_path = ROOT / "data" / "real_world_sentiment.csv"
    sentiment_metrics = train_sentiment_model(
        csv_path=real_sentiment_path if real_sentiment_path.exists() else None,
        fit_on_all=real_sentiment_path.exists(),
    )
    db = Database()
    db.initialize()
    with (ROOT / "data" / "orders.csv").open(encoding="utf-8", newline="") as file:
        db.seed_orders(list(csv.DictReader(file)))
    print({"intent_validation": intent_metrics, "sentiment_validation": sentiment_metrics, "rag_index": ingest_policies(), "database": str(db.path)})


if __name__ == "__main__":
    main()
