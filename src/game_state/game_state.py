from enum import Enum
import random
from typing import Any

from src.player_stats.player_stats import PlayerStats

class State(Enum):
    PLAYING = "PLAYING"
    QUOTA_CHECK = "QUOTA_CHECK"
    UPGRADE = "UPGRADE"
    GAME_OVER = "GAME_OVER"

VALID_TRANSITIONS: dict[State, set[State]] = {
    State.PLAYING: {State.QUOTA_CHECK},
    State.QUOTA_CHECK: {State.UPGRADE, State.GAME_OVER},
    State.UPGRADE: {State.PLAYING},
    State.GAME_OVER: {State.PLAYING},
}

class GameState:
    def __init__(
            self, 
            boxes_per_round: int = 5,
            player_stats: PlayerStats | None = None,
            ) -> None:
        self.base_boxes_per_round = boxes_per_round
        self.boxes_per_round = boxes_per_round
        self.player_stats: PlayerStats = player_stats or PlayerStats()
        self.state: State = State.PLAYING
        self.round_number: int = 1
        self.unopened_boxes: int = self.boxes_per_round

    def transition_to(self, new_state: State) -> None:
        if new_state not in VALID_TRANSITIONS[self.state]:
            raise ValueError(
                f"Invalid transition: {self.state.value} -> {new_state.value}"
            )
        self.state = new_state

    def open_box(self, box: Any = None, luck: float | None = None) -> Any:
        if self.state != State.PLAYING:
            raise RuntimeError(f"Cannot open boxes in state {self.state.value}")
        if self.unopened_boxes <= 0:
            raise RuntimeError("No unopened boxes remaining in this round")

        self.unopened_boxes -= 1
        effective_luck = self.player_stats.luck if luck is None else luck
        loot_value = self.roll_box_loot(box=box, luck=effective_luck)

        if self.unopened_boxes == 0:
            self.transition_to(State.QUOTA_CHECK)

        return loot_value

    def roll_box_loot(self, box: Any = None, luck: float | None = None) -> Any:
        effective_luck = self.player_stats.luck if luck is None else luck
        if box is not None:
            return box.roll(luck=effective_luck)
        base_roll = random.randint(10, 50)
        return round(base_roll * effective_luck)

    def check_quota(self, current_score: int, quota: int) -> State:
        if self.state != State.QUOTA_CHECK:
            raise RuntimeError("Quota can only be checked in QUOTA_CHECK state")
        if current_score >= quota:
            self.transition_to(State.UPGRADE)
        else:
            self.transition_to(State.GAME_OVER)
        return self.state

    def start_next_round(self, boxes_per_round: int | None = None) -> None:
        if self.state != State.UPGRADE:
            raise RuntimeError("Next round can only start from UPGRADE state")

        if boxes_per_round is not None:
            self.boxes_per_round = boxes_per_round

        self.round_number += 1
        self.unopened_boxes = self.boxes_per_round
        self.state = State.PLAYING

    def add_extra_boxes(self, amount: int = 1) -> None:
        self.boxes_per_round = max(1, self.boxes_per_round + amount)

    def reset(self) -> None:
        self.round_number = 1
        self.boxes_per_round = self.base_boxes_per_round
        self.unopened_boxes = self.boxes_per_round
        self.player_stats.reset()
        self.state = State.PLAYING
