"""
Player class (Paramedic protagonist - Andreas).
Manages directional movement with collisions, spritesheet animations,
flashlight, battery and stamina consumption, stealth hiding state, and inner monologues.
"""

from typing import Optional, List, Dict, Tuple
import pygame
from gale.animation import Animation
from gale.command import CommandBindings
from gale.state import StateMachine

import settings
from src.commands import (
    CYCLE_ITEM,
    DROP,
    FLASHLIGHT,
    INTERACT,
    MOVE_DOWN,
    MOVE_LEFT,
    MOVE_RIGHT,
    MOVE_UP,
    RUN,
    SELECT_SLOT_1,
    SELECT_SLOT_2,
    SELECT_SLOT_3,
    SELECT_SLOT_4,
    SELECT_SLOT_5,
    STOP_MOVE_DOWN,
    STOP_MOVE_LEFT,
    STOP_MOVE_RIGHT,
    STOP_MOVE_UP,
    STOP_RUN,
    THROW,
)
from src.definitions import entity as entity_defs
from src.entities.BaseEntity import BaseEntity
from src.i18n import t
from src.states.entity.player.PlayerHidingState import PlayerHidingState
from src.states.entity.player.PlayerIdleState import PlayerIdleState
from src.states.entity.player.PlayerWalkState import PlayerWalkState


