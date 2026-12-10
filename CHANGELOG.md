# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
### Unreleased

### Added
- **Interactive Two-Floor Cabin Blueprint Minimap (`src/states/game/MapState.py`, `src/states/game/PlayState.py`, `src/ui/HUD.py`, `settings.py`, `src/i18n.py`)**:
  - Bound `M` (`toggle_map`) to open an accessible blueprint map showing both Planta Baja / Ground Floor and Piso Superior / Upper Floor with arrow/WASD floor switching.
  - Uses fog-of-war discovery (`visited_rooms` + `???` for unexplored rooms), highlights Andreas's current room and proportional pulsing marker, reflects live locked/barred door states in red, reveals the secret passage only after discovery, displays `[M] Mapa` hint on the HUD, and adds `M` to the Controls modal (`StartState`, `PauseState`).
- **Dark Souls-Style Room Entry Banner (`src/ui/RoomBanner.py`, `src/ui/HUD.py`, `src/states/game/PlayState.py`, `src/i18n.py`)**:
  - Displays a bilingual centered room-name banner with a soft dark vignette and expanding antique-gold divider whenever entering a room (`0.65s` fade-in, `1.60s` hold, `0.85s` fade-out), pre-caching the strip surface on entry for 60 FPS performance.
- **El Silbón Distant Sprint-Approach Event (`src/states/entity/monster/MonsterSprintApproachState.py`, `src/systems/DirectorAI.py`, `src/systems/AudioManager.py`, `src/entities/Monster.py`)**:
  - When El Silbón remains calm and far (`>= 550px`) for an extended time (`>= 25s`), `DirectorAI` periodically rolls a rare chance (`22%` every `8s`, with a `45s` cooldown) to trigger `sprint_approach`, causing El Silbón to run (`145 px/s`) along a passable BFS route toward the player's room before knocking on arrival.
  - Extended `AudioManager` so El Silbón's running footsteps (`run_sound`) are audibly heard across nearby rooms up to `850px` with full 2D stereo doorway panning as he closes in.
- **Anti-Stall Escalation in Closet Breath-Control Minigame (`src/minigames/BreathControlMinigame.py`, `src/states/game/PlayState.py`)**:
  - Escalates difficulty exponentially over `180s` (3 minutes): narrows the safe zone (`61.6px` down to `20.0px`), increases ball velocity (`1.0x` to `1.90x`) and directional jukes, speeds up panic buildup, reduces recovery, and introduces passive suffocation creep past `165s` so stalling indefinitely past ~3 minutes is impossible (`hide_fatigue` persists across quick re-entries and decays outside hiding spots).
  - Adds progressive visual & audio feedback: shifts the safe zone bar from green to amber to crimson red (along with panel border tinting and fatigue shake) while exponentially raising hidden breathing volume (`0.25` up to `0.67`).
- **Objectives Notebook Word-Wrapping Fix (`src/states/game/ObjectiveState.py`)**:
  - Added automatic word-wrapping and vertical bounds clipping for both the active mission header and checklist items in ES/EN so long objective descriptions always fit cleanly inside the notebook panel.
- **Stamina Exhaustion Penalty (`src/entities/Player.py`, `src/entities/Monster.py`, `src/states/entity/monster/MonsterStalkingState.py`, `src/ui/HUD.py`, `src/states/game/PlayState.py`, `settings.py`)**:
  - Draining stamina to `0` triggers a `5.0s` exhaustion state (`Exhausted` / `Agotado` pulsing crimson HUD bar) that blocks sprinting, plays heavy panting audio on dedicated channel `15` (`player_exhausted_breath`), periodically emits noise alerts (`450px` radius) to El Silbón, and increases Andreas's sight (`+100px`) and proximity awareness (`145px`) radii while exhausted.
- **In-Game Pause Instructions Modal (`src/states/game/PauseState.py`, `src/i18n.py`)**:
  - Added an accessible "Controles e Instrucciones" option to the Pause Menu ('P' key), allowing players to review control bindings mid-game without having to quit to the main menu.
  - Displays the complete control modal (movement, flashlight, sprint, interactions, throwing, objectives, pause, fullscreen, exit) and dismisses on ENTER, ESC, interact, or P.
- **Discord Rich Presence Integration (`src/systems/DiscordManager.py`, `main.py`, `src/states/game/*`)**:
  - Added real-time Discord Rich Presence via `pypresence` using Client ID `1561900878196252766`.
  - Implemented a dedicated background daemon thread with rate-limiting, thread-safe payload syncing, and auto-reconnect fallback so the game never stutters, frame-drops, or crashes even if Discord is closed.
  - Dynamically broadcasts game states:
    - Main Menu: "En el menú principal", "Preparándose para entrar".
    - Prologue: "Prólogo: El Camino del Llano" / "Prólogo: Bosque Oscuro".
    - Cabin Exploration: Displays current room name ("Habitación: Sala Principal", "Habitación: Comedor", etc.) with elapsed survival time.
    - Contextual Activity: Reflects real-time events such as hiding in wardrobes ("Escondido en las sombras 🤫"), being chased by El Silbón ("¡El Silbón lo está persiguiendo! 😱"), or solving puzzle mechanisms ("Descifrando mecanismo 🔐").
    - Game Over & Victory: Broadcasts death to El Silbón or successful dawn escape.
