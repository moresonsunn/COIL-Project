from typing import Any
import pygame


class DraggableBox:
    def __init__(
        self,
        x: int,
        y: int,
        width: int = 100,
        height: int = 120,
        box_data: Any = None,
    ) -> None:
        self.rect = pygame.Rect(x, y, width, height)
        self.home_pos = (x, y)
        self.dragging = False
        self.in_open_zone = False
        self.opened = False
        self.box_data = box_data

    def reset_position(self) -> None:
        self.rect.topleft = self.home_pos
        self.dragging = False
        self.in_open_zone = False


class DragDropManager:
    def __init__(
        self,
        open_zone: pygame.Rect,
        window_rect: pygame.Rect | None = None,
    ) -> None:
        self.open_zone = open_zone
        self.window_rect = window_rect
        self.active_box: DraggableBox | None = None
        self.offset_x = 0
        self.offset_y = 0

    def handle_event(self, event: pygame.event.Event, boxes: list[DraggableBox]) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for box in reversed(boxes):
                if box.opened or not box.rect.collidepoint(event.pos):
                    continue
                # Leave the top edge free for the rip swipe when already placed in the zone
                if box.in_open_zone and event.pos[1] <= box.rect.top + 28:
                    return

                self.active_box = box
                box.dragging = True
                self.offset_x = box.rect.x - event.pos[0]
                self.offset_y = box.rect.y - event.pos[1]

                boxes.remove(box)
                boxes.append(box)
                break

        elif event.type == pygame.MOUSEMOTION and self.active_box is not None:
            self.active_box.rect.x = event.pos[0] + self.offset_x
            self.active_box.rect.y = event.pos[1] + self.offset_y
            if self.window_rect is not None:
                self.active_box.rect.clamp_ip(self.window_rect)
            self.location_check(boxes)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.active_box is not None:
                box = self.active_box
                box.dragging = False
                self.active_box = None

                if box.rect.colliderect(self.open_zone):
                    for other in boxes:
                        if other is not box and not other.opened and other.in_open_zone:
                            other.reset_position()
                    box.in_open_zone = True
                    box.rect.center = self.open_zone.center
                else:
                    box.reset_position()

                self.location_check(boxes)

    def location_check(self, boxes: list[DraggableBox]) -> None:
        for box in boxes:
            if not box.opened and box.rect.colliderect(self.open_zone):
                box.in_open_zone = True
            else:
                box.in_open_zone = False

    def location_in_window(self, box: DraggableBox, window_rect: pygame.Rect) -> bool:
        if box.rect.left < window_rect.left or box.rect.right > window_rect.right:
            return False
        if box.rect.top < window_rect.top or box.rect.bottom > window_rect.bottom:
            return False
        return True
