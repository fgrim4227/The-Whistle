"""
El Silbón: Nightmare at the Cabin (2D Survival Horror)
Global configurations, constants, input mappings, audio channels, and resource paths.
"""

import pathlib
import sys
import pygame

from gale import frames
from gale import input_handler

# Keyboard action bindings
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_ESCAPE, "quit")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_p, "pause")

# Movement: Arrows and WASD
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_LEFT, "move_left")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_a, "move_left")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_RIGHT, "move_right")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_d, "move_right")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_UP, "move_up")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_w, "move_up")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_DOWN, "move_down")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_s, "move_down")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_LCTRL, "run")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_RCTRL, "run")

# Survival actions
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_e, "interact")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_f, "flashlight")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_q, "throw")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_SPACE, "action")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_TAB, "objectives")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_m, "toggle_map")

# Inventory management
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_g, "drop")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_c, "cycle_item")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_1, "slot_1")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_2, "slot_2")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_3, "slot_3")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_4, "slot_4")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_5, "slot_5")

# Menu navigation and screen control
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_RETURN, "enter")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_KP_ENTER, "enter")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_l, "toggle_language")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_F11, "toggle_fullscreen")
input_handler.InputHandler.set_keyboard_action(input_handler.KEY_RETURN, "toggle_fullscreen", modifiers=input_handler.MOD_ALT)

TITLE = "El Silbon"

# Language configuration boolean: False = Spanish (default), True = English
IS_ENGLISH: bool = False

if getattr(sys, "frozen", False):
    meipass = pathlib.Path(getattr(sys, "_MEIPASS", ""))
    exe_dir = pathlib.Path(sys.executable).parent
    if (meipass / "assets").exists():
        BASE_DIR = meipass
    elif (exe_dir / "assets").exists():
        BASE_DIR = exe_dir
    else:
        BASE_DIR = meipass
else:
    BASE_DIR = pathlib.Path(__file__).parent

# Virtual Resolution: Exact 16:9 ratio with 32x32 tiles (16 cols x 9 rows)
VIRTUAL_WIDTH = 512
VIRTUAL_HEIGHT = 288

# Actual window resolution (uniform 2.5x scale)
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

TILE_SIZE = 32
GRID_COLS = VIRTUAL_WIDTH // TILE_SIZE  # 16
GRID_ROWS = VIRTUAL_HEIGHT // TILE_SIZE  # 9

# Gameplay and survival parameters
PLAYER_SPEED = 69  # px/s
PLAYER_RUN_SPEED = 110 # px/s
PLAYER_RUN_VOLUME = 0.2  # Running footsteps volume (0.0 to 1.0)
PLAYER_HIDDEN_BREATH_VOLUME = 0.25  # Breathing volume while hiding (0.0 to 1.0) - audible but not overpowering
PLAYER_EXHAUSTED_BREATH_VOLUME = 0.45  # Heavy panting volume when stamina reaches 0
STAMINA_EXHAUSTION_DURATION = 5.0  # Seconds of exhaustion penalty upon draining stamina to 0
EXHAUSTED_NOISE_INTERVAL = 1.2  # Seconds between loud panting noise alerts while exhausted
EXHAUSTED_NOISE_RADIUS = 450.0  # Monster hearing radius for exhausted panting
EXHAUSTED_DETECTION_BONUS = 100.0  # Extra sight/awareness radius while player is exhausted
HIDE_RETRY_COOLDOWN = 3.0  # Seconds before hiding is available again after a breath-control failure
MONSTER_PATROL_SPEED = 80.0  # px/s
MONSTER_SPRINT_APPROACH_SPEED = 145.0  # px/s during rare distant sprint-approach events
MONSTER_CHASE_SPEED = 170.0  # px/s
MONSTER_BERSERK_SPEED = 300  # px/s (+80% speed when enraged)

BATTERY_DRAIN_RATE = 0.9  # Percentage per second while flashlight is ON
BATTERY_RECHARGE_AMOUNT = 35.0  # Battery refill per picked-up battery item
STAMINA_DRAIN_RATE = 45.0  # Percentage per second while Control is held
STAMINA_RECHARGE_RATE = 12.0  # Percentage per second while Control is released

# Throw probabilities
THROW_STUN_CHANCE = 0.8  # 80% chance to stun the monster
THROW_BERSERK_CHANCE = 0.2  # 20% chance to enrage the monster

# Global color definitions (RGB)
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_DARK_RED = (140, 20, 20)
COLOR_BLOOD_RED = (180, 0, 0)
COLOR_SILBON_RED = (184, 2, 0)  # Hex #b80200 from jumpscare artwork
COLOR_GOLD = (230, 190, 40)
COLOR_GRAY = (120, 120, 130)
COLOR_DARK_BLUE = (12, 12, 22)


