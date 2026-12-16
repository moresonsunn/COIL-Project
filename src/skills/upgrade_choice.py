import random
import pygame

from src.game_state.game_state import GameState, State
from src.skills.skill_base import ExtraBoxSkill, LuckSkill, Skill


class UpgradeManager:
    def __init__(self, skills: list[Skill] | None = None) -> None:
        self.skills: list[Skill] = (
            list(skills) if skills is not None else [LuckSkill(), ExtraBoxSkill()]
        )
        self.active_skills: list[Skill] = []
        self.current_choices: list[Skill] = []

    def register_skill(self, skill: Skill) -> None:
        if any(s.skill_id == skill.skill_id for s in self.skills):
            raise ValueError(f"Skill '{skill.skill_id}' is already registered")
        self.skills.append(skill)

    def roll_choices(self, count: int = 2) -> list[Skill]:
        available = [s for s in self.skills if s.can_upgrade()]
        if not available or count <= 0:
            self.current_choices = []
            return []

        self.current_choices = random.sample(available, k=min(count, len(available)))
        return list(self.current_choices)

    def choose(self, index: int, game_state: GameState) -> Skill:
        if not (0 <= index < len(self.current_choices)):
            raise IndexError("Invalid upgrade choice index")

        chosen = self.current_choices[index]
        chosen.apply(game_state)
        if chosen not in self.active_skills:
            self.active_skills.append(chosen)

        self.current_choices = []
        if game_state.state == State.UPGRADE:
            game_state.start_next_round()

        return chosen

    def modify_loot(self, loot_value: int, game_state: GameState) -> int:
        value = loot_value
        for skill in self.active_skills:
            value = skill.on_box_open(value, game_state)
        return value

    def reset(self) -> None:
        for skill in self.skills:
            skill.reset()
        self.active_skills.clear()
        self.current_choices.clear()


class UpgradeScreen:
    def __init__(self, manager: UpgradeManager, screen_size: tuple[int, int] = (800, 600)) -> None:
        self.manager = manager
        self.screen_size = screen_size

    def _option_rects(self) -> list[pygame.Rect]:
        count = len(self.manager.current_choices)
        if count == 0:
            return []

        box_w, box_h = 220, 160
        gap = 40
        total_w = count * box_w + (count - 1) * gap
        start_x = (self.screen_size[0] - total_w) // 2
        y = (self.screen_size[1] - box_h) // 2

        return [
            pygame.Rect(start_x + i * (box_w + gap), y, box_w, box_h)
            for i in range(count)
        ]

    def handle_event(self, event: pygame.event.Event, game_state: GameState) -> Skill | None:
        if game_state.state != State.UPGRADE:
            return None

        if not self.manager.current_choices:
            self.manager.roll_choices(count=2)

        rects = self._option_rects()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(rects):
                if rect.collidepoint(event.pos):
                    return self.manager.choose(i, game_state)

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1 and len(rects) >= 1:
                return self.manager.choose(0, game_state)
            if event.key == pygame.K_2 and len(rects) >= 2:
                return self.manager.choose(1, game_state)

        return None

    def draw(self, surface: pygame.Surface, game_state: GameState, font: pygame.font.Font) -> None:
        if game_state.state != State.UPGRADE:
            return

        if not self.manager.current_choices:
            self.manager.roll_choices(count=2)

        title = font.render("Choose an Upgrade", True, (240, 240, 240))
        surface.blit(title, title.get_rect(center=(self.screen_size[0] // 2, 140)))

        for i, (skill, rect) in enumerate(zip(self.manager.current_choices, self._option_rects())):
            pygame.draw.rect(surface, (50, 55, 68), rect, border_radius=8)
            pygame.draw.rect(surface, (180, 190, 210), rect, width=2, border_radius=8)

            name_surf = font.render(skill.name, True, (240, 240, 240))
            desc_surf = font.render(skill.description, True, (130, 225, 150))
            hint_surf = font.render(f"[{i + 1}]", True, (170, 175, 185))

            surface.blit(name_surf, name_surf.get_rect(center=(rect.centerx, rect.top + 45)))
            surface.blit(desc_surf, desc_surf.get_rect(center=(rect.centerx, rect.centery + 10)))
            surface.blit(hint_surf, hint_surf.get_rect(center=(rect.centerx, rect.bottom - 24)))
