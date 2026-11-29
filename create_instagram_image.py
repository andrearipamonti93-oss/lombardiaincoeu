
import json
import urllib.request
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "data" / "news_draft.json"
OUTPUT = ROOT / "instagram" / "bozza.jpg"
CAPTION = ROOT / "instagram" / "didascalia.txt"
SIZE = 1080


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    path = Path("/usr/share/fonts/truetype/dejavu") / name
    return ImageFont.truetype(str(path), size)


def wrap(draw, text, f, max_width):
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=f)[2] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def main():
    data = json.loads(CONFIG.read_text(encoding="utf-8"))

    required = ["titolo_lombardo", "riepilogo_lombardo", "fonte", "fonte_url"]
    for key in required:
        if not data.get(key):
            raise ValueError(f"Campo mancante: {key}")

    image_url = "https://commons.wikimedia.org/wiki/Special:FilePath/Skyline_di_Milano%2C_visto_dal_tetto_della_stazione_centrale.jpg"
    request = urllib.request.Request(image_url, headers={"User-Agent": "Lombardia-incoe/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        photo = Image.open(BytesIO(response.read())).convert("RGB")

    w, h = photo.size
    side = min(w, h)
    photo = photo.crop((
        (w-side)//2, (h-side)//2,
        (w+side)//2, (h+side)//2
    )).resize((SIZE, SIZE), Image.Resampling.LANCZOS)

    photo = photo.convert("RGBA")
    overlay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle((0, 520, SIZE, SIZE), fill=(0, 0, 0, 165))
    photo = Image.alpha_composite(photo, overlay)
    draw = ImageDraw.Draw(photo)

    draw.rounded_rectangle(
        (55, 55, 430, 120), radius=16, fill=(23, 61, 50, 235)
    )
    draw.text((75, 68), "LOMBARDIA INCÖ",
              font=font(31, True), fill="white")

    f = font(66, True)
    lines = wrap(draw, data["titolo_lombardo"], f, 960)
    while len(lines) > 4 and f.size > 46:
        f = font(f.size - 4, True)
        lines = wrap(draw, data["titolo_lombardo"], f, 960)

    y = SIZE - 75 - len(lines) * int(f.size * 1.2)
    for line in lines:
        draw.text((58, y), line, font=f, fill="white")
        y += int(f.size * 1.2)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    photo.convert("RGB").save(OUTPUT, "JPEG", quality=91)

    caption = (
        f"{data['titolo_lombardo']}\n\n"
        f"{data['riepilogo_lombardo']}\n\n"
        f"Font: {data['fonte']}\n"
        f"{data['fonte_url']}\n"
    )

    CAPTION.parent.mkdir(parents=True, exist_ok=True)
    CAPTION.write_text(caption, encoding="utf-8")

    print("Immagine creata:", OUTPUT)
    print("Didascalia creata:", CAPTION)


if __name__ == "__main__":
    main()
