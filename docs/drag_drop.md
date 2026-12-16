# Drag and Drop

## Classes
- `DraggableBox`: Stores the box hitbox (`rect`), its initial side position (`home_pos`), and state flags (`dragging`, `in_open_zone`, `opened`).
- `DragDropManager`: Handles mouse input and checks whether a box is placed inside `open_zone`.

## Hitbox & Mouse Event Handling
| Event | Behavior |
| :--- | :--- |
| `MOUSEBUTTONDOWN` (Left) | Checks `boxes` from top to bottom using `box.rect.collidepoint(event.pos)`. Picks the first unopened box and stores `offset_x` / `offset_y` so the box does not jump to the cursor corner. |
| `MOUSEMOTION` | Updates `active_box.rect` with the cursor position plus offset. If `window_rect` is set, `clamp_ip()` keeps the box inside the window. |
| `MOUSEBUTTONUP` (Left) | Releases the box. If `box.rect.colliderect(open_zone)` is true, the box snaps to `open_zone.center` (`in_open_zone = True`). Otherwise `reset_position()` moves it back to `home_pos`. |

## Notes
- When a box is already inside `open_zone`, clicks on the top `28px` strip are ignored by `DragDropManager` so the top edge can be used for the rip gesture.
- Dropping a new box into `open_zone` sends any other unopened box in the zone back to its `home_pos`.
