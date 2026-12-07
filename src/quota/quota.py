"""Quota system: tracks the player's $Money and the quota of the active round.

The quota is the amount of $Money the player must have at the end of a round
to survive. If the quota is met, the next round starts with a higher quota.
If not, the game is over.

See docs/quota_system.md for the formula and examples.
"""
import math

from src.game_state.game_state import GameState, State

BASE_QUOTA: int = 100       # quota of round 1
QUOTA_GROWTH: float = 1.5   # every round the quota is multiplied by this
QUOTA_ROUNDING: int = 5     # quotas are rounded UP to a multiple of this


def calculate_quota(
        round_number: int,
        base_quota: int = BASE_QUOTA,
        growth: float = QUOTA_GROWTH,
        rounding: int = QUOTA_ROUNDING,
) -> int:
    """Return the quota for a given round.

    quota(n) = ceil(base_quota * growth ** (n - 1) / rounding) * rounding
    """
    if round_number < 1:
        raise ValueError("round_number must be >= 1")
    raw_quota = base_quota * growth ** (round_number - 1)
    return int(math.ceil(raw_quota / rounding) * rounding)


class QuotaSystem:
    def __init__(
            self,
            starting_money: int = 0,
            base_quota: int = BASE_QUOTA,
            growth: float = QUOTA_GROWTH,
            rounding: int = QUOTA_ROUNDING,
    ) -> None:
        self.starting_money = starting_money
        self.base_quota = base_quota
        self.growth = growth
        self.rounding = rounding

        self.money: int = starting_money
        self.quota: int = self.quota_for_round(1)

    def quota_for_round(self, round_number: int) -> int:
        return calculate_quota(
            round_number, self.base_quota, self.growth, self.rounding
        )

    # --- $Money -----------------------------------------------------------
    def add_money(self, amount: int) -> None:
        """Add loot (e.g. the value returned by GameState.open_box())."""
        if amount < 0:
            raise ValueError("amount must be >= 0, use spend_money() instead")
        self.money += amount

    def spend_money(self, amount: int) -> None:
        """Remove $Money (e.g. for buying an upgrade)."""
        if amount < 0:
            raise ValueError("amount must be >= 0")
        if amount > self.money:
            raise ValueError("Not enough $Money")
        self.money -= amount

    @property
    def quota_met(self) -> bool:
        return self.money >= self.quota

    # --- end of round -----------------------------------------------------
    def end_of_round_check(
            self, game_state: GameState, auto_advance: bool = False
    ) -> State:
        """Compare $Money with the quota and update the game state.

        - money >= quota -> state becomes UPGRADE and the quota of the next
          round is calculated. With auto_advance=True the next round is
          started immediately (skips the UPGRADE phase).
        - money <  quota -> state becomes GAME_OVER.

        Must be called while game_state is in QUOTA_CHECK.
        """
        new_state = game_state.check_quota(self.money, self.quota)

        if new_state == State.UPGRADE:
            self.quota = self.quota_for_round(game_state.round_number + 1)
            if auto_advance:
                game_state.start_next_round()

        return new_state

    def reset(self) -> None:
        """Back to round 1. Call this together with GameState.reset()."""
        self.money = self.starting_money
        self.quota = self.quota_for_round(1)
