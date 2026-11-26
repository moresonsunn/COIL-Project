class PlayerStats:
    def __init__(
            self,
            base_luck: float = 1.0,
            flat_luck_bonus: float = 0.0,
            percent_luck_bonus: float = 0.0,
    ) -> None:
        self.base_luck: float = base_luck
        self.flat_luck_bonus: float = flat_luck_bonus
        self.percent_luck_bonus: float = percent_luck_bonus

    @property
    def luck(self) -> float:
        total = (self.base_luck + self.flat_luck_bonus) * (1.0 + self.percent_luck_bonus / 100.0)
        return max(0.0, total)

    def add_flat_luck(self, amount: float) -> None:
        self.flat_luck_bonus += amount

    def add_percent_luck(self, percent: float) -> None:
        self.percent_luck_bonus += percent

    def reset(self) -> None:
        self.flat_luck_bonus = 0.0
        self.percent_luck_bonus = 0.0