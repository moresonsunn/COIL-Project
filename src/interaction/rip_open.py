from typing import Any
import pygame

from src.game_state.game_state import GameState
from src.interaction.drag_drop import DragDropManager, DraggableBox


class RipOpenManager:
    def __init__(self,swipe_ratio: float = 0.7, top_strip_height: int = 28,wallet: int = 0,) -> None:
        self.swipe_ratio = swipe_ratio
        self.top_strip_height = top_strip_height
        self.wallet = wallet

        self.swiping_box: DraggableBox | None = None
        self.swipe_start_x: int | None = None
        self.revealed_cards: list[Any] = []

    def get_top_edge_rect(self, box: DraggableBox) -> pygame.Rect:
        return pygame.Rect(
            box.rect.x - 20,
            box.rect.y - 10,
            box.rect.width + 40,
            self.top_strip_height + 20,
        )

    def handle_event(self, event: pygame.event.Event, boxes: list[DraggableBox], game_state: GameState | None = None) -> list[Any] | None:
        if self.revealed_cards:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.revealed_cards.clear()
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for box in reversed(boxes):
                if box.opened or not box.in_open_zone or box.dragging:
                    continue
                if self.get_top_edge_rect(box).collidepoint(event.pos):
                    self.swiping_box = box
                    self.swipe_start_x = event.pos[0]
                    break

        elif (event.type == pygame.MOUSEMOTION and self.swiping_box is not None and self.swipe_start_x is not None):
            box = self.swiping_box
            if abs(event.pos[1] - box.rect.top) > 50:
                self.swiping_box = None
                self.swipe_start_x = None
                return None

            swipe_distance = abs(event.pos[0] - self.swipe_start_x)
            if swipe_distance >= box.rect.width * self.swipe_ratio:
                return self.rip_box(box, game_state)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.swiping_box = None
            self.swipe_start_x = None

        return None

    def rip_box(self, box: DraggableBox, game_state: GameState | None = None) -> list[Any]:
        box.opened = True
        box.in_open_zone = False
        self.swiping_box = None
        self.swipe_start_x = None

        if game_state is not None:
            rolled = game_state.open_box(box=box.box_data)
        elif box.box_data is not None and hasattr(box.box_data, "roll"):
            rolled = box.box_data.roll()
        else:
            rolled = 25

        cards = list(rolled) if isinstance(rolled, (list, tuple)) else [rolled]
        for card in cards:
            self.wallet += self._get_card_value(card)

        self.revealed_cards = cards
        return cards

    def _get_card_value(self, card: Any) -> int:
        if isinstance(card, (int, float)):
            return int(card)
        if isinstance(card, dict):
            return int(card.get("value", 0))
        return int(getattr(card, "value", 0))

    def draw_revealed_cards(self, surface: pygame.Surface,font: pygame.font.Font,center: tuple[int, int] = (400, 300),) -> None:
        if not self.revealed_cards:
            return

        card_w, card_h = 150, 210
        gap = 20
        count = len(self.revealed_cards)
        total_w = count * card_w + (count - 1) * gap
        start_x = center[0] - total_w // 2
        y = center[1] - card_h // 2

        for i, card in enumerate(self.revealed_cards):
            rect = pygame.Rect(start_x + i * (card_w + gap), y, card_w, card_h)
            pygame.draw.rect(surface, (45, 50, 62), rect, border_radius=8)
            pygame.draw.rect(surface, (220, 200, 120), rect, width=2, border_radius=8)

            name = getattr(card, "name", "Card") if not isinstance(card, dict) else card.get("name", "Card")
            rarity = getattr(card, "rarity", "") if not isinstance(card, dict) else card.get("rarity", "")
            value = self._get_card_value(card)

            if rarity:
                r_surf = font.render(str(rarity), True, (180, 200, 240))
                surface.blit(r_surf, r_surf.get_rect(midtop=(rect.centerx, rect.top + 16)))

            n_surf = font.render(str(name), True, (240, 240, 240))
            surface.blit(n_surf, n_surf.get_rect(center=rect.center))

            v_surf = font.render(f"${value}", True, (120, 230, 140))
            surface.blit(v_surf, v_surf.get_rect(midbottom=(rect.centerx, rect.bottom - 18)))