- **2D Spatial Stereo Audio Panning (`src/systems/AudioManager.py`, `src/world/House.py`, `src/states/game/PlayState.py`, `settings.py`)**:
  - Implemented continuous 2D horizontal stereo panning using Pygame's native `Channel.set_volume(left, right)`.
  - Panning is calculated dynamically relative to the player's vertical axis (dx = source_x - player_x):
    - When centered ($\Delta x = 0$), both audio channels deliver balanced audio (center gain 0.80).
    - As the sound moves left or right, the volume rises smoothly in the respective ear (up to $1.0$) while attenuating the opposite ear down to a faint $6\%$ acoustic shadow threshold at ±260 px.
    - Sources far to the left or right play almost exclusively on that ear, providing immersive directional hearing on headphones and stereo speakers.
  - Physically accurate acoustic origin tracking:
    - Same room: tracks El Silbón's exact coordinates.
    - Across different rooms: Dijkstra pathfinding determines the doorway through which acoustic energy propagates into the player's room.
    - Door listening: routes breathing cues directly to the targeted door frame.
  - Applied in real-time with smooth transition lerping across El Silbón's whistle (`silbon_whistle`), footsteps (`silbon_footsteps`), and heavy breathing (`silbon_breath`).
- **Title Screen Atmospheric Twitching & Jitter Effect (`src/ui/TitleWhistlerEffect.py`, `src/states/game/StartState.py`, `settings.py`)**:
  - Implemented dynamic FNaF-style jitter animation for El Silbón on the main menu, shifting across 8 directional offset frames (`Sprite-0005`..`Sprite-0008`, `up`, `down`, `left`, `right`, and idle base frames).
  - Features two distinct behavioral states: an eerie, subtle ambient twitch in the shadows during IDLE mode, and intense, violent twitching during lightning strikes and thunderclaps.
  - All animation frames are pre-loaded, smoothed, and scaled $2\times$ during initial boot to ensure zero runtime transformation allocations and maintain a locked 60 FPS.
  - Finely tuned darkness alpha overlay (value of 230) for a tense, atmospheric aesthetic that leaves El Silbón's glowing eyes and silhouette menacingly visible.
- **Dynamic Catch & Reach Hitbox (`src/entities/Monster.py`, `src/states/game/PlayState.py`)**:
  - Added `Monster.get_catch_rect()`, dynamically inflating El Silbón's grab range by `(20, 20)` during aggressive states (`chase` and `berserk`) and `(8, 8)` during normal pursuit to reflect his long arms and 92×92 sprite presence.
  - Added line-of-sight raycasting (`clipline`) against room obstacles in `PlayState` to guarantee that inflated grabs never penetrate through solid walls or closed partitions.

### Changed
### Changed
- **Hidden Closet Breathing Volume Rebalance (`settings.py`, `src/states/entity/player/PlayerHidingState.py`)**:
  - Calibrated `PLAYER_HIDDEN_BREATH_VOLUME` from `1.0` down to `0.35` on channel `player_hidden_breath`.
  - Guarantees that Andreas's panicked breathing while hiding in wardrobes remains audible and atmospheric without overpowering or masking El Silbón's spatial footsteps, ambient rain, or directional whistling outside the closet.
- **Top-Down Feet-Based Collision Box (`src/entities/Monster.py`)**:
  - Calibrated `Monster.get_collision_rect()` to `(rx + 2, ry + 20, width - 4, height - 20)`, aligning physical collision strictly to the entity's feet footprint. This prevents El Silbón from snagging his shoulders/torso on furniture edges, beds, safe corners, or doorways.
- **Continuous Flashlight Directional Tweening (`src/entities/Player.py`, `src/systems/LightingSystem.py`)**:
  - Replaced discrete, 90-degree snap rotations of the flashlight beam with smooth angular tweening when Andreas turns, enhancing visual immersion and control responsiveness.
- **Centralized Internationalization Architecture (`src/i18n.py`, `src/states/game/IntroRoadState.py`, `src/ui/HUD.py`, `src/states/game/NoteState.py`)**:
  - Consolidated language management across intro states, NoteState, and HUD directly into the dictionary-based `TEXT_DEFINITIONS` system, eliminating ad-hoc boolean language variables and ensuring synchronized bilingual switching (English / Spanish).
- **Code Cleanliness & Documentation Audit (`src/world/House.py`, `src/world/Room.py`, `src/states/game/PlayState.py`, `settings.py`)**:
  - Removed obsolete comments, dead imports, and disjointed numerical list comments from prior development iterations, bringing clean consistency across core world and state systems.

- **Door Planks Relocation & Progression Rework (`assets/tilemaps/DiningRoom.json`, `assets/tilemaps/LivingRoom.json`, `src/definitions/rooms.py`, `src/i18n.py`)**:
  - Relocated barricaded door planks from the Dining Room to the Living Room side, aligning with the player's natural cabin exploration progression:
    - Approaching the door from the Dining Room displays "La puerta está tapiada con tablones desde el otro lado" / "The door is barred with planks from the other side".
    - Updated floor note in Dining Room (`note_dining_room`) to advise that the planks are secured from the living room side and require a crowbar to pry off once the player loops around.
    - Updated objective journal text (`obj_crowbar`) accordingly.
    - Planks are now pried off with the crowbar in the Living Room, unlocking the shortcut corridor back to the dining room.

