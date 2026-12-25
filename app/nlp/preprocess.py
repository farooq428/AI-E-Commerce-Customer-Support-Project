import re
import unicodedata


def clean_text(text: str) -> str:
    """Normalize common punctuation and whitespace without erasing Roman Urdu."""
    normalized = unicodedata.normalize("NFKC", text or "").lower()
    normalized = re.sub(r"https?://\S+|www\.\S+", " URL ", normalized)
    normalized = re.sub(r"[^\w\s'!?-]", " ", normalized, flags=re.UNICODE)
    return re.sub(r"\s+", " ", normalized).strip()
