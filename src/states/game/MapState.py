"""Interactive two-floor cabin blueprint minimap modal state."""

import math
from typing import Callable, Dict, Optional, Set, Tuple
import pygame
from gale.input_handler import InputData
from gale.state import BaseState

import settings
from src.i18n import t


UPPER_FLOOR_ROOMS = {"FirstRoom", "UpperHallway", "master_bedroom"}

UPPER_RECTS: Dict[str, pygame.Rect] = {
    "FirstRoom": pygame.Rect(46, 106, 114, 58),
    "UpperHallway": pygame.Rect(194, 106, 122, 58),
    "master_bedroom": pygame.Rect(350, 106, 116, 58),
    "secret_passage": pygame.Rect(366, 188, 86, 30),
}

UPPER_CONNECTIONS: Tuple[Tuple[str, str, Tuple[int, int], Tuple[int, int]], ...] = (
    ("FirstRoom", "UpperHallway", (160, 135), (194, 135)),
    ("UpperHallway", "master_bedroom", (316, 135), (350, 135)),
)

LOWER_RECTS: Dict[str, pygame.Rect] = {
    "kitchen": pygame.Rect(98, 62, 92, 32),
    "dining_room": pygame.Rect(216, 62, 116, 32),
    "storage_room": pygame.Rect(216, 104, 100, 28),
    "lower_hallway": pygame.Rect(42, 144, 310, 30),
    "living_room": pygame.Rect(382, 62, 90, 112),
    "bathroom": pygame.Rect(80, 188, 96, 28),
    "study_room": pygame.Rect(214, 188, 96, 28),
    "bathroom_hallway": pygame.Rect(112, 224, 166, 22),
    "secret_passage": pygame.Rect(328, 105, 44, 26),
}

LOWER_CONNECTIONS: Tuple[Tuple[str, str, Tuple[int, int], Tuple[int, int]], ...] = (
    ("kitchen", "lower_hallway", (144, 94), (144, 144)),
    ("kitchen", "dining_room", (190, 78), (216, 78)),
    ("dining_room", "living_room", (332, 78), (382, 78)),
    ("storage_room", "lower_hallway", (266, 132), (266, 144)),
    ("lower_hallway", "living_room", (352, 159), (382, 159)),
    ("lower_hallway", "bathroom", (128, 174), (128, 188)),
    ("lower_hallway", "study_room", (262, 174), (262, 188)),
    ("bathroom", "bathroom_hallway", (140, 216), (140, 224)),
    ("study_room", "bathroom_hallway", (250, 216), (250, 224)),
)

FALLBACK_RECTS: Dict[str, pygame.Rect] = {
    "bedroom": pygame.Rect(58, 116, 108, 56),
    "hallway": pygame.Rect(198, 116, 116, 56),
    "kitchen": pygame.Rect(204, 52, 104, 42),
    "living_room": pygame.Rect(348, 116, 108, 56),
}

FALLBACK_CONNECTIONS: Tuple[Tuple[str, str, Tuple[int, int], Tuple[int, int]], ...] = (
    ("bedroom", "hallway", (166, 144), (198, 144)),
    ("hallway", "kitchen", (256, 116), (256, 94)),
    ("hallway", "living_room", (314, 144), (348, 144)),
)


