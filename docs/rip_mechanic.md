# Rip Mechanic & Card Reveal

## Rip Detection Rules
`RipOpenManager` only allows ripping when a box meets all of these conditions:
1. `box.in_open_zone` is `True` and `box.opened` is `False`.
2. Left mouse button is pressed inside the top-edge zone (`get_top_edge_rect(box)`, covering the top strip of the box with a small horizontal margin).
3. While holding the mouse button, the cursor stays within `50px` vertically of `box.rect.top`. Moving too far up or down cancels the swipe.
4. Horizontal distance `abs(mouse_x - swipe_start_x)` reaches at least `70%` of `box.rect.width` (`swipe_ratio = 0.7`).

## Card Reveal & Wallet Update
- Once the swipe threshold is reached, `rip_box()` marks `box.opened = True` and calls `game_state.open_box(box=box.box_data)` (or `box.box_data.roll()`).
- Both single values/cards and lists of cards are supported.
- Each card's `$Money` value is added to `RipOpenManager.wallet` and stored in `revealed_cards`.
- `draw_revealed_cards()` renders the pulled card(s) on screen until the player clicks to continue.
