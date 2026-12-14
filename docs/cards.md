# Cards


## Card dataclass
```python
@dataclass(frozen=True)
class Card:
    rarity: Rarity   # Common, Rare, Epic or Legendary
    name: str
    picture: str     # asset path
    value: int       # $Money
```
`Card` is `frozen`, so a card cannot be changed after it was created.

`Rarity` is an `Enum` with the values `Common`, `Rare`, `Epic`, `Legendary`.

## `data/cards.json` fields
The file is a **list** of card objects. Every card has exactly these four fields:

| Field | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `rarity` | string | One of `"Common"`, `"Rare"`, `"Epic"`, `"Legendary"` (case sensitive) | `"Rare"` |
| `name` | string | Name of the card shown to the player | `"Gold Bar"` |
| `picture` | string | Path to the image, relative to the project root | `"assets/cards/gold_bar.png"` |
| `value` | integer | How much $Money the card is worth (>= 0) | `60` |

Example entry:
```json
{ "rarity": "Rare", "name": "Gold Bar", "picture": "assets/cards/gold_bar.png", "value": 60 }
```

## Starter cards
| Rarity | Name | Value |
| :--- | :--- | :---: |
| Common | Rusty Coin | 5 |
| Common | Copper Pouch | 10 |
| Common | Lucky Penny | 15 |
| Common | Wooden Chest | 20 |
| Rare | Silver Ring | 40 |
| Rare | Gold Bar | 60 |
| Rare | Jeweled Dagger | 80 |
| Epic | Dragon Scale | 150 |
| Epic | Royal Crown | 220 |
| Legendary | Phoenix Feather | 500 |

The higher the rarity, the higher the value. All values are placeholders for balancing later.

## Card images
- Size: **200 x 280 px** (constant `CARD_SIZE` in `src/cards/card.py`), PNG with transparent background.
- Path: `assets/cards/<name>.png`, exactly as written in the `picture` field.
- The images in the repo are **placeholders** (colored by rarity: grey = Common, blue = Rare, purple = Epic, gold = Legendary).
  Replace them with real artwork using the same file name and size.
- Regenerate the placeholders (needs `pip install pillow`):
  ```bash
  python tools/make_placeholder_cards.py
  ```

## Loading cards
```python
from src.cards.card import load_cards, pick_random_card

cards = load_cards()                       # reads data/cards.json
card = pick_random_card(cards, luck=1.2)   # example: luck makes rare cards likelier
print(card.name, card.value)

from src.cards.card import load_card_image
image = load_card_image(card, size=(100, 140))   # pygame Surface, scaled down
screen.blit(image, (50, 50))                     # draw it in the game loop
```

`load_cards(path)` checks every entry and raises `ValueError` if a field is
missing, the rarity is unknown or the value is not a whole number >= 0.

## Adding a new card
1. Add a new object with the four fields to `data/cards.json`.
2. Put the image at the path given in `picture`.
3. Run `python -m unittest discover tests` to check that the file is still valid.
