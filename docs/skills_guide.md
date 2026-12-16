# Skills Guide

## Skill Base Class
All skills inherit from `Skill` in `src/skills/skill_base.py`.

| Method | Purpose |
| :--- | :--- |
| `on_acquire(game_state)` | Required method called when the player selects the upgrade. Used to modify `player_stats` or box counts. |
| `on_box_open(loot_value, game_state)` | Optional hook that lets active skills modify the value returned when opening a box. |
| `can_upgrade()` | Checks whether `level < max_level` (or `max_level is None`). |
| `reset()` | Resets `level` back to `0` when restarting a run. |

## Built-in Choices
By default, `UpgradeManager` starts with two basic upgrades for the between-round screen (`UpgradeScreen`):
- `LuckSkill`: Adds `+15%` luck via `game_state.player_stats.add_percent_luck(15.0)`.
- `ExtraBoxSkill`: Adds `+1` box per round via `game_state.add_extra_boxes(1)`.

## Registering a New Skill
1. Create a subclass of `Skill` and implement `on_acquire`:
```python
from src.game_state.game_state import GameState
from src.skills.skill_base import Skill


class FlatLuckSkill(Skill):
    def __init__(self) -> None:
        super().__init__(
            skill_id="flat_luck",
            name="Lucky Coin",
            description="+0.5 Flat Luck",
            max_level=3,
        )

    def on_acquire(self, game_state: GameState) -> None:
        game_state.player_stats.add_flat_luck(0.5)
```

2. Register it on `UpgradeManager`:
```python
manager = UpgradeManager()
manager.register_skill(FlatLuckSkill())
```
