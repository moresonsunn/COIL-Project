# Game States and Transitions

## States
| State | Description |
| :--- | :--- |
| `PLAYING` | Active round. The player opens boxes until `unopened_boxes` reaches `0`. |
| `QUOTA_CHECK` | All boxes for the round have been opened; the player's score is compared against the round quota. |
| `UPGRADE` | Quota was met. The player chooses upgrades before advancing to the next round. |
| `GAME_OVER` | Quota was missed. The run ends and can be restarted from Round 1. |

## State Transition Diagram
```mermaid
stateDiagram-v2
    [*] --> PLAYING
    PLAYING --> QUOTA_CHECK : open_box() when unopened_boxes == 0
    QUOTA_CHECK --> UPGRADE : check_quota() passed (score >= quota)
    QUOTA_CHECK --> GAME_OVER : check_quota() failed (score < quota)
    UPGRADE --> PLAYING : start_next_round()
    GAME_OVER --> PLAYING : reset()
```

## Valid Transitions
| From | To | Trigger / Method | Side Effects |
| :--- | :--- | :--- | :--- |
| `PLAYING` | `QUOTA_CHECK` | `open_box(luck=1.0)` when last box is opened | Decrements `unopened_boxes` to `0`, returns rolled loot value |
| `QUOTA_CHECK` | `UPGRADE` | `check_quota(current_score, quota)` when `current_score >= quota` | Allows player to enter upgrade phase |
| `QUOTA_CHECK` | `GAME_OVER` | `check_quota(current_score, quota)` when `current_score < quota` | Ends the current run |
| `UPGRADE` | `PLAYING` | `start_next_round(boxes_per_round=None)` | Increments `round_number`, refills `unopened_boxes` |
| `GAME_OVER` | `PLAYING` | `reset()` | Resets `round_number` to `1` and refills `unopened_boxes` |
Any transition outside `VALID_TRANSITIONS` raises a `ValueError`. Calling a method in the wrong state (e.g., `open_box()` during `UPGRADE`) raises a `RuntimeError`.

## Round & Box Tracking
- `round_number`: Starts at `1` and increments by `1` each time `start_next_round()` is called.
- `boxes_per_round`: Number of boxes available per round (default: `5`).
- `unopened_boxes`: Starts equal to `boxes_per_round` and decreases by `1` on each `open_box()` call.
- `add_extra_boxes(amount=1)`: Increases `boxes_per_round`. `reset()` restores `boxes_per_round` back to its initial value.