### Fixed
- **Inter-Room Spatial Audio Discontinuity & Whistle Paradox (`src/world/House.py`, `src/states/game/PlayState.py`, `src/systems/AudioManager.py`)**:
  - Resolved an issue where El Silbón's whistle volume jumped abruptly or fluctuated erratically when moving between rooms due to distance calculations subtracting unaligned local screen coordinates across separate tilemap boundaries:
    - Added `House.get_real_distance()` using Dijkstra shortest-path search through the cabin's interconnecting door topology to compute true, continuous acoustic walking distances (in pixels) across all rooms.
    - Added smooth volume lerp (`current_whistle_vol += (target - current_whistle_vol) * min(1.0, dt * 5.0)`) in `AudioManager.update()` to eliminate harsh volume cliffs when El Silbón changes rooms.
    - Preserved and stabilized the folklore paradox: distant monster sounds loud (up to 0.85-1.0 across the house), becoming a terrifying faint whisper (down to 0.08) as he closes in on the player's room.
- **Safe Corner & Furniture Pathfinding Stalling (`src/systems/Pathfinding.py`, `src/states/entity/monster/MonsterChaseState.py`)**:
  - Resolved an issue in `MasterBedroom` where El Silbón would freeze running upward in place next to the player near the safe/desk obstacle:
    - `Pathfinding.find_path()` now pops the initial start waypoint if the monster is already within 10px of it (`while waypoints and math.hypot(...) < 10.0: waypoints.pop(0)`), preventing entities from cycling in place.
    - Added a repath cooldown timer (`self.repath_timer = 0.4s`) in `MonsterChaseState` to eliminate per-frame A* oscillation when corners are rounded, smoothly defaulting to direct pursuit (`move_towards`) when the path is exhausted or the target is in direct reach.
    - Validated through automated headless simulation across all 56 valid player standing positions around the safe and desk (56/56 catches, 0 stuck).

## [1.1.1]

### Added
- **Visual cue and ambientation for StartState and GameOverState**
- **Confirmation State to avoid closing the game on accident**
- **Credits**: Credit.txt and a display in the title screen of the credits for all the free assets used throughout the game

### Changed
- **Constants, collisions**

## [1.1.0] - 2026-09-18

### Added
- **Alien: Isolation Acoustic Door Stalking & Knocking (`src/states/entity/monster/MonsterInvestigateState.py`, `MonsterKnockingState.py`, `Monster.py`, `src/minigames/BaseMinigame.py`)**:
  - When a player triggers an acoustic disturbance in another room (e.g. failing the Lockpick minigame, buzzer alert on Keypad, or circuit short in Fuse Box), El Silbón does not drop the alert. Instead, he stalks to the exterior entrance door of the player's room and bangs loudly on the door (`MonsterKnockingState`).
  - Extended door knocking duration to 3.0–4.0 seconds, creating a heart-pounding window of pure panic for Andreas to scramble into a wardrobe or under a table before the door swings open and El Silbón enters to search.
  - Global acoustic alert threshold (`radius >= 1000.0` in `Monster.hear_noise`) allowing minigame penalties to reach the monster across cabin rooms regardless of local coordinate spaces.
- **Data-Oriented Item Drop Sound Effects (`settings.py`, `src/definitions/items.py`, `src/definitions/interactions.py`, `src/states/game/PlayState.py`)**:
  - Replaced the placeholder door-knocking sound effect previously reused during item drops with authentic, dedicated audio assets for each item archetype:
    - Forest Exit Key (`key`): `forest_key_drop.mp3` (`drop_forest_key`).
    - Master Bedroom Key (`old_key`) and Fuse Box Key (`fuse_key`): `master_bedroom_key_drop.mp3` (`drop_key`).
    - Lockpick (`lockpick`): `lock_pick_drop.mp3` (`drop_lockpick`).
    - Heavy Crowbar (`crowbar`): `heavy_bar_drop.mp3` (`drop_heavy`).
    - Throwable stones (`throwable`): `object_hit.mp3` (`object_hit`).
  - Implemented via data-oriented mapping `ITEM_DROP_SOUNDS` and accessor `get_item_drop_sound()`. Triggered consistently when dropping items intentionally via the `G` key as well as automatically during single-slot Granny item swaps.
  - Confirmed and preserved inventory stealth: dropping items does not emit acoustic alerts to El Silbón.

### Fixed
- **Title Menu & Ambient Audio Resumption After Death (`src/states/game/GameOverState.py`, `VictoryState.py`, `StartState.py`, `src/systems/AudioManager.py`)**:
  - Fixed an issue where dying to El Silbón and returning to the title screen left the game in silence due to Gale's `StateStack.pop()` not invoking `enter()` on the root `StartState`. Explicitly invoked `StartState.enter()` upon popping back to the menu, ensured `VictoryState` does the same, and added a fallback in `StartState.update` to guarantee menu music loops continuously.
  - Enhanced `AudioManager.update()` to automatically restart ambient cabin background tracks (`ambience1`) whenever the dedicated ambience channel goes silent during active exploration in `PlayState`.
- **Prologue Blackout Cinematic Auto-Transition (`src/states/game/IntroForestState.py`)**:
  - Fixed an issue where the cinematic intro forest sequence would hang indefinitely on the black transition screen after Andreas was attacked unless an input was pressed. Added an automatic 4-second timed transition into the cabin gameplay, giving players ample time to read the narrative text before waking up in the living room.
- **Cross-Room In-Flight Projectile Culling (`src/definitions/interactions.py`, `src/states/game/PlayState.py`)**:
  - Resolved a bug where stones or tools thrown in long corridors (like `LowerHallway`) retained their world coordinates and flew through doors into adjoining rooms upon room transitions (`play_state.projectiles.clear()` in `handle_door_interaction` and room transition detection in `PlayState.update`).
- **Seamless ESC Exit Handling (`src/states/game/PlayState.py`)**:
  - When a real-time puzzle minigame is active, pressing `ESC` cancels and closes the minigame (`BaseMinigame.close()`), returning movement control to Andreas.
  - When exploring the cabin outside minigames, pressing `ESC` cleanly posts a `pygame.QUIT` event, allowing the player to exit the game at any moment.

