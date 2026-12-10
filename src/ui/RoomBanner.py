"""Dark Souls-style room entry banner with smooth fade and expanding divider."""

from typing import Optional
import pygame

import settings


class RoomBanner:
    FADE_IN = 0.65
    HOLD = 1.60
    FADE_OUT = 0.85
    TOTAL_DURATION = FADE_IN + HOLD + FADE_OUT

    def __init__(self) -> None:
        self.timer: float = 0.0
        self.active: bool = False
        self.text: str = ""
        self._cached_surface: Optional[pygame.Surface] = None
        self._line_max_half_w: int = 0
        self._line_surface: Optional[pygame.Surface] = None

    def show(self, room_title: str) -> None:
        """Prepares and caches the banner surface for a newly entered room."""
        clean_title = (room_title or "").strip()
        if not clean_title:
            return

        self.text = clean_title.upper()
        self.timer = 0.0
        self.active = True

        font = settings.FONTS.get("room_banner", settings.FONTS["medium"])
        text_surf = font.render(self.text, True, (234, 224, 198))
        shadow_surf = font.render(self.text, True, (10, 6, 8))
        text_w, text_h = text_surf.get_size()

        strip_w = max(240, text_w + 80)
        strip_h = max(38, text_h + 16)
        strip = pygame.Surface((strip_w, strip_h), pygame.SRCALPHA)

        # Horizontal vignette backdrop fading cleanly at left and right edges
        fade_margin = 40
        for x in range(strip_w):
            if x < fade_margin:
                edge_alpha = int(155 * (x / fade_margin))
            elif x >= strip_w - fade_margin:
                edge_alpha = int(155 * ((strip_w - 1 - x) / fade_margin))
            else:
                edge_alpha = 155
            pygame.draw.line(strip, (8, 6, 10, edge_alpha), (x, 0), (x, strip_h - 1))

        tx = (strip_w - text_w) // 2
        ty = (strip_h - text_h) // 2 - 2
        strip.blit(shadow_surf, (tx + 1, ty + 1))
        strip.blit(text_surf, (tx, ty))

        self._cached_surface = strip
        self._line_max_half_w = min(210, max(75, text_w // 2 + 26))
        self._line_surface = pygame.Surface((self._line_max_half_w * 2 + 12, 9), pygame.SRCALPHA)

    def update(self, dt: float) -> None:
        if not self.active:
            return
        self.timer += dt
        if self.timer >= self.TOTAL_DURATION:
            self.active = False

    def render(self, surface: pygame.Surface) -> None:
        if not self.active or not self._cached_surface:
            return

        if self.timer < self.FADE_IN:
            t_norm = min(1.0, self.timer / self.FADE_IN)
            # Quadratic ease-out
            eased = 1.0 - (1.0 - t_norm) * (1.0 - t_norm)
            alpha_norm = eased
            line_progress = eased
        elif self.timer < self.FADE_IN + self.HOLD:
            alpha_norm = 1.0
            line_progress = 1.0
        else:
            t_out = (self.timer - self.FADE_IN - self.HOLD) / self.FADE_OUT
            alpha_norm = max(0.0, 1.0 - t_out)
            line_progress = 1.0

        alpha = max(0, min(255, int(255 * alpha_norm)))
        if alpha <= 0:
            return

        center_x = settings.VIRTUAL_WIDTH // 2
        self._cached_surface.set_alpha(alpha)
        banner_rect = self._cached_surface.get_rect(center=(center_x, 54))
        surface.blit(self._cached_surface, banner_rect)

        half_w = max(2, int(self._line_max_half_w * line_progress))
        if self._line_surface:
            self._line_surface.fill((0, 0, 0, 0))
            lcx = self._line_surface.get_width() // 2
            lcy = 4
            pygame.draw.line(
                self._line_surface,
                (198, 170, 96, alpha),
                (lcx - half_w, lcy),
                (lcx + half_w, lcy),
                1,
            )
            diamond = [(lcx, lcy - 3), (lcx + 3, lcy), (lcx, lcy + 3), (lcx - 3, lcy)]
            pygame.draw.polygon(self._line_surface, (230, 200, 118, alpha), diamond)
            surface.blit(self._line_surface, (center_x - lcx, 66 - lcy))