class Player(BaseEntity):
    def __init__(self, x: float, y: float) -> None:
        width, height = entity_defs.PLAYER_SIZE
        super().__init__(x, y, width=width, height=height, speed=settings.PLAYER_SPEED)
        self.flashlight_on = True
        self.battery = 100.0
        self.stamina = 100.0
        self.is_hidden = False
        self.current_hiding_spot = None

        # Inventory storage (stores active tool or key held in hand)
        self.inventory: List[str] = []
        self.selected_item_index: int = 0

        self.is_running = False
        self.actually_moved = False
        self.step_timer = 0.0
        self.footstep_taken = False
        self.exhausted_timer: float = 0.0
        self.exhausted_noise_timer: float = 0.0
        self.exhausted_breath_emitted: bool = False

        # Movement intent, updated by MOVE_*/STOP_MOVE_* commands and
        # resolved into actual movement by update_movement() every frame.
        self.held: Dict[str, bool] = {
            "move_left": False,
            "move_right": False,
            "move_up": False,
            "move_down": False,
        }

        # Edge-triggered intent: interact/throw/drop are one-shot actions
        # resolved (and cleared) by PlayState.update(), since they need
        # access to the current room/house/monster to resolve.
        self.interact_requested = False
        self.throw_requested = False
        self.drop_requested = False

        self.command_bindings = CommandBindings()
        self.command_bindings.bind("move_left", press=MOVE_LEFT, release=STOP_MOVE_LEFT)
        self.command_bindings.bind("move_right", press=MOVE_RIGHT, release=STOP_MOVE_RIGHT)
        self.command_bindings.bind("move_up", press=MOVE_UP, release=STOP_MOVE_UP)
        self.command_bindings.bind("move_down", press=MOVE_DOWN, release=STOP_MOVE_DOWN)
        self.command_bindings.bind("run", press=RUN, release=STOP_RUN)
        self.command_bindings.bind("interact", press=INTERACT)
        self.command_bindings.bind("throw", press=THROW)
        self.command_bindings.bind("action", press=THROW)
        self.command_bindings.bind("drop", press=DROP)
        self.command_bindings.bind("flashlight", press=FLASHLIGHT)
        self.command_bindings.bind("cycle_item", press=CYCLE_ITEM)
        self.command_bindings.bind("slot_1", press=SELECT_SLOT_1)
        self.command_bindings.bind("slot_2", press=SELECT_SLOT_2)
        self.command_bindings.bind("slot_3", press=SELECT_SLOT_3)
        self.command_bindings.bind("slot_4", press=SELECT_SLOT_4)
        self.command_bindings.bind("slot_5", press=SELECT_SLOT_5)
        
        # Directional animations
        self.animations: Dict[str, Animation]
        self._animation_textures: Dict[str, str]
        self.animations, self._animation_textures = self._create_animations()
        self.current_animation = self.animations.get("idle-down")
        self.current_texture = self._animation_textures.get("idle-down")
        self.is_moving = False

        self.state_machine = StateMachine({
            "idle": lambda sm: PlayerIdleState(self, sm),
            "walk": lambda sm: PlayerWalkState(self, sm),
            "hiding": lambda sm: PlayerHidingState(self, sm),
        })
        self.state_name = "idle"
        self.state_machine.change(self.state_name)

        # Internal thought / monologue system
        self.current_thought: Optional[str] = "thought_intro"
        self.thought_timer = 5.0

    @property
    def equipped_item(self) -> Optional[str]:
        """Returns the currently held item in hand (Granny single-slot), if any."""
        if self.inventory:
            return self.inventory[0]
        return None

    @equipped_item.setter
    def equipped_item(self, item: Optional[str]) -> None:
        if item is None:
            self.inventory.clear()
            self.selected_item_index = 0
            return
        self.inventory = [item]
        self.selected_item_index = 0

    @property
    def is_exhausted(self) -> bool:
        return self.exhausted_timer > 0.0

    @property
    def is_sprinting(self) -> bool:
        return (
            self.is_running
            and self.stamina > 0.0
            and self.is_moving
            and not self.is_hidden
            and not self.is_exhausted
        )

    @property
    def is_actually_running(self) -> bool:
        return (
            self.is_sprinting
            and getattr(self, "actually_moved", False)
        )

    def add_item(self, item: str) -> bool:
        """Adds or sets the single active item in hand."""
        self.inventory = [item]
        self.selected_item_index = 0
        return True

    def remove_item(self, item: str) -> bool:
        """Removes an item from hand (e.g. dropped or consumed keys)."""
        if item in self.inventory:
            self.inventory.remove(item)
            self.selected_item_index = 0
            return True
        return False

    def has_item(self, item: Optional[str]) -> bool:
        """Checks if player possesses the given item in any inventory slot."""
        if not item:
            return False
        return item in self.inventory

    def select_slot(self, index: int) -> None:
        """Selects an active inventory slot by index (0-4)."""
        if 0 <= index < len(self.inventory):
            self.selected_item_index = index

    def cycle_item(self) -> None:
        """Cycles to the next item in inventory."""
        if self.inventory:
            self.selected_item_index = (self.selected_item_index + 1) % len(self.inventory)

    def _create_animations(self) -> Tuple[Dict[str, Animation], Dict[str, str]]:
        return entity_defs.build_animations(
            entity_defs.PLAYER_ANIMATIONS, entity_defs.PLAYER_FALLBACK_COLOR, entity_defs.PLAYER_SPRITE_SIZE
        )

    def change_animation(self, anim_name: str) -> None:
        if self.flashlight_on and f"{anim_name}-flashlight" in self.animations:
            anim_name = f"{anim_name}-flashlight"
        if anim_name in self.animations and self.current_animation != self.animations[anim_name]:
            self.current_animation = self.animations[anim_name]
            self.current_animation.reset()
            self.current_texture = self._animation_textures.get(anim_name)


            

    def change_state(self, state_name: str, *args, **kwargs) -> None:
        if state_name == self.state_name:
            return
        self.state_machine.change(state_name, *args, **kwargs)
        self.state_name = state_name

    def get_collision_rect(self) -> pygame.Rect:
        # Feet collision rect (bottom 16x16 area) for natural top-down perspective
        return pygame.Rect(int(self.x), int(self.y + 16), 16, 16)

    def toggle_flashlight(self) -> None:
        if self.battery > 0:
            self.flashlight_on = not self.flashlight_on
        else:
            self.flashlight_on = False
        base = "walk" if self.is_moving else "idle"
        self.change_animation(f"{base}-{self.direction}")


    def recharge_battery(self, amount: float = settings.BATTERY_RECHARGE_AMOUNT) -> None:
        self.battery = min(100.0, self.battery + amount)
        self.flashlight_on = True

    def set_thought(self, text_key: str, duration: float = 4.0) -> None:
        self.current_thought = text_key
        self.thought_timer = duration

    def hide(self, spot) -> None:
        self.clear_movement()
        self.is_hidden = True
        self.current_hiding_spot = spot
        self.flashlight_on = False
        self.change_state("hiding")
        settings.stop_channel("player_run")
        settings.stop_channel("player_exhausted_breath")

    def exit_hide(self) -> None:
        self.is_hidden = False
        self.current_hiding_spot = None
        self.change_state("idle")
        settings.stop_channel("player_hidden_breath")

    def clear_movement(self) -> None:
        """Completely halts movement and clears all held directional inputs, running status, and velocity."""
        for key in self.held:
            self.held[key] = False
        self.is_running = False
        self.is_moving = False
        self.actually_moved = False
        self.vx = 0.0
        self.vy = 0.0
        self.step_timer = 0.0
        self.footstep_taken = False
        self.interact_requested = False
        self.throw_requested = False
        settings.stop_channel("player_run")
        if not self.is_hidden:
            self.change_state("idle")
            if self.direction:
                self.change_animation(f"idle-{self.direction}")

    def clear_held(self) -> None:
        self.clear_movement()

    def sync_movement_keys(self) -> None:
        """Synchronizes movement and run states with actual physical keyboard state."""
        keys = pygame.key.get_pressed()
        get_k = (lambda k: keys.get(k, False)) if isinstance(keys, dict) else (lambda k: keys[k])
        self.held["move_left"] = bool(get_k(pygame.K_LEFT) or get_k(pygame.K_a))
        self.held["move_right"] = bool(get_k(pygame.K_RIGHT) or get_k(pygame.K_d))
        self.held["move_up"] = bool(get_k(pygame.K_UP) or get_k(pygame.K_w))
        self.held["move_down"] = bool(get_k(pygame.K_DOWN) or get_k(pygame.K_s))
        self.is_running = bool(get_k(pygame.K_LCTRL) or get_k(pygame.K_RCTRL))
        self.is_moving = any(self.held.values())
        if not self.is_moving:
            self.vx = 0.0
            self.vy = 0.0
            self.step_timer = 0.0
            self.footstep_taken = False
            self.actually_moved = False
            settings.stop_channel("player_run")
            if not self.is_hidden:
                self.change_state("idle")
                if self.direction:
                    self.change_animation(f"idle-{self.direction}")

    def update_movement(self, obstacles: List[pygame.Rect], dt: float) -> None:
        if self.is_hidden:
            self.actually_moved = False
            return

        dx = 0.0
        dy = 0.0

        if self.held["move_left"]:
            dx -= 1.0
            self.direction = "left"
        if self.held["move_right"]:
            dx += 1.0
            self.direction = "right"
        if self.held["move_up"]:
            dy -= 1.0
            self.direction = "up"
        if self.held["move_down"]:
            dy += 1.0
            self.direction = "down"

        self.is_moving = (dx != 0.0 or dy != 0.0)
        self.change_state("walk" if self.is_moving else "idle")
        if self.is_moving:
            self.change_animation(f"walk-{self.direction}")

        current_speed = settings.PLAYER_RUN_SPEED if self.is_sprinting else self.speed

        if self.is_moving:
            step_interval = 0.25 if self.is_sprinting else 0.44
            self.step_timer += dt
            if self.step_timer >= step_interval:
                self.step_timer = 0.0
                self.footstep_taken = True
        else:
            self.step_timer = 0.0
            self.footstep_taken = False

        if dx != 0.0 and dy != 0.0:
            inv = 0.70710678
            dx *= inv
            dy *= inv

        # Collision resolution per axis on character feet
        old_x, old_y = self.x, self.y
        new_x = self.x + dx * current_speed * dt
        feet_rect_x = pygame.Rect(int(new_x), int(self.y + 16), 16, 16)
        if not any(feet_rect_x.colliderect(obs) for obs in obstacles):
            self.x = new_x

        new_y = self.y + dy * current_speed * dt
        feet_rect_y = pygame.Rect(int(self.x), int(new_y + 16), 16, 16)
        if not any(feet_rect_y.colliderect(obs) for obs in obstacles):
            self.y = new_y

        self.actually_moved = (self.x != old_x or self.y != old_y)

    def update(self, dt: float) -> None:
        # Update active animation frame
        if self.current_animation:
            self.current_animation.update(dt)

        # Flashlight battery drain
        if self.flashlight_on:
            self.battery = max(0.0, self.battery - settings.BATTERY_DRAIN_RATE * dt)
            if self.battery <= 0.0:
                self.flashlight_on = False

        # Stamina consumption & recovery:
        # Only drains when actively running and moving forward.
        if self.is_actually_running:
            self.stamina = max(0.0, self.stamina - settings.STAMINA_DRAIN_RATE * dt)
            if self.stamina <= 0.0 and not self.is_exhausted:
                self.exhausted_timer = settings.STAMINA_EXHAUSTION_DURATION
                self.exhausted_noise_timer = 0.0
                self.exhausted_breath_emitted = True
                self.set_thought("thought_exhausted", duration=3.0)
        elif self.is_exhausted or not self.is_running or not self.is_moving:
            self.stamina = min(100.0, self.stamina + settings.STAMINA_RECHARGE_RATE * dt)

        # Stamina exhaustion cooldown & audible panting pulses
        if self.exhausted_timer > 0.0:
            self.exhausted_timer = max(0.0, self.exhausted_timer - dt)
            if not self.is_hidden:
                self.exhausted_noise_timer += dt
                if self.exhausted_noise_timer >= settings.EXHAUSTED_NOISE_INTERVAL:
                    self.exhausted_noise_timer = 0.0
                    self.exhausted_breath_emitted = True

        # Player running audio management:
        ch = settings.AUDIO_CHANNELS.get("player_run")
        if self.is_actually_running:
            if ch and not ch.get_busy():
                settings.play_sound("player_run", loops=-1, volume=settings.PLAYER_RUN_VOLUME, channel_name="player_run")
        else:
            if ch and ch.get_busy():
                settings.stop_channel("player_run")

        # Player exhausted heavy breathing audio management:
        ch_exh = settings.AUDIO_CHANNELS.get("player_exhausted_breath")
        if self.is_exhausted and not self.is_hidden:
            if ch_exh and not ch_exh.get_busy():
                vol = settings.PLAYER_EXHAUSTED_BREATH_VOLUME
                ch_started = settings.play_sound("hidden_breathing", loops=-1, volume=vol, channel_name="player_exhausted_breath")
                if ch_started:
                    ch_started.set_volume(vol)
        else:
            if ch_exh and ch_exh.get_busy():
                settings.stop_channel("player_exhausted_breath")

        # Thought display timer
        if self.thought_timer > 0.0:
            self.thought_timer -= dt
            if self.thought_timer <= 0.0:
                self.current_thought = None

    def render(self, surface: pygame.Surface, camera_offset: Tuple[int, int] = (0, 0)) -> None:
        if self.is_hidden:
            return  # Hidden inside wardrobe/table

        ox, oy = camera_offset

        frame = self.current_animation.get_current_frame() if self.current_animation else None
        frame_size = None
        if isinstance(frame, pygame.Rect):
            frame_size = (frame.width, frame.height)
        elif isinstance(frame, pygame.Surface):
            frame_size = frame.get_size()

        if frame_size is None:
            pygame.draw.rect(surface, entity_defs.PLAYER_FALLBACK_COLOR, self.get_rect().move(-ox, -oy))
        else:
            fw, fh = frame_size
            sprite_x = int(self.x - ox + (self.width - fw) / 2)
            sprite_y = int(self.y - oy + self.height - fh + entity_defs.PLAYER_SPRITE_BOTTOM_MARGIN)
            if isinstance(frame, pygame.Rect):
                surface.blit(settings.TEXTURES[self.current_texture], (sprite_x, sprite_y), frame)
            else:
                surface.blit(frame, (sprite_x, sprite_y))


    def render_thought(self, surface: pygame.Surface, prompt_active: bool = False) -> None:
        """Renders character thoughts and dialogue banners in screen space on top of lighting."""
        if not self.current_thought:
            return

        thought_text = t(self.current_thought)
        font = settings.FONTS.get("dialogue", settings.FONTS["small"])
        max_w = settings.VIRTUAL_WIDTH - 48

        # Word wrap into lines if text exceeds canvas width
        words = f'"{thought_text}"'.split(" ")
        lines = []
        cur_line = []
        for word in words:
            test_line = " ".join(cur_line + [word])
            if font.size(test_line)[0] <= max_w:
                cur_line.append(word)
            else:
                if cur_line:
                    lines.append(" ".join(cur_line))
                cur_line = [word]
        if cur_line:
            lines.append(" ".join(cur_line))

        if not lines:
            return

        rendered_lines = [font.render(l, True, (245, 245, 245)) for l in lines]
        total_h = sum(r.get_height() for r in rendered_lines) + (len(rendered_lines) - 1) * 3
        max_line_w = max(r.get_width() for r in rendered_lines)

        base_y = settings.VIRTUAL_HEIGHT - 44 if prompt_active else settings.VIRTUAL_HEIGHT - 24
        bg_rect = pygame.Rect(0, 0, max_line_w + 20, total_h + 10)
        bg_rect.center = (settings.VIRTUAL_WIDTH // 2, base_y - (total_h - rendered_lines[0].get_height()) // 2)

        pygame.draw.rect(surface, (12, 12, 18, 225), bg_rect, border_radius=5)
        pygame.draw.rect(surface, (120, 110, 85), bg_rect, width=1, border_radius=5)

        cur_y = bg_rect.top + 5
        for r in rendered_lines:
            r_rect = r.get_rect(centerx=bg_rect.centerx, top=cur_y)
            surface.blit(r, r_rect)
            cur_y += r.get_height() + 3