### Documentation
- **Comprehensive Bilingual Documentation (`README.md`)**:
  - Rebuilt `README.md` into a complete bilingual guide (English and Spanish) featuring top quick-jump navigation badges, full story synopsis, updated mechanics (whistle paradox, volumetric light, single-slot Granny inventory, 5 minigames, Director AI), controls reference, and software architecture.

## [1.0.0] - 2026-09-18

### Added
- **Content Warning Boot Sequence (`src/states/game/WarningIntro.py`, `src/TheWhistle.py`, `settings.py`, `assets/graphics/warning/*`)**:
  - The game now boots into a new `WarningIntro` state instead of straight into `StartState`, handing off to the title screen once it finishes.
  - Plays three beats in sequence -- a "use headphones" notice, a flashing-lights/loud-noises/jumpscare content notice, and a "WhiteCircle presents..." studio card -- each icon and its caption fading in, holding, and fading out together (`Timer.tween`).
  - Pressing Enter/Space/E at any point cancels the current fade and jumps straight to the next beat (or into `StartState`).
- **Capture Sequence Walks to the Player (`src/states/entity/monster/MonsterCatchingState.py`)**:
  - El Silbón now routes with A* straight to the player's actual position instead of to a fixed point near the hiding spot's furniture.
  - The reveal triggers by real proximity (`CATCH_DISTANCE`, center to center), and the monster turns to face the player (`_face`) right before it plays, ensuring directional `catching-*` animations point the right way.
  - Added `APPROACH_TIMEOUT` so the reveal plays regardless if the walk over to the hiding spot cannot be completed, preventing softlocks.
- **New `breathing` State (`src/states/entity/monster/MonsterBreathing.py`, `src/entities/Monster.py`, `src/states/entity/monster/MonsterPatrolState.py`)**:
  - Added `MonsterBreathingState`: stops completely, plays its directional breathing animation, and repeats the breathing sound every `BREATH_SOUND_INTERVAL` -- escalating to `chase` if the player becomes detectable, otherwise returning to `patrol` once its 2-3s timer runs out.
  - `MonsterPatrolState` rolls a `BREATHING_CHANCE` (20%) each time it reaches a patrol waypoint to pause and breathe instead of immediately continuing to the next one.
- **Cabin Room Expansions & Architectural Topology (`assets/tilemaps/*.json`, `src/definitions/rooms.py`)**:
  - **Secret Passage (`SecretPassage.json`)**: Inverted L-shaped vertical corridor connecting Master Bedroom to Storage Room, furnished with cobwebs and survivor lore note (`note_secret_passage`).
  - **Abandoned Bathroom (`Bathroom.json`)**: 32x18 centered sanitary chamber connected to Lower Hallway with black void padding, calibrated collision barriers, battery pickup, and survivor note (`note_bathroom`).
  - **Private Study Room (`StudyRoom.json`)**: Private study with dark wood tiling, survivor note (`note_study`), battery, and connections to Lower Hallway and service corridor.
  - **Service Hallway (`BathroomHallway.json`)**: Connecting corridor bridging south exit of Bathroom to south exit of Study Room.
  - **Director AI Patrol Waypoints (`src/definitions/rooms.py`)**: Registered `bathroom`, `study_room`, `secret_passage`, and `bathroom_hallway` into `TILED_ROOMS` with dedicated waypoints.
- **Security Keypad Minigame & Recursive Shortcut Network (`src/minigames/KeypadMinigame.py`, `src/minigames/MinigameFactory.py`, `src/definitions/interactions.py`, `src/world/Door.py`, `src/world/TiledLevelLoader.py`, `src/i18n.py`)**:
  - **4-Digit Combination Lock Puzzle (`KeypadMinigame.py`)**: Electronic keypad puzzle with LCD screen displaying real-time digit inputs, illuminated buttons (0-9, CLEAR, ENTER), tactile input beeps, buzzer alert alerting monster on error, and success chimes.
  - **Recursive Room Network Unlock (`unlock_secret_passage_network`)**: Completing combination on either door (`Master Bedroom` or `Storage Room`) recursively unlocks all interconnecting doors across `master_bedroom`, `secret_passage`, and `storage_room`.
  - **Decoupled Door Metadata (`Door.py`, `TiledLevelLoader.py`)**: Added support for Tiled custom properties `lock_type`, `passcode`, and `unlocked` onto `Door` objects.
- **Hardware-Accelerated Fullscreen & Aspect-Ratio Scaling (`src/TheWhistle.py`, `settings.py`, `src/states/game/StartState.py`, `src/i18n.py`)**:
  - **SDL2 Hardware Scaling & Native Maximize (`pygame.SCALED | pygame.RESIZABLE`)**: Initialized display with combined hardware scaling and resizable window flags, enabling OS maximize while maintaining letterboxing across any monitor aspect ratio.
  - **Fullscreen Toggle Shortcuts (`F11` and `Alt+Enter`)**: Bound universal toggle keys to `toggle_fullscreen` in `settings.py` and handled globally in `TheWhistle.on_input`.
- **Authentic Pixel Art Sprites for Dropped & Floor Items (`src/definitions/items.py`, `assets/graphics/environment/spritesheet.png`)**:
  - Pixel art sprites mapped from environment spritesheet for Master Bedroom Key (`old_key`), Forest Exit Key (`key`), and Lockpick (`lockpick`).
