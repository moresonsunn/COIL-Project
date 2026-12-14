"""Card data: the Card dataclass and a loader for data/cards.json.

See docs/cards.md for the JSON format.
"""
from __future__ import annotations

import json
import random
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CARDS_PATH = PROJECT_ROOT / "data" / "cards.json"

# Size (width, height) in pixels of every card image in assets/cards/.
CARD_SIZE: tuple[int, int] = (200, 280)


class Rarity(Enum):
    COMMON = "Common"
    RARE = "Rare"
    EPIC = "Epic"
    LEGENDARY = "Legendary"


# Colors (R, G, B, A) per rarity, used for the placeholder images.
RARITY_COLORS = {
    Rarity.COMMON: (160, 160, 160, 255),
    Rarity.RARE: (70, 130, 230, 255),
    Rarity.EPIC: (170, 80, 220, 255),
    Rarity.LEGENDARY: (240, 190, 40, 255),
}


@dataclass(frozen=True)
class Card:
    rarity: Rarity
    name: str
    picture: str  # asset path, relative to the project root
    value: int    # $Money the card is worth

    @classmethod
    def from_dict(cls, data: dict) -> "Card":
        missing = {"rarity", "name", "picture", "value"} - data.keys()
        if missing:
            raise ValueError(f"Card is missing fields: {sorted(missing)}")
        try:
            rarity = Rarity(data["rarity"])
        except ValueError:
            valid = [r.value for r in Rarity]
            raise ValueError(
                f"Unknown rarity {data['rarity']!r}, expected one of {valid}"
            ) from None
        if not isinstance(data["value"], int) or data["value"] < 0:
            raise ValueError(f"Card value must be an int >= 0: {data!r}")
        return cls(
            rarity=rarity,
            name=data["name"],
            picture=data["picture"],
            value=data["value"],
        )


def load_card_image(card: Card, size: tuple[int, int] | None = None):
    """Load the picture of a card as a pygame Surface.

    size=None keeps the original size; e.g. size=(100, 140) scales it down.
    """
    import pygame  # imported here so the data classes work without pygame

    image = pygame.image.load(PROJECT_ROOT / card.picture).convert_alpha()
    if size is not None:
        image = pygame.transform.smoothscale(image, size)
    return image


def load_cards(path: str | Path = DEFAULT_CARDS_PATH) -> list[Card]:
    """Load all cards from a JSON file (a list of card objects)."""
    with open(path, encoding="utf-8") as file:
        raw_cards = json.load(file)
    return [Card.from_dict(entry) for entry in raw_cards]


def pick_random_card(cards: list[Card], luck: float = 1.0) -> Card:
    """Example helper: draw a card, higher luck makes rarer cards likelier.

    Weights: Common 60, Rare 25, Epic 10, Legendary 5. Luck multiplies the
    weight of every rarity except Common.
    """
    base_weights = {
        Rarity.COMMON: 60,
        Rarity.RARE: 25,
        Rarity.EPIC: 10,
        Rarity.LEGENDARY: 5,
    }
    weights = [
        base_weights[c.rarity] * (1 if c.rarity == Rarity.COMMON else luck)
        for c in cards
    ]
    return random.choices(cards, weights=weights, k=1)[0]
