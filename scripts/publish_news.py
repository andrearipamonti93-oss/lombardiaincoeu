import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "data" / "news_draft.json"
NEWS = ROOT / "data" / "news.json"


def main():
    draft = json.loads(DRAFT.read_text(encoding="utf-8"))
        if draft.get("stato") == "nessuna notizia nuova":
        print("Nessuna notizia nuova: niente da pubblicare.")
        return

    required = [
        "id",
        "titolo_lombardo",
        "riepilogo_lombardo",
        "fonte_url"
    ]

    for field in required:
        if not draft.get(field):
            raise ValueError(f"Campo mancante: {field}")

    if draft.get("stato") != "tradotta automaticamente":
        raise RuntimeError("La notizia non risulta tradotta.")

    if NEWS.exists():
        news = json.loads(NEWS.read_text(encoding="utf-8"))
    else:
        news = []

    if not isinstance(news, list):
        raise ValueError("Il file news.json non contiene un elenco.")

    if any(item.get("id") == draft["id"] for item in news):
        print("Notizia già pubblicata: nessuna modifica.")
        return

    article = {
        "id": draft["id"],
        "title": draft["titolo_lombardo"],
        "summary": draft["riepilogo_lombardo"],
        "date": draft.get("data", ""),
        "category": draft.get("categoria", ""),
        "source": draft.get("fonte", ""),
        "source_url": draft["fonte_url"]
    }

    news.insert(0, article)

    NEWS.write_text(
        json.dumps(news, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    print("Notizia aggiunta a news.json:", article["title"])


if __name__ == "__main__":
    main()