- **Standalone Windows Executable Packaging**:
  - Embedded multi-resolution icon (`assets/graphics/icon.ico`) and `settings.py` frozen path detection (`sys.frozen`, `sys._MEIPASS`) for pre-compiled Windows executable releases in `dist/The-Whistle/`.

### Fixed
- **Monster Animation Naming & State Desync (`src/entities/Monster.py`, `src/definitions/entity.py`, `settings.py`, FSM states)**:
  - Fixed directional idle animations (`idle-up`/`idle-down`/`idle-left`/`idle-right`); fixed directional `catching-*` animations missing `loops: 1`; fixed `PlayState` capture name check with `.startswith("catching")`; fixed duplicate `breathing-*` texture typo.
- **A\* Navigation Reliability Audit (`src/systems/Pathfinding.py`, `src/entities/Monster.py`, `MonsterMovingToDoorState.py`, `MonsterKnockingState.py`, `DirectorAI.py`)**:
  - Unreachable-goal waypoints snap to nearest standable cell; stuck-in-obstacle recovery ignores collision until cleared; unified room-entry landing snaps arrival points to standable cells; noise-thrash guard ignores footsteps while holding a real lead; Director AI stands down while player is hidden.
- **Reciprocal Door Lock Synchronization (`MasterBedroom.json`, `House.py`, `interactions.py`)**:
  - Fixed locked door bypass exploit where entering Master Bedroom via secret passage allowed exiting into hallway without `old_key`.
- **Hiding Spot Layer Migration**:
  - Migrated tables and wardrobes incorrectly authored in `Collisions` over to `Interactables` across `UpperHallway.json`, `LowerHallway.json`, `Bathroom.json`, and `StudyRoom.json`.

## [0.5.0] - 2026-09-16

### Added
- **Director AI System (`src/systems/DirectorAI.py`, `src/entities/Monster.py`, `src/states/entity/monster/MonsterPatrolState.py`, `src/states/game/PlayState.py`)**:
  - Added a `DirectorAI` layer, ticked once per frame in `PlayState.update()`, inspired by *Alien: Isolation*. Evaluates pacing, player safety, and tension, feeding organic perceptual cues to El Silbón without giving away exact coordinates.
  - Biases monster room changes via `Monster.director_room_hint` when tension builds up while player is exploring quiet rooms.
- **Integrated A\* Pathfinding for El Silbón (`src/systems/Pathfinding.py`, `MonsterChaseState`, `MonsterStalkingState`, `MonsterInvestigateState`)**:
  - Monster navigates cabin rooms using grid-based A* routing around solid furniture, locked doors, and collision barriers.
  - Route safety margins derived dynamically from monster collision box (`Monster.get_route_widths()`).
  - Line-of-sight vision cone: 120-degree cone with 64px omnidirectional close-proximity awareness.
- **Granny-Style Single-Slot Inventory & In-World Dropping (`src/entities/Player.py`, `src/commands.py`, `src/definitions/interactions.py`, `src/ui/HUD.py`)**:
  - Restricted player hand capacity to 1 active physical item at a time.
  - Spatial dropping (`G` key / `DROP` command): drops held item as an interactive `GameObject` at `(player.x, player.y)` into the active room.
  - Automatic item swap (`_collect_with_granny_swap`): picking up an item while holding another immediately drops previous item.
  - Persistent in-world items: dropped items remain in their room across transitions.
- **Intro Road & Forest Arrival Cinematic Cutscenes (`src/states/game/IntroRoadState.py`, `IntroForestState.py`, `settings.py`, assets)**:
  - Multi-layer parallax highway backdrop, authored road/grass textures, timer-driven roadside underbrush, vehicle breakdown, and dialogue subtitles.
  - Seamless transition to forest arrival cutscene where El Silbón ambushes Andreas, knocking him unconscious and transitioning into the cabin.
- **Smooth Volumetric Flashlight Diffusion (`src/systems/LightingSystem.py`)**:
  - Upgraded directional flashlight cone from 5 stepped layers to 10 tightly-spaced layers with smooth alpha progression (35 -> 255), eliminating radial banding.
  - Per-direction origin offsets and inner exclusion radius preventing head-clipping when facing up.
  - Single faint circular personal glow (`player_ambient_radius = 18`, `player_ambient_alpha = 70`).
- **Dynamic Multi-Stage Objectives Notebook (`src/states/game/ObjectiveState.py`, `src/i18n.py`)**:
  - Replaced static checklist with immersive stage-based narrative progression (`obj_explore` -> `obj_kitchen_lockpick` -> `obj_dining_cabinet` -> `obj_crowbar` -> `obj_fuse_power` -> `obj_master_safe` -> `obj_escape_forest`).
- **Survivor Parchment Notes Environmental Storytelling (`assets/tilemaps/*.json`, `src/i18n.py`)**:
  - Authored interactive parchment survivor notes from José Gregorio across cabin rooms, replacing human NPC dialogues.
- **Dynamic Door Rendering & Sequential Escape Security Sequence (`src/world/Door.py`, `interactions.py`)**:
  - Dynamic door overlays (padlocks, security chains, open doors) based on puzzle state.
  - Two-phase escape sequence: electronic sensor must be deactivated via fuse box before Forest Key can unlock the physical chains.
- **Door Barricades Progression & Planks (`DiningRoom.json`, `LowerHallway.json`, `TiledLevelLoader.py`)**:
  - Barricaded doors with configurable wooden planks (2 on Dining Room, 3 on Lower Hallway) pryable using crowbar.

