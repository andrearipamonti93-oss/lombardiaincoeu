
import json
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INBOX = ROOT / "data" / "inbox.json"
OUTPUT = ROOT / "data" / "news_draft.json"

EXCLUDED_WORDS = (
    "speech",
    "keynote",
    "statement",
    "daily news",
    "discorso",
    "dichiarazione",
)


def parse_date(value):
    try:
        return parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return datetime.min


def is_candidate(item):
    title = item.get("title_originale", "").strip()
    description = item.get("descrizione_originale", "").strip()
    url = item.get("source_url", "").strip()

    if not title or not description or not url.startswith("https://"):
        return False

    if any(word in title.lower() for word in EXCLUDED_WORDS):
        return False

    return True


def main():
    if not INBOX.exists():
        raise FileNotFoundError("Archivio delle notizie non trovato.")

    items = json.loads(INBOX.read_text(encoding="utf-8"))
    candidates = [item for item in items if is_candidate(item)]

    if not candidates:
        raise RuntimeError("Nessuna notizia adatta trovata.")

    selected = max(
        candidates,
        key=lambda item: parse_date(item.get("date_originale", ""))
    )

    draft = {
        "id": selected["id"],
        "titolo_originale": selected["title_originale"],
        "testo_originale": selected["descrizione_originale"],
        "data": selected.get("date_originale", ""),
        "categoria": selected.get("category", ""),
        "fonte": selected.get("source", ""),
        "fonte_url": selected["source_url"],
        "titolo_lombardo": "",
        "riepilogo_lombardo": "",
        "stato": "bozza da tradurre e verificare"
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(draft, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    print("Bozza creata:", OUTPUT)
    print("Notizia selezionata:", draft["titolo_originale"])


if __name__ == "__main__":
    main()
