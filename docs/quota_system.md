# Quota System

Code: `src/quota/quota.py`

## Idea
The player collects **$Money** by opening boxes. At the end of every round the
money is compared with the **quota** of that round:

- `money >= quota` -> the player survives, the next round starts and the quota gets higher.
- `money <  quota` -> `GAME_OVER`.

$Money is **not reset** between rounds. It carries over, so it is the total the
player has collected so far in the run.

## Quota scaling formula
```text
quota(n) = ceil( BASE_QUOTA * QUOTA_GROWTH ^ (n - 1) / QUOTA_ROUNDING ) * QUOTA_ROUNDING
```

| Constant | Value | Meaning |
| :--- | :--- | :--- |
| `BASE_QUOTA` | `100` | Quota of round 1 |
| `QUOTA_GROWTH` | `1.5` | Every round the quota is 1.5x the previous one (+50%) |
| `QUOTA_ROUNDING` | `5` | The result is rounded **up** to a multiple of 5 so the numbers look clean |

`n` is the round number (`GameState.round_number`, starts at `1`).

### Example values
| Round | Raw value | Quota |
| :---: | :--- | :---: |
| 1 | 100 | **100** |
| 2 | 150 | **150** |
| 3 | 225 | **225** |
| 4 | 337.5 | **340** |
| 5 | 506.25 | **510** |
| 6 | 759.4 | **760** |
| 7 | 1139.1 | **1140** |
| 8 | 1708.6 | **1710** |

The constants are only a first balancing guess. Change them at the top of
`quota.py` or pass other values to `QuotaSystem(base_quota=..., growth=...)`.

## Classes and functions

### `calculate_quota(round_number, base_quota, growth, rounding) -> int`
Pure function that returns the quota for one round. Raises `ValueError` if `round_number < 1`.

### `QuotaSystem`
| Member | Description |
| :--- | :--- |
| `money` | Current $Money of the player |
| `quota` | Quota of the active round |
| `quota_met` | `True` if `money >= quota` |
| `add_money(amount)` | Add loot, e.g. the value returned by `GameState.open_box()` |
| `spend_money(amount)` | Remove $Money (e.g. for upgrades). `ValueError` if not enough money |
| `quota_for_round(n)` | Quota of round `n` with this system's settings |
| `end_of_round_check(game_state, auto_advance=False)` | The end-of-round check, see below |
| `reset()` | `money` and `quota` back to the start values (round 1) |

## End-of-round check
`end_of_round_check()` uses the existing state machine in
`src/game_state/game_state.py` and may only be called in state `QUOTA_CHECK`
(otherwise `RuntimeError`).

```text
QUOTA_CHECK --money >= quota--> UPGRADE   (+ quota is scaled up for the next round)
QUOTA_CHECK --money <  quota--> GAME_OVER (quota stays the same)
```

- It calls `GameState.check_quota(money, quota)`, which does the state change.
- On success `self.quota` is set to `quota_for_round(round_number + 1)`.
- The new round itself starts with `GameState.start_next_round()`, after the
  player finished the `UPGRADE` phase. With `auto_advance=True` this is called
  directly, which skips the upgrade phase.

## Usage example
```python
from src.game_state.game_state import GameState, State
from src.quota.quota import QuotaSystem

game = GameState()
quota = QuotaSystem()

while game.state == State.PLAYING:
    quota.add_money(game.open_box())     # open all boxes of the round

result = quota.end_of_round_check(game)  # UPGRADE or GAME_OVER
if result == State.UPGRADE:
    game.start_next_round()              # round 2, quota is now 150
else:
    game.reset()                         # restart the run ...
    quota.reset()                        # ... and reset the quota system too
```

> `GameState.reset()` does **not** reset the `QuotaSystem`. Always call both.

## Tests
```bash
python -m unittest discover tests
```