class MapState(BaseState):
    def __init__(
        self,
        state_machine,
        house,
        player,
        visited_rooms: Optional[Set[str]] = None,
        on_close: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(state_machine)
        self.house = house
        self.player = player
        self.visited_rooms = visited_rooms if visited_rooms is not None else set()
        self.on_close = on_close
        self.pulse_timer = 0.0

        current_name = house.current_room.name if house and house.current_room else "FirstRoom"
        self.is_fallback_house = current_name in ("bedroom", "hallway")
        self.active_floor = "upper" if current_name in UPPER_FLOOR_ROOMS else "lower"

        self._overlay = pygame.Surface((settings.VIRTUAL_WIDTH, settings.VIRTUAL_HEIGHT), flags=pygame.SRCALPHA)
        self._overlay.fill((5, 5, 10, 205))

    def exit(self) -> None:
        if self.on_close:
            callback = self.on_close
            self.on_close = None
            callback()

    def update(self, dt: float) -> None:
        self.pulse_timer += dt

    def on_input(self, input_id: str, input_data: InputData) -> None:
        if not input_data.pressed:
            return

        if input_id in ("toggle_map", "quit", "pause", "enter", "interact"):
            self.state_machine.pop()
        elif not self.is_fallback_house and input_id in ("move_left", "move_right", "move_up", "move_down", "action"):
            self.active_floor = "upper" if self.active_floor == "lower" else "lower"

    def _is_connection_blocked(self, room_a_key: str, room_b_key: str) -> bool:
        room_a = self.house.rooms.get(room_a_key) if self.house else None
        room_b = self.house.rooms.get(room_b_key) if self.house else None
        if not room_a or not room_b:
            return False

        for src_room, dst_room in ((room_a, room_b), (room_b, room_a)):
            for door in getattr(src_room, "doors", []):
                target_rm = self.house.rooms.get(door.target_room_name)
                if target_rm is dst_room:
                    if (
                        door.is_locked
                        or door.is_barred
                        or getattr(door, "is_bolted", False)
                        or getattr(door, "planks_remaining", 0) > 0
                    ):
                        return True
        return False

    def _is_secret_passage_revealed(self) -> bool:
        if "secret_passage" in self.visited_rooms:
            return True
        if not self.house:
            return False
        secret_rm = self.house.rooms.get("secret_passage")
        for rname in ("master_bedroom", "storage_room", "secret_passage"):
            rm = self.house.rooms.get(rname)
            if not rm:
                continue
            for door in getattr(rm, "doors", []):
                target_rm = self.house.rooms.get(door.target_room_name)
                if (target_rm is secret_rm or rname == "secret_passage") and getattr(door, "unlocked", False):
                    return True
        return False

    @staticmethod
    def _draw_dashed_line(surface: pygame.Surface, color: tuple, start: Tuple[int, int], end: Tuple[int, int]) -> None:
        x1, y1 = start
        x2, y2 = end
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist < 1.0:
            return
        dash_len = 4.0
        steps = max(1, int(dist / (dash_len * 2.0)))
        for i in range(steps + 1):
            t0 = (i * 2.0 * dash_len) / dist
            t1 = min(1.0, ((i * 2.0 + 1.0) * dash_len) / dist)
            if t0 >= 1.0:
                break
            p0 = (int(x1 + (x2 - x1) * t0), int(y1 + (y2 - y1) * t0))
            p1 = (int(x1 + (x2 - x1) * t1), int(y1 + (y2 - y1) * t1))
            pygame.draw.line(surface, color, p0, p1, 2)

    def _draw_room_box(self, surface: pygame.Surface, room_key: str, rect: pygame.Rect, current_room) -> None:
        room_obj = self.house.rooms.get(room_key) if self.house else None
        is_current = bool(current_room and room_obj and current_room is room_obj)
        canonical_name = room_obj.name if room_obj else room_key
        is_visited = is_current or (canonical_name in self.visited_rooms) or (room_key in self.visited_rooms)

        if is_current:
            fill_col = (68, 52, 34)
            border_col = settings.COLOR_GOLD
            border_w = 2
            text_col = (248, 240, 215)
        elif is_visited:
            fill_col = (42, 40, 48)
            border_col = (135, 122, 98)
            border_w = 1
            text_col = (220, 212, 196)
        else:
            fill_col = (26, 26, 32)
            border_col = (72, 70, 78)
            border_w = 1
            text_col = (105, 102, 108)

        pygame.draw.rect(surface, fill_col, rect, border_radius=4)
        pygame.draw.rect(surface, border_col, rect, width=border_w, border_radius=4)

        font = settings.FONTS.get("map_room", settings.FONTS["hud"])
        if is_visited:
            label_key = f"map_room_{canonical_name}"
            raw_label = t(label_key)
            if raw_label == label_key:
                raw_label = getattr(room_obj, "display_name", canonical_name)
        else:
            raw_label = t("map_unknown")

        lines = raw_label.split("\n")
        line_h = font.get_height()
        total_h = len(lines) * line_h + max(0, len(lines) - 1) * 1
        start_y = rect.centery - total_h // 2
        for idx, line in enumerate(lines):
            txt_surf = font.render(line, True, text_col)
            txt_rect = txt_surf.get_rect(centerx=rect.centerx, top=start_y + idx * (line_h + 1))
            surface.blit(txt_surf, txt_rect)

        if is_current and room_obj:
            rw = max(1, getattr(room_obj, "width", settings.VIRTUAL_WIDTH))
            rh = max(1, getattr(room_obj, "height", settings.VIRTUAL_HEIGHT))
            px, py = self.player.get_center()
            nx = max(0.0, min(1.0, px / rw))
            ny = max(0.0, min(1.0, py / rh))
            pad = 6
            dot_x = int(rect.left + pad + nx * max(1, rect.width - pad * 2))
            dot_y = int(rect.top + pad + ny * max(1, rect.height - pad * 2))
            pulse_r = 4 + int(1.5 * (0.5 + 0.5 * math.sin(self.pulse_timer * 6.0)))
            pygame.draw.circle(surface, (115, 220, 145), (dot_x, dot_y), pulse_r, 1)
            pygame.draw.circle(surface, (75, 235, 120), (dot_x, dot_y), 3)

    def _draw_connection(
        self,
        surface: pygame.Surface,
        room_a: str,
        room_b: str,
        p1: Tuple[int, int],
        p2: Tuple[int, int],
    ) -> None:
        blocked = self._is_connection_blocked(room_a, room_b)
        color = (195, 55, 55) if blocked else (160, 142, 112)
        pygame.draw.line(surface, color, p1, p2, 3)
        if blocked:
            mx = (p1[0] + p2[0]) // 2
            my = (p1[1] + p2[1]) // 2
            pygame.draw.circle(surface, (35, 14, 16), (mx, my), 5)
            pygame.draw.line(surface, (235, 80, 80), (mx - 3, my - 3), (mx + 3, my + 3), 2)
            pygame.draw.line(surface, (235, 80, 80), (mx + 3, my - 3), (mx - 3, my + 3), 2)

    def _draw_badge(self, surface: pygame.Surface, text: str, center: Tuple[int, int], bg_col: tuple, border_col: tuple, text_col: tuple) -> None:
        font = settings.FONTS.get("map_room", settings.FONTS["hud"])
        txt = font.render(text, True, text_col)
        box = txt.get_rect(center=center).inflate(8, 3)
        pygame.draw.rect(surface, bg_col, box, border_radius=3)
        pygame.draw.rect(surface, border_col, box, width=1, border_radius=3)
        surface.blit(txt, txt.get_rect(center=box.center))

    def render(self, surface: pygame.Surface) -> None:
        surface.blit(self._overlay, (0, 0))

        modal_rect = pygame.Rect(24, 14, settings.VIRTUAL_WIDTH - 48, settings.VIRTUAL_HEIGHT - 28)
        pygame.draw.rect(surface, (16, 15, 22), modal_rect, border_radius=6)
        pygame.draw.rect(surface, (115, 96, 64), modal_rect, width=2, border_radius=6)

        current_room = self.house.current_room if self.house else None
        current_name = current_room.name if current_room else ""
        player_floor = "upper" if current_name in UPPER_FLOOR_ROOMS else "lower"

        # Header title & floor tabs
        title_font = settings.FONTS.get("map_title", settings.FONTS["medium"])
        title_surf = title_font.render(t("map_title"), True, settings.COLOR_GOLD)
        surface.blit(title_surf, (modal_rect.left + 14, modal_rect.top + 8))

        if not self.is_fallback_house:
            tab_font = settings.FONTS.get("map_room", settings.FONTS["hud"])
            floors = [
                ("lower", t("map_floor_lower")),
                ("upper", t("map_floor_upper")),
            ]
            tab_right = modal_rect.right - 12
            for floor_id, label in reversed(floors):
                suffix = f" {t('map_here')}" if (floor_id == player_floor or current_name == "secret_passage") else ""
                full_label = label + suffix
                is_active = (self.active_floor == floor_id)
                t_col = settings.COLOR_GOLD if is_active else (150, 146, 140)
                t_surf = tab_font.render(full_label, True, t_col)
                tab_rect = pygame.Rect(tab_right - t_surf.get_width() - 12, modal_rect.top + 8, t_surf.get_width() + 12, 16)
                pygame.draw.rect(surface, (46, 38, 28) if is_active else (26, 25, 34), tab_rect, border_radius=3)
                pygame.draw.rect(surface, settings.COLOR_GOLD if is_active else (80, 76, 86), tab_rect, width=1, border_radius=3)
                surface.blit(t_surf, t_surf.get_rect(center=tab_rect.center))
                tab_right = tab_rect.left - 6

        pygame.draw.line(
            surface,
            (85, 72, 52),
            (modal_rect.left + 12, modal_rect.top + 30),
            (modal_rect.right - 12, modal_rect.top + 30),
            1,
        )

        # Floor plan diagram
        secret_revealed = self._is_secret_passage_revealed()
        if self.is_fallback_house:
            for r_a, r_b, p1, p2 in FALLBACK_CONNECTIONS:
                self._draw_connection(surface, r_a, r_b, p1, p2)
            for r_key, r_rect in FALLBACK_RECTS.items():
                self._draw_room_box(surface, r_key, r_rect, current_room)
        elif self.active_floor == "upper":
            for r_a, r_b, p1, p2 in UPPER_CONNECTIONS:
                self._draw_connection(surface, r_a, r_b, p1, p2)
            if secret_revealed:
                blocked = self._is_connection_blocked("master_bedroom", "secret_passage")
                col = (195, 55, 55) if blocked else (160, 142, 112)
                self._draw_dashed_line(surface, col, (408, 164), (408, 188))
            for r_key, r_rect in UPPER_RECTS.items():
                if r_key == "secret_passage" and not secret_revealed:
                    continue
                self._draw_room_box(surface, r_key, r_rect, current_room)
            self._draw_badge(surface, t("map_stairs_down"), (255, 102), (34, 30, 44), (165, 145, 95), (235, 220, 175))
        else:
            for r_a, r_b, p1, p2 in LOWER_CONNECTIONS:
                self._draw_connection(surface, r_a, r_b, p1, p2)
            if secret_revealed:
                blocked = self._is_connection_blocked("storage_room", "secret_passage")
                col = (195, 55, 55) if blocked else (160, 142, 112)
                self._draw_dashed_line(surface, col, (316, 118), (328, 118))
            for r_key, r_rect in LOWER_RECTS.items():
                if r_key == "secret_passage" and not secret_revealed:
                    continue
                self._draw_room_box(surface, r_key, r_rect, current_room)

            self._draw_badge(surface, t("map_stairs_up"), (82, 140), (34, 30, 44), (165, 145, 95), (235, 220, 175))

            exit_ready = bool(self.house and getattr(self.house, "power_restored", False) and self.player.has_item("key"))
            exit_bg = (22, 62, 34) if exit_ready else (55, 20, 22)
            exit_bd = (85, 210, 110) if exit_ready else (195, 65, 65)
            exit_fg = (190, 250, 205) if exit_ready else (245, 195, 195)
            self._draw_badge(surface, t("map_exit"), (427, 57), exit_bg, exit_bd, exit_fg)

        # Footer legend & controls
        footer_y = modal_rect.bottom - 14
        pygame.draw.line(
            surface,
            (65, 58, 46),
            (modal_rect.left + 12, footer_y - 10),
            (modal_rect.right - 12, footer_y - 10),
            1,
        )
        foot_font = settings.FONTS.get("map_room", settings.FONTS["hud"])
        pygame.draw.circle(surface, (75, 235, 120), (modal_rect.left + 20, footer_y), 3)
        you_surf = foot_font.render(t("map_legend_you"), True, (205, 200, 190))
        surface.blit(you_surf, you_surf.get_rect(left=modal_rect.left + 27, centery=footer_y))

        bx = modal_rect.left + 36 + you_surf.get_width() + 12
        pygame.draw.line(surface, (235, 80, 80), (bx - 2, footer_y - 2), (bx + 2, footer_y + 2), 2)
        pygame.draw.line(surface, (235, 80, 80), (bx + 2, footer_y - 2), (bx - 2, footer_y + 2), 2)
        lock_surf = foot_font.render(t("map_legend_locked"), True, (205, 200, 190))
        surface.blit(lock_surf, lock_surf.get_rect(left=bx + 7, centery=footer_y))

        ctrl_surf = foot_font.render(t("map_controls"), True, (180, 172, 155))
        surface.blit(ctrl_surf, ctrl_surf.get_rect(right=modal_rect.right - 14, centery=footer_y))
