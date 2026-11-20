import pygame


class DraggableBox:
    def __init__(self, x: int, y: int, width: int = 100, height: int = 120) -> None:
        self.rect = pygame.Rect(x, y, width, height)
        self.home_pos = (x, y)
        self.dragging = False
        self.in_open_zone = False
        self.opened = False


class DragDropManager:
    def __init__(self, open_zone: pygame.Rect) -> None:
        self.open_zone = open_zone
        self.active_box = None
        self.offset_x = 0
        self.offset_y = 0

    def handle_event(self, event: pygame.event.Event, boxes: list[DraggableBox]) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for box in reversed(boxes):
                if not box.opened and box.rect.collidepoint(event.pos):
                    self.active_box = box
                    box.dragging = True
                    self.offset_x = box.rect.x - event.pos[0]
                    self.offset_y = box.rect.y - event.pos[1]
                    break

        elif event.type == pygame.MOUSEMOTION and self.active_box is not None:
            self.active_box.rect.x = event.pos[0] + self.offset_x
            self.active_box.rect.y = event.pos[1] + self.offset_y

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.active_box is not None:
                self.active_box.dragging = False
                self.active_box = None