### Changed
- **Horror Atmosphere & Pacing Balancing (`LightingSystem.py`, `AudioManager.py`, `DirectorAI.py`, `settings.py`)**:
  - Removed glowing eye points (`MONSTER_EYE_LIGHT_RADIUS = 0`) to cloak El Silbón in pure silhouette.
  - Deepened ambient darkness alpha to 252.0 for intense reliance on the flashlight.
  - Shortened repeat whistle cooldown to 2.0-6.0s with higher baseline audibility.
  - Tuned footsteps audibility radius through cabin floors to 500px.

## [0.4.0] - 2026-09-14

### Added
- **Command Pattern Architecture (`src/commands.py`)**:
  - Decoupled keyboard input handling from entity action execution for player and monster movements, interactions, throwing, and inventory.
- **Entity Finite State Machines (`src/states/entity/`)**:
  - Player FSM: `PlayerIdleState`, `PlayerWalkState`, `PlayerHidingState`.
  - Monster FSM: `MonsterPatrolState`, `MonsterMovingToDoorState`, `MonsterKnockingState`, `MonsterChaseState`, `MonsterInvestigateState`, `MonsterBerserkState`, `MonsterStunnedState`.
- **Real-Time Active Minigames System (`src/minigames/`)**:
  - `BaseMinigame`: Abstract overlay architecture running in real time over `PlayState` while preserving monster stalking, footsteps, and lighting.
  - `LockpickMinigame`: Tension and sweet-spot angle lockpicking for dining room vintage cabinet (yields `old_key`).
  - `SafeMinigame`: Rotary acoustic combination safe dial in master bedroom (yields `key`).
  - `CrowbarMinigame`: Button-mashing tug-of-war to pry wooden planks off barred doors.
  - `FuseBoxMinigame`: Electrical wire patching in First Room restoring cabin electricity.
  - `MinigameFactory`: Centralized polymorphic factory for puzzle instantiation.
- **Interactions Strategy & Dispatcher Pattern (`src/definitions/interactions.py`)**:
  - Centralized item interaction handlers in `ITEM_INTERACTIONS` and prompt formatters in `ITEM_PROMPTS`, eliminating monolithic conditionals in `PlayState`.
- **Standalone A\* Grid Pathfinding Module (`src/systems/Pathfinding.py`)**:
  - 16px grid walkability generator and turn simplifier routing around obstacles and entity safety margins.
- **Data-Driven Cabin Layouts & Entity Definitions (`src/definitions/`)**:
  - Centralized room layouts (`rooms.py`), item archetypes (`items.py`), and animation specifications (`entity.py`).
- **Player Sprint & Footstep Cadence (`Player.py`, `commands.py`)**:
  - Sprinting with `Shift` (135 px/s sprint vs 80 px/s walk) with physical step cadence tracking alerting El Silbón dynamically.
- **Tactical Throwables Physics & Distraction (`GameObject.py`, `PlayState.py`)**:
  - Projectiles collide against room obstacles, trigger impact audio, and lure El Silbón (75% stun / 25% berserk).

### Fixed
- **Minigame Completion `AttributeError` in `PlayState.update()`**:
  - Cached active minigame locally during update loop to safely evaluate completion and execute cleanup.
- **Modal Movement Resumption Glitch**:
  - Implemented `Player.clear_movement()` and `Player.sync_movement_keys()` on modal close (`NoteState`, `PauseState`, `ObjectiveState`).
- **Player Diagonal Walk Direction Desync**:
  - Updated movement direction animation continuously during active locomotion.

## [0.3.0] - 2026-09-12

### Added
- **8-Room House Expansion & Continuous 360° Loop Layout**:
  - Added `DiningRoom.json` ($512 \times 288$ px) featuring a central dining table hiding spot, locked vintage china cabinet, and doorways connecting Kitchen and Living Room.
  - Added `MasterBedroom.json` ($512 \times 288$ px) on the upper floor with a master bed, double wardrobe hiding spot, desk, and the Master Safe.
  - Added unboltable door mechanic (`Door.is_bolted`, `Door.unbolt()`). The shortcut door between `DiningRoom` and `LivingRoom` starts bolted from the living room side; once reached and unbolted, it completes a continuous ground floor loop (`LowerHallway` <-> `Kitchen` <-> `DiningRoom` <-> `LivingRoom` <-> `LowerHallway`) so the player is never trapped in dead ends by El Silbón.
  - Integrated and registered all 8 cabin rooms in `House.py` with bidirectional door transitions.

- **Player Multi-Slot Inventory System & HUD Hotbar**:
  - Implemented multi-slot inventory (`player.inventory: List[str]`, capacity up to 5 items) in `Player.py` preventing acquired tools and keys from being discarded or overwritten on pickup.
  - Added hotkeys `1` to `5` for direct inventory slot selection and `C` to cycle active items sequentially in `settings.py`.
  - Upgraded HUD in `HUD.py` with top-right inventory badges displaying slot numbers and item names (`[1: Palanca] > 2: Ganzúa < [3: Llave Antigua]`), highlighting the active equipped item in bright gold.
  - Battery items recharge flashlight immediately upon pickup without occupying inventory space.

- **Interactive Story NPC Progression & Puzzle Dependency Flow**:
  - Enhanced `NPC.py` with story-driven item giving and dynamic contextual dialogues (`interact_with_player()`).
  - Elena delivers the Lockpick (`lockpick`) on first interaction, and provides narrative hints guiding the player through the house based on their current inventory.
  - Established complete non-linear puzzle chain:
    - Elena delivers Lockpick in Kitchen/Upper Hallway.
    - Lockpick unlocks vintage cabinet in Dining Room -> Yields Old Key.
    - Old Key unlocks Master Bedroom door upstairs.
    - Master Safe yields Forest Exit Key.
    - Crowbar in Storage Room unbars Living Room entrance.
    - Unbolting Living Room door opens shortcut to Dining Room.
    - Forest Exit Key unlocks final exit into the woods.
  - Decoupled NPC instantiation in `House.py` so the Tiled JSON `Npcs` layer serves as the single source of truth for survivor placement.

