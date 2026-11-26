# PlayerStats & Luck Multiplier Hook

## Tracked Stats

| Attribute | Default | Description |
| :--- | :--- | :--- |
| `base_luck` | `1.0` | Starting baseline luck multiplier. |
| `flat_luck_bonus` | `0.0` | Additive flat bonus applied before percentage scaling (e.g. `+0.25`). |
| `percent_luck_bonus` | `0.0` | Percentage modifier in percentage points (e.g. `20.0` = `+20%`). |

## Effective Luck Formula
`PlayerStats.luck` is a read-only `@property` calculated dynamically as:
```text
luck = max(0.0, (base_luck + flat_luck_bonus) * (1.0 + percent_luck_bonus / 100.0))
```
- Flat bonuses are added to `base_luck` first, then scaled by the percentage bonus.
- The result is clamped at `0.0` so negative debuffs never produce negative loot values.
**Example:** `base_luck=1.0`, `flat_luck_bonus=0.5`, `percent_luck_bonus=20.0` → `(1.0 + 0.5) * 1.2 = 1.8`.

## Stat Modifier Methods
| Method | Effect |
| :--- | :--- |
| `add_flat_luck(amount: float)` | Adds (or subtracts) `amount` to `flat_luck_bonus`. |
| `add_percent_luck(percent: float)` | Adds (or subtracts) `percent` to `percent_luck_bonus`. |
| `reset()` | Resets `flat_luck_bonus` and `percent_luck_bonus` back to `0.0`. |

## Box Loot Roller Hook
`GameState` accepts an optional `PlayerStats` instance in `__init__` (creating a default `PlayerStats()` if omitted):
- `open_box(box=None, luck=None)` and `roll_box_loot(box=None, luck=None)` automatically read `self.player_stats.luck` whenever `luck` is not explicitly overridden.
- When a `Box` instance is passed, `roll_box_loot()` forwards `luck` to `box.roll(luck=effective_luck)`; otherwise it falls back to a scaled placeholder roll (`10–50 * luck`).
- `GameState.reset()` calls `self.player_stats.reset()` so temporary run bonuses clear on restart.