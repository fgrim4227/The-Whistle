"""
The Director: the only component of El Silbón's AI that knows 
the player's actual location. It never directly controls the monster; 
that task falls to the reactive states defined in `src/states/entity/monster/`, 
which act solely based on what they have legitimately perceived. This is a 
reference to the AI in Alien Isolation
"""

from collections import deque
import math
import random
from typing import List, Optional


# How long the monster has to have been wandering with nothing happening
# at all before the Director is willing to stir something up.
TENSION_THRESHOLD = 5.0

# How long it holds off entirely after a real chase, so a scare is
# followed by room to breathe instead of another scare.
COOLDOWN_AFTER_CHASE = 5.0

# A seeded noise lands somewhere in this band around the player: close
# enough to bring the monster into the area, never so exact that being
# found reads as the game looking at the player's coordinates.
NOISE_JITTER_MIN = 40.0
NOISE_JITTER_MAX = 100.0

# Radius handed to hear_noise. Generous on purpose -- the jitter above is
# what keeps the cue fair, so the cue itself may as well land.
NOISE_RADIUS = 30000.0

# States where nothing is really going on, so pressure is free to build.
# "moving_to_door" belongs here: patrol hands off to it every few seconds
# just to wander, and treating that as activity would keep the pressure
# from ever building in the one case this exists for the player staying
# quiet in another room.
CALM_STATES = ("patrol", "moving_to_door")

# Distant sprint-approach event tuning: keeps tension alive when El Silbón
# lingers far away without happening constantly.
FAR_DISTANCE_THRESHOLD = 550.0
FAR_TIME_MIN = 25.0
SPRINT_CHECK_INTERVAL = 8.0
SPRINT_APPROACH_CHANCE = 0.22
SPRINT_APPROACH_COOLDOWN = 45.0


class DirectorAI:
    def __init__(self) -> None:
        self.tension_timer = 0.0
        self.cooldown_timer = 0.0
        self.far_timer = 0.0
        self.sprint_check_timer = 0.0
        self.sprint_cooldown = 15.0

    def update(self, monster, player, house, dt: float, real_distance: Optional[float] = None) -> None:
        self.sprint_cooldown = max(0.0, self.sprint_cooldown - dt)

        if monster.ai_state == "sprint_approach":
            self.far_timer = 0.0
            self.tension_timer = 0.0
            return

        if monster.ai_state == "chase":
            self.cooldown_timer = COOLDOWN_AFTER_CHASE
            self.tension_timer = 0.0
            self.far_timer = 0.0
            return

        if self.cooldown_timer > 0.0:
            self.cooldown_timer -= dt
            return

        if player.is_hidden:
            # Hiding is the one place the player gets to be genuinely out of
            # reach, and someone holding still inside a wardrobe makes no
            # sound for the monster to hear. Pointing it at them anyway
            # would keep calling it back to the spot forever, so the
            # pressure simply waits for them to come out.
            return

        player_room = self._player_room(house)
        if player_room and monster.current_room_name != player_room:
            dist = (
                real_distance
                if real_distance is not None
                else house.get_real_distance(
                    player_room,
                    player.get_center(),
                    monster.current_room_name,
                    monster.get_center(),
                )
            )
            if dist >= FAR_DISTANCE_THRESHOLD:
                self.far_timer += dt
            else:
                self.far_timer = max(0.0, self.far_timer - dt * 2.0)
        else:
            self.far_timer = max(0.0, self.far_timer - dt * 2.0)

        if monster.ai_state not in CALM_STATES:
            # Stalking, investigating, knocking: the monster's own senses
            # already have something to work with.
            self.tension_timer = 0.0
            return

        # Rare distant sprint-approach roll while wandering peacefully far away
        if (
            player_room
            and monster.current_room_name != player_room
            and self.far_timer >= FAR_TIME_MIN
            and self.sprint_cooldown <= 0.0
        ):
            self.sprint_check_timer += dt
            if self.sprint_check_timer >= SPRINT_CHECK_INTERVAL:
                self.sprint_check_timer = 0.0
                if random.random() < SPRINT_APPROACH_CHANCE:
                    route = self._find_passable_room_route(house, monster.current_room_name, player_room)
                    if route:
                        monster.change_state("sprint_approach", route=route)
                        self.far_timer = 0.0
                        self.tension_timer = 0.0
                        self.sprint_cooldown = SPRINT_APPROACH_COOLDOWN
                        return

        self.tension_timer += dt
        if self.tension_timer < TENSION_THRESHOLD:
            return

        if monster.ai_state != "patrol":
            # Mid-walk to a door. Hold the pressure and spend it once the
            # monster settles back into wandering, where a cue can land.
            return

        self.tension_timer = 0.0
        self._nudge(monster, player, house)

    def _nudge(self, monster, player, house) -> None:
        player_room = self._player_room(house)
        if player_room is None:
            return

        if monster.current_room_name != player_room:
            # Nothing from another room could plausibly be heard, so the
            # nudge is a preference about where to wander next instead.
            monster.director_room_hint = player_room
            return

        px, py = player.get_center()
        angle = random.uniform(0.0, math.tau)
        distance = random.uniform(NOISE_JITTER_MIN, NOISE_JITTER_MAX)
        monster.hear_noise(
            px + math.cos(angle) * distance,
            py + math.sin(angle) * distance,
            radius=NOISE_RADIUS,
        )

    @staticmethod
    def _find_passable_room_route(house, start_room_name: str, goal_room_name: str) -> List[str]:
        """Finds a shortest sequence of passable rooms (unlocked & unbarred) from start to goal."""
        start_rm = house.rooms.get(start_room_name)
        goal_rm = house.rooms.get(goal_room_name)
        if not start_rm or not goal_rm or start_rm is goal_rm:
            return []

        queue = deque([(start_rm, [])])
        visited = {start_rm.name}

        while queue:
            curr_rm, path = queue.popleft()
            if curr_rm is goal_rm:
                return path

            for door in getattr(curr_rm, "doors", []):
                if door.is_exit_door or door.is_locked or door.is_barred or getattr(door, "is_bolted", False):
                    continue
                if getattr(door, "planks_remaining", 0) > 0:
                    continue
                next_rm = house.rooms.get(door.target_room_name)
                if not next_rm or next_rm.name in visited:
                    continue

                reciprocal_blocked = False
                for rdoor in getattr(next_rm, "doors", []):
                    if house.rooms.get(rdoor.target_room_name) is curr_rm:
                        if (
                            rdoor.is_exit_door
                            or rdoor.is_locked
                            or rdoor.is_barred
                            or getattr(rdoor, "is_bolted", False)
                            or getattr(rdoor, "planks_remaining", 0) > 0
                        ):
                            reciprocal_blocked = True
                            break
                if reciprocal_blocked:
                    continue

                visited.add(next_rm.name)
                queue.append((next_rm, path + [next_rm.name]))

        return []

    @staticmethod
    def _player_room(house) -> Optional[str]:
        return house.current_room.name if house.current_room else None
