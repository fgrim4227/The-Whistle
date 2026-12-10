"""Horizontal breath-control minigame played while Andreas is hiding."""

import math
import random
from typing import Any, Callable, Optional

import pygame

import settings
from src.i18n import t
from src.minigames.BaseMinigame import BaseMinigame


class BreathControlMinigame(BaseMinigame):
    TRACK_WIDTH = 320
    SAFE_WIDTH = 61.6
    MIN_SAFE_WIDTH = 20.0
    MAX_STALL_DURATION = 180.0
    SUFFOCATION_START = 165.0
    BALL_RADIUS = 6
    PANIC_LIMIT = 1.8
    PANIC_RECOVERY_RATE = 1.25
    SAFE_ZONE_SPEED = 190.0

    def __init__(
        self,
        play_state: Any,
        target_object: Any = None,
        on_success: Optional[Callable[[], None]] = None,
        on_fail: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(play_state, target_object, on_success, on_fail)
        self.space_held = False
        self.track_left = (settings.VIRTUAL_WIDTH - self.TRACK_WIDTH) / 2
        self.track_right = self.track_left + self.TRACK_WIDTH
        self.elapsed_time = float(getattr(play_state, "hide_fatigue", 0.0))
        self.current_breath_volume = getattr(settings, "PLAYER_HIDDEN_BREATH_VOLUME", 0.25)
        self.current_safe_width = self._compute_safe_width()
        self.safe_center = settings.VIRTUAL_WIDTH / 2
        self.ball_x = self.safe_center
        self.ball_velocity = random.choice((-1.0, 1.0)) * random.uniform(65.0, 105.0)
        self.direction_change_timer = random.uniform(0.65, 1.25)
        self.panic = 0.0

    def _progress(self) -> float:
        return min(1.0, self.elapsed_time / self.MAX_STALL_DURATION)

    def _overtime(self) -> float:
        return max(0.0, self.elapsed_time - self.MAX_STALL_DURATION)

    def _exp_difficulty(self) -> float:
        """Normalized exponential escalation factor [0.0..1.0] across 0..180s."""
        p = self._progress()
        return (math.exp(3.0 * p) - 1.0) / (math.exp(3.0) - 1.0)

    def _compute_safe_width(self) -> float:
        d = self._exp_difficulty()
        ot = self._overtime()
        return max(14.0, self.SAFE_WIDTH - (self.SAFE_WIDTH - self.MIN_SAFE_WIDTH) * d - ot * 1.5)

    def _compute_speed_multiplier(self) -> float:
        d = self._exp_difficulty()
        ot = self._overtime()
        return 1.0 + 0.90 * d + ot * 0.10

    def handle_action(self, input_id: str, input_data: Any) -> bool:
        if super().handle_action(input_id, input_data):
            if self.play_state.player.is_hidden:
                self.play_state.player.exit_hide()
            return True

        if input_id == "action":
            self.space_held = bool(getattr(input_data, "pressed", True))
            return True

        if input_id == "interact" and getattr(input_data, "pressed", True):
            self._leave_hiding()
            return True

        return False

    def _leave_hiding(self) -> None:
        self.close()
        if self.play_state.player.is_hidden:
            self.play_state.player.exit_hide()

    def _fail(self) -> None:
        player = self.play_state.player
        monster = self.play_state.monster
        player_x, player_y = player.get_center()

        monster.hear_noise(player_x, player_y, radius=1000.0)
        self.play_state.hide_cooldown = settings.HIDE_RETRY_COOLDOWN
        self.play_state.hide_fatigue = 0.0
        settings.stop_channel("player_hidden_breath")
        self.close()
        player.exit_hide()
        player.set_thought("thought_breathing_failed", duration=3.0)

    def update(self, dt: float) -> None:
        super().update(dt)
        if not self.is_active:
            return

        if not self.play_state.player.is_hidden:
            self.close()
            return

        self.elapsed_time += dt
        if hasattr(self.play_state, "hide_fatigue"):
            self.play_state.hide_fatigue = self.elapsed_time

        d = self._exp_difficulty()
        ot = self._overtime()
        self.current_safe_width = self._compute_safe_width()

        base_vol = getattr(settings, "PLAYER_HIDDEN_BREATH_VOLUME", 0.25)
        self.current_breath_volume = min(0.75, base_vol + 0.42 * d)
        ch_breath = settings.AUDIO_CHANNELS.get("player_hidden_breath")
        if ch_breath and ch_breath.get_busy():
            ch_breath.set_volume(self.current_breath_volume)

        movement = 1.0 if self.space_held else -1.0
        half_safe_width = self.current_safe_width / 2.0
        self.safe_center += movement * self.SAFE_ZONE_SPEED * dt
        self.safe_center = max(
            self.track_left + half_safe_width,
            min(self.track_right - half_safe_width, self.safe_center),
        )

        self.direction_change_timer -= dt
        if self.direction_change_timer <= 0.0:
            mult = self._compute_speed_multiplier()
            if d > 0.25 and self.ball_velocity != 0.0:
                cur_dir = 1.0 if self.ball_velocity > 0.0 else -1.0
                direction = -cur_dir if random.random() < 0.7 else cur_dir
            else:
                direction = random.choice((-1.0, 1.0))
            self.ball_velocity = direction * random.uniform(65.0, 115.0) * mult
            min_t = max(0.12, 0.55 - 0.43 * d)
            max_t = max(0.26, 1.25 - 0.99 * d)
            self.direction_change_timer = random.uniform(min_t, max_t)

        self.ball_x += self.ball_velocity * dt
        ball_min = self.track_left + self.BALL_RADIUS
        ball_max = self.track_right - self.BALL_RADIUS
        if self.ball_x <= ball_min:
            self.ball_x = ball_min
            self.ball_velocity = abs(self.ball_velocity)
        elif self.ball_x >= ball_max:
            self.ball_x = ball_max
            self.ball_velocity = -abs(self.ball_velocity)

        panic_fill_rate = 1.0 + 1.4 * d
        recovery_rate = max(0.22, self.PANIC_RECOVERY_RATE * (1.0 - 0.78 * d))
        suffocation = (
            (self.elapsed_time - self.SUFFOCATION_START) * 0.045 + ot * 0.90
            if self.elapsed_time >= self.SUFFOCATION_START
            else 0.0
        )

        safe_left = self.safe_center - half_safe_width
        safe_right = self.safe_center + half_safe_width
        if safe_left <= self.ball_x <= safe_right:
            self.panic = max(0.0, self.panic + (suffocation - recovery_rate) * dt)
        else:
            self.panic += (panic_fill_rate + suffocation) * dt

        if self.panic >= self.PANIC_LIMIT:
            self._fail()

    def render(self, surface: pygame.Surface) -> None:
        d = self._exp_difficulty()
        shake_x = 0
        if d > 0.45 or self.panic > 0.65 * self.PANIC_LIMIT:
            amp = 2 if (d > 0.80 or self.panic > 0.85 * self.PANIC_LIMIT) else 1
            shake_x = random.randint(-amp, amp)

        border_col = (
            int(115 + (215 - 115) * d),
            int(93 + (55 - 93) * d),
            int(81 + (55 - 81) * d),
        )

        panel_rect = pygame.Rect(58 + shake_x, 224, settings.VIRTUAL_WIDTH - 116, 60)
        panel = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        panel.fill((10, 9, 13, 238))
        surface.blit(panel, panel_rect.topleft)
        pygame.draw.rect(surface, border_col, panel_rect, width=1, border_radius=5)

        center_x = settings.VIRTUAL_WIDTH // 2 + shake_x
        instruction = settings.FONTS["hud"].render(t("breathing_instruction"), True, (235, 225, 210))
        surface.blit(instruction, instruction.get_rect(center=(center_x, 232)))

        track_rect = pygame.Rect(int(self.track_left) + shake_x, 243, self.TRACK_WIDTH, 18)
        pygame.draw.rect(surface, (30, 29, 34), track_rect, border_radius=4)
        pygame.draw.rect(surface, (120, 115, 110), track_rect, width=1, border_radius=4)

        if d <= 0.45:
            ratio = d / 0.45
            safe_col = (
                int(80 + (215 - 80) * ratio),
                int(145 + (165 - 145) * ratio),
                int(105 + (50 - 105) * ratio),
            )
        else:
            ratio = (d - 0.45) / 0.55
            safe_col = (
                215,
                int(165 + (42 - 165) * ratio),
                int(50 + (42 - 50) * ratio),
            )

        safe_rect = pygame.Rect(
            round(self.safe_center - self.current_safe_width / 2) + shake_x,
            track_rect.top + 2,
            round(self.current_safe_width),
            track_rect.height - 4,
        )
        pygame.draw.rect(surface, safe_col, safe_rect, border_radius=3)
        pygame.draw.circle(
            surface,
            (220, 35, 42),
            (round(self.ball_x) + shake_x, track_rect.centery),
            self.BALL_RADIUS,
        )
        pygame.draw.circle(
            surface,
            (255, 145, 145),
            (round(self.ball_x - 2) + shake_x, track_rect.centery - 2),
            2,
        )

        panic_rect = pygame.Rect(track_rect.left, 266, self.TRACK_WIDTH, 5)
        pygame.draw.rect(surface, (45, 35, 36), panic_rect, border_radius=2)
        panic_fill = panic_rect.copy()
        panic_fill.width = round(panic_rect.width * min(1.0, self.panic / self.PANIC_LIMIT))
        if panic_fill.width:
            pygame.draw.rect(surface, (190, 45, 45), panic_fill, border_radius=2)
