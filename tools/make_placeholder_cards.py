"""Generates simple placeholder images for every card in data/cards.json.

Run from the project root:   python tools/make_placeholder_cards.py
Needs Pillow:                pip install pillow

Replace the generated PNGs with real artwork later (same file name, same size).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.cards.card import CARD_SIZE, RARITY_COLORS, load_cards  # noqa: E402

FONT_CANDIDATES = [
    "DejaVuSans-Bold.ttf",
    "arialbd.ttf",
    "Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def get_font(size: int) -> ImageFont.ImageFont:
    for name in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    lines, current = [], ""
    for word in text.split():
        test = f"{current} {word}".strip()
        if draw.textlength(test, font=font) <= max_width:
            current = test
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_centered(draw, text, font, y, width, fill):
    x = (width - draw.textlength(text, font=font)) / 2
    draw.text((x, y), text, font=font, fill=fill)


def make_card_image(card) -> Image.Image:
    w, h = CARD_SIZE
    color = RARITY_COLORS[card.rarity]
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))   # transparent corners
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=16, fill=color)
    draw.rounded_rectangle((8, 8, w - 9, h - 9), radius=12, fill=(25, 25, 30, 255))

    # rarity banner
    draw_centered(draw, card.rarity.value.upper(), get_font(16), 18, w, color)

    # picture area (placeholder box)
    draw.rounded_rectangle((24, 48, w - 25, 150), radius=8, outline=color, width=3)
    draw_centered(draw, "PLACEHOLDER", get_font(12), 92, w, (150, 150, 150, 255))

    # name
    name_font = get_font(18)
    y = 164
    for line in wrap(draw, card.name, name_font, w - 32):
        draw_centered(draw, line, name_font, y, w, (240, 240, 240, 255))
        y += 24

    # value
    draw_centered(draw, f"${card.value}", get_font(26), h - 50, w, color)
    return img


def main() -> None:
    for card in load_cards():
        target = ROOT / card.picture
        target.parent.mkdir(parents=True, exist_ok=True)
        make_card_image(card).save(target)
        print("created", target.relative_to(ROOT))


if __name__ == "__main__":
    main()