pygame.font.init()
FONTS = {
    "small": pygame.font.SysFont("arial", 13, bold=True),
    "hud": pygame.font.SysFont("arial", 12, bold=True),
    "medium": pygame.font.SysFont("arial", 16, bold=True),
    "large": pygame.font.SysFont("arial", 24, bold=True),
    "title": pygame.font.SysFont("georgia", 36, bold=True),
    "note_title": pygame.font.SysFont("georgia", 15, bold=True),
    "note_body": pygame.font.SysFont("georgia", 12),
    "dialogue": pygame.font.SysFont("arial", 13, bold=True),
    "room_banner": pygame.font.SysFont("georgia", 18),
    "map_title": pygame.font.SysFont("georgia", 15, bold=True),
    "map_room": pygame.font.SysFont("arial", 10, bold=True),
}

# Initialize audio system with 16 dedicated mixer channels
try:
    if pygame.mixer.get_init() is None:
        pygame.mixer.init()
    pygame.mixer.set_num_channels(16)
except Exception as e:
    print(f"Warning: could not initialize pygame.mixer ({e})")

# Sound dictionary
SOUNDS = {
    "whistle": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "whistle.mp3"),
    "breathing": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "breathing.wav"),
    "walk_sound": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "walk_sound.mp3"),
    "run_sound": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "run_sound.mp3"),
    "ambience1": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "ambient" / "ambience1.mp3"),
    "ambience2": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "ambient" / "ambience2.mp3"),
    "ambience3": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "ambient" / "ambience3.mp3"),
    "knock_door": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "knock_door.mp3"),
    "jumpscare1": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "jumpscare1.mp3"),
    "jumpscare2": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "jumpscare2.mp3"),
    "jumpscare3": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "screams.wav"),
    "minigame_lock_forced": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "minigames" / "lock_forced.mp3"),
    "minigame_normal_click": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "minigames" / "normal_click.wav"),
    "minigame_unlock_click": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "minigames" / "unlock_click.mp3"),
    "minigame_wood_break": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "minigames" / "wood_break.mp3"),
    "car_running": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "car_running.mp3"),
    "car_break_and_stop": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "car_break_and_stop.mp3"),
    "object_hit": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "object_hit.mp3"),
    "punch": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "punch.wav"),
    "drop_forest_key": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "forest_key_drop.mp3"),
    "drop_key": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "master_bedroom_key_drop.mp3"),
    "drop_lockpick": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "lock_pick_drop.mp3"),
    "drop_heavy": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "heavy_bar_drop.mp3"),
    "rain": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "title" / "rain.mp3"),
    "thunder_1": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "title" / "thunder_1.mp3"),
    "thunder_2": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "title" / "thunder_2.mp3"),
    "thunder_3": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "title" / "thunder_3.mp3"),
    "bone_snap_1": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "game_over_screen" / "bone_crack_1.mp3"),
    "bone_snap_2": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "game_over_screen" / "bone_crack_2.mp3"),
    "bone_snap_3": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "game_over_screen" / "bone_crack_3.mp3"),
    "bone_snap_4": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "sfx" / "game_over_screen" / "bone_crack_3.mp3"),
    "player_run": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "player_run.wav"),
    "hidden_breathing": pygame.mixer.Sound(BASE_DIR / "assets" / "sounds" / "hidden_breathing.wav"),
}
# Dedicated Audio Channels (Ultimate Fantasy architecture pattern)
AUDIO_CHANNELS = {
    "ambience": pygame.mixer.Channel(0) if pygame.mixer.get_init() else None,
    "silbon_whistle": pygame.mixer.Channel(1) if pygame.mixer.get_init() else None,
    "silbon_breath": pygame.mixer.Channel(2) if pygame.mixer.get_init() else None,
    "knock": pygame.mixer.Channel(3) if pygame.mixer.get_init() else None,
    "jumpscare1": pygame.mixer.Channel(4) if pygame.mixer.get_init() else None,
    "jumpscare2": pygame.mixer.Channel(5) if pygame.mixer.get_init() else None,
    "sfx": pygame.mixer.Channel(6) if pygame.mixer.get_init() else None,
    "silbon_footsteps": pygame.mixer.Channel(7) if pygame.mixer.get_init() else None,
    "minigame": pygame.mixer.Channel(8) if pygame.mixer.get_init() else None,
    "vehicle": pygame.mixer.Channel(9) if pygame.mixer.get_init() else None,
    "title_weather": pygame.mixer.Channel(10) if pygame.mixer.get_init() else None,
    "thunder": pygame.mixer.Channel(11) if pygame.mixer.get_init() else None,
    "bones": pygame.mixer.Channel(12) if pygame.mixer.get_init() else None,
    "player_run": pygame.mixer.Channel(13) if pygame.mixer.get_init() else None,
    "player_hidden_breath": pygame.mixer.Channel(14) if pygame.mixer.get_init() else None,
    "player_exhausted_breath": pygame.mixer.Channel(15) if pygame.mixer.get_init() else None,
}

def play_sound(name: str, loops: int = 0, volume: float = 1.0, channel_name: str = None):
    """Plays a sound clip with specified volume and optional dedicated channel."""
    sound = SOUNDS.get(name)
    if sound is None:
        return None
    sound.set_volume(volume)
    if channel_name and AUDIO_CHANNELS.get(channel_name):
        channel = AUDIO_CHANNELS[channel_name]
        channel.play(sound, loops=loops)
        return channel
    return sound.play(loops=loops)

