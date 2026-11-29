import json
import os
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "news_draft.json"
MODEL = "gemini-3.1-flash-lite"


def main():
    if not INPUT.exists():
        raise FileNotFoundError("File news_draft.json non trovato.")

    data = json.loads(INPUT.read_text(encoding="utf-8"))

    if data.get("stato") == "nessuna notizia nuova":
        print("Nessuna notizia nuova: salto la traduzione.")
        return

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Chiave GEMINI_API_KEY non trovata.")

    prompt = f"""
Sei un traduttore professionista di lombardo, con particolare attenzione
alla varietà milanese e brianzola.

Devi preparare una notizia per il sito Lombardia incö.

REGOLE:
- Traduci il titolo in lombardo naturale e comprensibile.
- Scrivi un riepilogo di 3-5 frasi in lombardo.
- Usa preferibilmente forme milanesi e brianzole.
- Mantieni un'ortografia coerente all'interno del testo.
- Non tradurre i nomi propri, le sigle e i nomi ufficiali.
- Conserva esattamente date, numeri e informazioni tecniche.
- Non aggiungere informazioni che non compaiono nel testo originale.
- Non inventare dichiarazioni, conseguenze o dettagli.
- Se un passaggio è poco chiaro, mantienilo semplice e prudente.
- Non copiare il testo originale: crea un riepilogo autonomo.

TITOLO ORIGINALE:
{data["titolo_originale"]}

TESTO ORIGINALE:
{data["testo_originale"]}

Restituisci esclusivamente un oggetto JSON con queste due proprietà:
"titolo_lombardo"
"riepilogo_lombardo"
"""

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent?key={api_key}"
    )

    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ],
        "generationConfig": {
            "temperature": 0.3,
            "responseMimeType": "application/json",
            "maxOutputTokens": 900
        }
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        print("Errore Gemini:", error.code)
        print(error.read().decode("utf-8")[:1500])
        raise

    text = result["candidates"][0]["content"]["parts"][0]["text"]
    translation = json.loads(text)

    title = translation.get("titolo_lombardo", "").strip()
    summary = translation.get("riepilogo_lombardo", "").strip()

    if not title or not summary:
        raise RuntimeError("Gemini non ha restituito entrambi i testi.")

    data["titolo_lombardo"] = title
    data["riepilogo_lombardo"] = summary
    data["stato"] = "tradotta automaticamente"

    INPUT.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    print("Traduzione completata.")
    print("Titolo:", title)


if __name__ == "__main__":
    main()
