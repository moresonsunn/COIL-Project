from abc import ABC, abstractmethod

from src.game_state.game_state import GameState


class Skill(ABC):
    def __init__(self,skill_id: str,name: str,description: str,max_level: int | None = None,) -> None:
        self.skill_id = skill_id
        self.name = name
        self.description = description
        self.max_level = max_level
        self.level = 0

    def can_upgrade(self) -> bool:
        return self.max_level is None or self.level < self.max_level

    def apply(self, game_state: GameState) -> None:
        if not self.can_upgrade():
            raise RuntimeError(f"Skill '{self.name}' is already at max level")
        self.level += 1
        self.on_acquire(game_state)

    @abstractmethod
    def on_acquire(self, game_state: GameState) -> None:
        pass

    def on_box_open(self, loot_value: int, game_state: GameState) -> int:
        return loot_value

    def reset(self) -> None:
        self.level = 0


class LuckSkill(Skill):
    def __init__(self, percent: float = 15.0) -> None:
        super().__init__(
            skill_id="luck_boost",
            name="Luck Boost",
            description=f"+{percent:.0f}% Luck",
        )
        self.percent = percent

    def on_acquire(self, game_state: GameState) -> None:
        game_state.player_stats.add_percent_luck(self.percent)


class ExtraBoxSkill(Skill):
    def __init__(self, amount: int = 1) -> None:
        super().__init__(
            skill_id="extra_box",
            name="Extra Box",
            description=f"+{amount} Extra Box",
        )
        self.amount = amount

    def on_acquire(self, game_state: GameState) -> None:
        game_state.add_extra_boxes(self.amount)