- **Audio Revision & Sound Assets**:
  - Added provisional assets for walking, running, heavy breathing, and jump scares (`breathing.wav`, `run_sound.mp3`, `walk_sound.mp3`, `sfx/screams.wav`).
  - Implemented folklore-accurate inverse volume modulation for El Silbón's whistling in `AudioManager.py` (distant sound = extremely near; clear loud sound = far away).
  - Adjusted whistle cooldown timer range to `(4.0, 15.0)` seconds for atmospheric pacing.

### Changed
- **Door Traversal AI for El Silbón**:
  - Updated valid door filtering in `Monster.py` so El Silbón respects bolted doors (`is_bolted`) until they are unlocked by Andreas.
- **Relocated Tools & Key Placement**:
  - Moved the crowbar to `StorageRoom.json` tool shelf.
  - Removed loose key from `LivingRoom.json` floor, relocating it inside the `MasterBedroom.json` safe.

### Fixed
- **Duplicate NPC Initialization**:
  - Removed hardcoded fallback for `kitchen.npc` in `House.py`, allowing level designers full control of NPC placement directly through Tiled JSON object layers without code duplication.

## [0.2.0] - 2026-09-12

### Added
- **Tiled JSON Map Integration & Level Loader (`TiledLevelLoader.py`)**:
  - Implemented dynamic Tiled JSON level loader parsing tile layers (`Floors`, `Walls`, `Decors`) and object groups (`Collisions`, `interest_points`, `Interactables`, `Npcs`).
  - Added `TilesetManager` singleton slicing and caching 16x16 tiles from `assets/graphics/environment/spritesheet.png`.
  - Added support for arbitrary map sizes (e.g. 1024x288 px) with dynamic background surface allocation.
  - Added extraction of custom Tiled object properties: `is_stairs`, `is_exit_door`, `required_key`, and hiding spot types (`wardrobe`, `table`).

- **Ground Floor Expansion & Tiled Level Maps**:
  - Generated and integrated 4 new Tiled JSON levels matching `spritesheet.tsx`:
    - `LowerHallway.json`: Long 1024px ground floor corridor (64x18 tiles) with 4 interconnected doorways, stairs up to the second floor, 4 hiding spots, throwable objects, and distributed Silbón patrol waypoints.
    - `Kitchen.json`: Abandoned kitchen with counters, dining table hiding spot, crowbar, throwable item, and Elena survivor NPC.
    - `LivingRoom.json`: Main living room with red carpet, sofa, wardrobe hiding spot, master escape key, and locked forest exit door.
    - `StorageRoom.json`: Dark storage room with crates/shelves, spare flashlight battery recharge, throwable brick, and wardrobe hiding spot.
  - Linked all levels with upper floor maps (`FirstRoom.json` and `UpperHallway.json`) to create a complete 6-room interconnected cabin.

- **Smooth Camera Tracking System**:
  - Implemented automatic camera tracking in `PlayState` that smoothly centers on Andreas and clamps to room boundaries.
  - Added seamless horizontal panning across rooms wider than 512px (panning $x=0 \rightarrow 512$ in `LowerHallway`).
  - Updated render pipelines in `Room`, `Player`, `Monster`, `Door`, `HidingSpot`, `GameObject`, `NPC`, and `ThrowableProjectile` to support `camera_offset`.
  - Adapted `LightingSystem` to render darkness masks, flashlight beam polygons, player halos, and El Silbón glowing eyes in screen space while tracking world positions.
  - Maintained screen-space positioning for HUD, prompts, and inner dialogue monologues.

- **Door Listening Mechanic & Ambient Ducking**:
  - Added proximity door listening: approaching a door (< 50 px) while El Silbón is near the other side (< 180 px) plays heavy breathing sound effects (`silbon_breath`).
  - Added dynamic ambient ducking: background audio ducks from 0.45 down to ~0.12–0.15 for acoustic clarity.
  - Added contextual danger warning prompt: *"Presiona E para abrir (¡Se escucha respiración pesada al otro lado!)"* / *"Press E to open (Heavy breathing heard on the other side!)"*.

- **Multi-Floor Stair Navigation**:
  - Added functional stairs connecting `UpperHallway` and `LowerHallway` with contextual prompt *"Presiona E para usar las escaleras"* / *"Press E to use the stairs"*.

### Changed
- **Silbón AI Aggressiveness & Reaction Rebalance**:
  - Tuned AI parameters in `src/entities/Monster.py`:
    - Reduced `room_change_cooldown` intervals to `(2.0, 4.0)`s and `(5.0, 8.0)`s for more frequent, urgent room transitions.
    - Sharpened flashlight suspicion reaction threshold from `0.9`s down to `0.3`s, triggering chases much faster when illuminated.
    - Shortened `SilbonKnockingState` banging duration to `(2.0, 3.0)`s to maintain pressure on the player.
    - Tightened door arrival detection threshold from `24`px to `16`px for crisper room transitions.
- **Flashlight Battery Rebalance**:
  - Reduced `BATTERY_DRAIN_RATE` from `2.5` to `0.3` %/s in `settings.py`, improving exploration flow across larger multi-room layouts.
