"""
HUD module for rendering battery and stamina gauges, equipped item, prompts, and stealth indicators.
"""

import math
import pygame

import settings
from src.i18n import t, get_room_display_name
from src.ui.RoomBanner import RoomBanner


class HUD:
    def __init__(self) -> None:
        self.pulse_timer = 0.0
        self.room_banner = RoomBanner()

    def show_room_banner(self, room) -> None:
        self.room_banner.show(get_room_display_name(room))

    def update(self, dt: float) -> None:
        self.pulse_timer += dt
        self.room_banner.update(dt)

    def render(self, surface: pygame.Surface, player, audio_manager, prompt_text: str = "") -> None:
        # 1. Flashlight Battery Gauge (Top-Left)
        bat_w = 60
        bat_h = 10
        bat_x = 12
        bat_y = 12

        # Battery outline
        pygame.draw.rect(surface, (40, 40, 40), (bat_x, bat_y, bat_w, bat_h), border_radius=2)
        pygame.draw.rect(surface, (200, 200, 200), (bat_x, bat_y, bat_w, bat_h), width=1, border_radius=2)
        pygame.draw.rect(surface, (200, 200, 200), (bat_x + bat_w, bat_y + 2, 3, bat_h - 4))

        # Battery charge fill
        pct = max(0.0, player.battery / 100.0)
        fill_w = int((bat_w - 4) * pct)
        if pct > 0.5:
            fill_col = (50, 210, 50)
        elif pct > 0.2:
            fill_col = (230, 190, 30)
        else:
            # Flashing red when battery is low
            blink = int(150 + 100 * math.sin(self.pulse_timer * 8.0))
            fill_col = (blink, 20, 20)

        if fill_w > 0:
            pygame.draw.rect(surface, fill_col, (bat_x + 2, bat_y + 2, fill_w, bat_h - 4))

        bat_label = settings.FONTS["small"].render(f"{t('hud_battery')}: {int(player.battery)}%", True, settings.COLOR_WHITE)
        surface.blit(bat_label, (bat_x + bat_w + 8, bat_y - 1))

        # 2. Granny-style single item held in hand (Top-Right)
        if hasattr(player, "equipped_item") and player.equipped_item:
            equipped = player.equipped_item
            name = t(f"item_{equipped}") if equipped else t("hud_none")
            badge_text = f"{t('hand_equipped')}{name}"
            badge_surf = settings.FONTS["small"].render(badge_text, True, settings.COLOR_GOLD)
            sub_text = t("drop_item")
            sub_surf = settings.FONTS.get("hud", settings.FONTS["small"]).render(sub_text, True, (160, 155, 140))

            w = max(badge_surf.get_width(), sub_surf.get_width()) + 14
            h = badge_surf.get_height() + sub_surf.get_height() + 6
            box_x = settings.VIRTUAL_WIDTH - w - 10
            box_y = 8

            bg_box = pygame.Rect(box_x, box_y, w, h)
            pygame.draw.rect(surface, (15, 15, 22, 210), bg_box, border_radius=4)
            pygame.draw.rect(surface, (90, 80, 60), bg_box, width=1, border_radius=4)

            surface.blit(badge_surf, (bg_box.centerx - badge_surf.get_width() // 2, box_y + 3))
            surface.blit(sub_surf, (bg_box.centerx - sub_surf.get_width() // 2, box_y + badge_surf.get_height() + 3))
        else:
            empty_text = t("hand_empty")
            empty_surf = settings.FONTS["small"].render(empty_text, True, (140, 140, 140))
            box_x = settings.VIRTUAL_WIDTH - empty_surf.get_width() - 18
            box_y = 8
            bg_box = pygame.Rect(box_x, box_y, empty_surf.get_width() + 12, empty_surf.get_height() + 6)
            pygame.draw.rect(surface, (15, 15, 22, 180), bg_box, border_radius=4)
            pygame.draw.rect(surface, (70, 70, 70), bg_box, width=1, border_radius=4)
            surface.blit(empty_surf, (bg_box.centerx - empty_surf.get_width() // 2, box_y + 3))

        # 3. Stamina bar (Down-Left)
        stamina_w = 60
        stamina_h = 10
        stamina_x = 12
        stamina_y = settings.VIRTUAL_HEIGHT - 22

        is_exhausted = getattr(player, "is_exhausted", False)
        if is_exhausted:
            pulse = int(165 + 85 * math.sin(self.pulse_timer * 10.0))
            stamina_col = (pulse, 35, 35)
            stamina_text = f"{t('hud_exhausted')} ({int(player.stamina)}%)"
        else:
            stamina_col = settings.COLOR_GOLD
            stamina_text = f"{t('hud_stamina')}: {int(player.stamina)}%"

        pygame.draw.rect(surface, (40, 40, 40), (stamina_x, stamina_y, stamina_w, stamina_h), border_radius=2)
        pygame.draw.rect(surface, (200, 200, 200), (stamina_x, stamina_y, stamina_w, stamina_h), width=1, border_radius=2)
        stamina_pct = max(0.0, min(1.0, player.stamina / 100.0))
        stamina_fill_w = int((stamina_w - 4) * stamina_pct)
        if stamina_fill_w > 0:
            pygame.draw.rect(
                surface,
                stamina_col,
                (stamina_x + 2, stamina_y + 2, stamina_fill_w, stamina_h - 4),
            )

        stamina_label = settings.FONTS["small"].render(
            stamina_text,
            True,
            stamina_col,
        )
        surface.blit(stamina_label, (stamina_x + stamina_w + 8, stamina_y - 1))

        # Subtle minimap shortcut hint (Down-Right)
        map_hint = settings.FONTS.get("hud", settings.FONTS["small"]).render(
            t("hud_map_hint"), True, (155, 148, 132)
        )
        surface.blit(map_hint, map_hint.get_rect(right=settings.VIRTUAL_WIDTH - 12, bottom=settings.VIRTUAL_HEIGHT - 10))

        # 4. Contextual interaction prompt at bottom center
        if prompt_text:
            p_surf = settings.FONTS["small"].render(prompt_text, True, settings.COLOR_WHITE)
            bg_rect = p_surf.get_rect(center=(settings.VIRTUAL_WIDTH // 2, settings.VIRTUAL_HEIGHT - 18))
            padded_rect = bg_rect.inflate(18, 8)
            pygame.draw.rect(surface, (10, 10, 16, 225), padded_rect, border_radius=4)
            pygame.draw.rect(surface, (150, 130, 75), padded_rect, width=1, border_radius=4)
            surface.blit(p_surf, bg_rect)

        # 5. Dark Souls-style room entry banner
        self.room_banner.render(surface)

        # 6. Character thoughts & NPC dialogue banner (rendered on top of lighting)
        player.render_thought(surface, prompt_active=bool(prompt_text))
