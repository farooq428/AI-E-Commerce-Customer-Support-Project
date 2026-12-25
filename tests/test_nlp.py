from app.nlp.preprocess import clean_text
from app.nlp.classifier import IntentClassifier
from app.nlp.sentiment import SentimentAnalyzer


def test_text_cleaning_preserves_roman_urdu_words():
    assert clean_text("Mera ORDER kahan hai???") == "mera order kahan hai???"


def test_trained_models_load_and_predict():
    assert IntentClassifier().predict("Mera order kahan hai?")["intent"] in {"order_status", "delivery_delay", "other"}
    assert SentimentAnalyzer().predict("I am very upset and frustrated")["sentiment"] in {"negative", "neutral", "positive"}


def test_common_roman_urdu_and_spelling_variations():
    classifier = IntentClassifier()
    assert classifier.predict("Mera parsal abhi tak nahi aya")["intent"] == "delivery_delay"
    assert classifier.predict("Refund kab ayega")["intent"] == "refund"
    assert classifier.predict("Order cancel krna hai")["intent"] == "cancellation"
    assert SentimentAnalyzer().predict("bohat pareshan hun, parcel nahi mila")["sentiment"] == "negative"
