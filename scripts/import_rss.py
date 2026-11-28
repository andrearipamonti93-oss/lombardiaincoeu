
import hashlib
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

FEED_URL = "https://ec.europa.eu/commission/presscorner/api/rss?language=it"
INBOX = Path("data/inbox.json")


def clean(value):
    value = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", value).strip()


def main():
        if __import__("os").environ.get("GITHUB_EVENT_NAME") == "schedule":
        now = datetime.now(ZoneInfo("Europe/Rome"))
        if now.hour not in (9, 17):
            print("Non è l'orario previsto: salto questo controllo.")
            return
    request = urllib.request.Request(
        FEED_URL,
        headers={"User-Agent": "Lombardia-incoe/1.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        root = ET.fromstring(response.read())

    if INBOX.exists():
        existing = json.loads(INBOX.read_text(encoding="utf-8"))
    else:
        existing = []

    known = {item["id"] for item in existing}
    added = []

    for element in root.iter():
        if element.tag.split("}")[-1].lower() != "item":
            continue

        values = {
            child.tag.split("}")[-1].lower(): clean(
                "".join(child.itertext())
            )
            for child in element
        }

        title = values.get("title", "")
        link = values.get("link", "")
        description = values.get("description", "")
        date = values.get("pubdate", "")

        if not title or not link.startswith("https://"):
            continue

        item_id = hashlib.sha256(link.encode()).hexdigest()[:16]

        if item_id in known:
            continue

        added.append({
            "id": item_id,
            "title_originale": title,
            "descrizione_originale": description[:1200],
            "date_originale": date,
            "category": "Europa",
            "source": "Commissione europea",
            "source_url": link,
            "stato": "da verificare e tradurre in lombardo"
        })

        known.add(item_id)

    if added:
        INBOX.parent.mkdir(parents=True, exist_ok=True)
        INBOX.write_text(
            json.dumps(added + existing, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )

    print(f"Nuove notizie importate: {len(added)}")


if __name__ == "__main__":
    main()