- **Tiled Map Adjustments**:
  - Refined level layouts, object placement, and collision definitions across `Kitchen.json`, `LowerHallway.json`, `StorageRoom.json`, and `UpperHallway.json`.
- **Silbón AI Physical Door Transit (`SilbonMovingToDoorState`)**:
  - Replaced instant monster teleportation between rooms with physical pathfinding to the doorway before transitioning.
  - Added immediate chase interruption: El Silbón cancels door transit and charges into `SilbonChaseState` if Andreas is spotted unhidden while the monster approaches an exit.
  - Added safe door fallback (`random.choice(valid_doors)`) to prevent monster freezing when traversing disconnected rooms.

### Fixed
- **Thought & NPC Dialogue Darkness Occlusion**:
  - Fixed bug where character thoughts (`player.current_thought`) and NPC dialogues rendered underneath `LightingSystem`'s darkness mask, making them unreadable.
  - Moved thought and dialogue rendering to the screen-space HUD overlay (`HUD.render()`), rendering on top of ambient darkness.
  - Added automatic multi-line word wrapping with semi-transparent dark backdrops (`(0, 0, 0, 210)`) and dynamic vertical positioning avoiding interaction prompt overlap.
  - Ensured thoughts and monologue text remain readable while Andreas is hiding in wardrobes or under tables (`is_hidden = True`).
- **Silbón "Zombie State" & Knocking Vulnerability**:
  - Removed `SilbonKnockingState` from safe states in `PlayState`, ensuring El Silbón remains lethal if touched in the same room.
  - Shortened door knocking timer from 10.0s to 5.0s and added instant cancellation into `chase` if Andreas enters or approaches within 140 px.
- **Pygame Subsurface Locking Glitch**:
  - Resolved `Surface was not closed` error across tile rendering by appending `.copy()` to sliced tile surfaces and bottom wall strips.
- **Perimeter Wall Double Scaling**:
  - Fixed `Room` tile size assignment by adding `tile_size` parameter to `Room.__init__`, correctly differentiating 16px Tiled maps from 32px procedural maps.

## [0.1.0] - 2026-09-11

### Added
- **Artwork Jumpscare System**:
  - Replaced primitive geometric jumpscare in `GameOverState` with animated alternation between `silbon_attack`, `silbon_red` (pure `#b80200`), and subliminal flashes of `silbon_sad`.
  - Added generated pure red texture (`silbon_red.png`) cushioning transitions and making `silbon_sad` appear as a rare, eerie micro-glimpse.
  - Added `COLOR_SILBON_RED = (184, 2, 0)` to `settings.py` and implemented margin-padded screen shake to eliminate visual seams.

- **Core Architecture & State Stack**:
  - Implementation of Gale `Game` and `StateStack` managing layered game states: `StartState`, `PlayState`, `PauseState`, `ObjectiveState`, `GameOverState`, and `VictoryState`.
  - Resolution handling with virtual 16:9 canvas (512x288) scaled uniformly (1280x720).
  - Clean global configuration in `settings.py` with 16 mixer audio channels, input bindings, and color constants.

- **Entity & AI Systems**:
  - `Player` (Andreas): 8-directional movement with foot-based bounding collision, flashlight battery consumption/recharge, internal monologue system, and concealment mechanics.
  - `Monster` (El Silbón) FSM: Refactored to modular Finite State Machine (`SilbonBaseState`, `SilbonPatrolState`, `SilbonKnockingState`, `SilbonChaseState`, `SilbonInvestigateState`, `SilbonBerserkState`, `SilbonStunnedState`).
  - Inter-room monster navigation with autonomous door pathfinding and door knocking warnings before entering rooms.
  - Stealth hiding resolution: monster disengages chase when player hides, avoids patrolling near wardrobes/tables, and leaves the room after countdown.
  - `NPC` (Elena): Survivor ally in the kitchen with contextual dialogue and interaction prompts.

- **World & Cabin Environment**:
  - `House` manager coordinating 4 interconnected rooms: Bedroom (spawn), Central Hallway (danger hub), Kitchen (supplies), and Living Room (exit).
  - Interactive `Door` mechanics supporting open passages, key locks, and wooden barricades requiring prying tools.
  - `HidingSpot` system allowing hiding inside wardrobes and under tables.
  - `GameObject` and `ThrowableProjectile` physics: items can be picked up and thrown (75% stun chance, 25% berserk enrage chance).

- **Dynamic Lighting & Darkness**:
  - Real-time dark overlay mask using `pygame.BLEND_RGBA_SUB` for flashlight cone rendering.
  - Complete shadow occlusion when hiding inside wardrobes (no residual ambient light halo).
  - Piercing eye glows for El Silbón through the dark fog.

- **16-Channel Audio System**:
  - Dedicated channels for ambient cabin loops, periodic folklore whistling, heavy breathing, door knocks, and SFX.
  - Folklore whistling paradox: dynamic inverse volume attenuation (whispers when close, loud echoes when distant) with periodic bursts every 14–24 seconds.
  - Dual composite jumpscare audio (`jumpscare1` + `jumpscare2`) upon defeat.

- **Internationalization (i18n)**:
  - Unified bilingual support (`es` / `en`) backed by `settings.IS_ENGLISH` boolean flag.
  - In-game language toggle via `L` key with real-time UI/HUD and dialogue string resolution.

- **Sprites & Graphical Assets**:
  - Directional spritesheets for player (Andreas) and custom folk-decorated sprites for El Silbón (sombrero, bone sack, crimson eyes).
  - Walk and idle frame slicing mapped directly to sprite sheet row directions.