def play_music(name: str, loops: int = -1, volume: float = 0.5, channel_name: str = "ambience"):
    """Plays background ambient music on loop."""
    return play_sound(name, loops=loops, volume=volume, channel_name=channel_name)

def stop_channel(channel_name: str):
    """Stops audio playback on the specified channel."""
    channel = AUDIO_CHANNELS.get(channel_name)
    if channel is not None:
        channel.stop()

def set_channel_volume(channel_name: str, volume: float, right_volume: float = None):
    """Updates the volume of a specific audio channel in real-time, supporting stereo panning."""
    channel = AUDIO_CHANNELS.get(channel_name)
    if channel is not None:
        if right_volume is not None:
            channel.set_volume(volume, right_volume)
        else:
            channel.set_volume(volume)

def stop_all_audio():
    """Stops playback on all active audio channels."""
    for channel in AUDIO_CHANNELS.values():
        if channel is not None:
            channel.stop()

# Texture dictionary
TEXTURES = {
    # Player sprites
    "player": pygame.image.load(
        BASE_DIR / "assets" / "graphics" / "characters" / "player" / "player.png"
    ),
    "player_flashlight": pygame.image.load(
        BASE_DIR / "assets" / "graphics" / "characters" / "player" / "player_flashlight.png"
    ),

    # Monster sprites (El Silbón)
    "monster_idle": pygame.image.load(BASE_DIR / "assets" / "graphics" / "characters" / "monster" / "monster_idle.png"),
    "monster_walk": pygame.image.load(BASE_DIR / "assets" / "graphics" / "characters" / "monster" / "monster_walk.png"),
    "monster_running": pygame.image.load(BASE_DIR / "assets" / "graphics" / "characters" / "monster" / "monster_running.png"),
    "monster_catching": pygame.image.load(BASE_DIR / "assets" / "graphics" / "characters" / "monster" / "monster_catching.png"),
    "monster_breathing": pygame.image.load(BASE_DIR / "assets" / "graphics" / "characters" / "monster" / "monster_breathing.png"),

    # Jumpscare textures
    "silbon_attack": pygame.image.load(BASE_DIR / "assets" / "graphics" / "jumpscare" / "silbon_attack.png"),
    "silbon_sad": pygame.image.load(BASE_DIR / "assets" / "graphics" / "jumpscare" / "silbon_sad.png"),
    "silbon_red": pygame.image.load(BASE_DIR / "assets" / "graphics" / "jumpscare" / "silbon_red.png"),

    # Intro road cutscene parallax layers, back to front
    "forest_parallax_bg": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "Paralax" / "parallax-demon-woods-bg.png"),
    "forest_parallax_far_trees": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "Paralax" / "parallax-demon-woods-far-trees.png"),
    "forest_parallax_mid_trees": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "Paralax" / "parallax-demon-woods-mid-trees.png"),
    "forest_parallax_close_trees": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "Paralax" / "parallax-demon-woods-close-trees.png"),
    "intro_road": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "Road" / "Road.png"),
    "intro_grass": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "Road" / "Grass.png"),
    "intro_plant_1": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "Plants" / "Plant1.png"),
    "intro_plant_2": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "Plants" / "Plant2.png"),
    "intro_plant_3": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "Plants" / "Plant3.png"),
    "intro_forest_bg": pygame.image.load(BASE_DIR / "assets" / "graphics" / "intro" / "forest.png"),

    # Content warning screen icons
    "warning_circle": pygame.image.load(BASE_DIR / "assets" / "graphics" / "warning" / "logo.png"),
    "warning_icon": pygame.image.load(BASE_DIR / "assets" / "graphics" / "warning" / "warning.png"),
    "warning_headphones": pygame.image.load(BASE_DIR / "assets" / "graphics" / "warning" / "headphones.png"),

    #TitleScreen
    "title_bg": pygame.image.load(BASE_DIR / "assets" / "graphics" / "title" / "titlescreen.png"),
}

# Animation frame rects, sliced once per texture and indexed 1-based by
# src.definitions.entity's animation specs via frame() below.
FRAMES = {
    "player": frames.generate_frames(TEXTURES["player"], 48, 48),
    "player_flashlight": frames.generate_frames(TEXTURES["player_flashlight"], 48, 48),

    "monster_idle": frames.generate_frames(TEXTURES["monster_idle"], 64, 64),
    "monster_walk": frames.generate_frames(TEXTURES["monster_walk"], 92, 92),
    "monster_running":frames.generate_frames(TEXTURES["monster_running"], 92, 92),
    "monster_catching": frames.generate_frames(TEXTURES["monster_catching"], 92, 92),
    "monster_breathing": frames.generate_frames(TEXTURES["monster_breathing"], 92, 92),
}


def frame(texture_id: str, one_based_index: int) -> pygame.Rect:
    return FRAMES[texture_id][one_based_index - 1]
