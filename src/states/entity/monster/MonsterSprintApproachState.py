import math
from typing import Optional

import settings
from src.commands import CHASE, PATROL
from src.states.entity.monster.MonsterBaseState import MonsterBaseState
from src.states.entity.monster.MonsterMovingToDoorState import _RoomWithoutDoor
from src.systems import Pathfinding


WAYPOINT_ARRIVAL_DIST = 10.0


class MonsterSprintApproachState(MonsterBaseState):
    """
    Rarely triggered distant sprint-approach event: El Silbón runs across rooms
    along a passable path toward the player's room so approaching running
    footsteps can be heard in 2D stereo before he knocks on arrival.
    """

    def enter(self, route: list, *args, **kwargs) -> None:
        self.route = list(route or [])
        self.route_index = 0
        self.monster.speed = settings.MONSTER_SPRINT_APPROACH_SPEED
        self.max_duration = 18.0
        self.door = None
        self.door_timeout = 6.0
        self.path = []
        self.path_index = 0
        self.path_computed = False
        self.target_x = self.monster.x
        self.target_y = self.monster.y
        self.monster.change_animation(f"run-{self.monster.direction}")

    @staticmethod
    def _find_passable_door(house, current_room, next_room_name) -> Optional[object]:
        target_rm = house.rooms.get(next_room_name)
        if not current_room or not target_rm:
            return None

        for door in getattr(current_room, "doors", []):
            if door.is_exit_door or door.is_locked or door.is_barred or getattr(door, "is_bolted", False):
                continue
            if getattr(door, "planks_remaining", 0) > 0:
                continue
            if house.rooms.get(door.target_room_name) is not target_rm:
                continue

            reciprocal_blocked = False
            for rdoor in getattr(target_rm, "doors", []):
                if house.rooms.get(rdoor.target_room_name) is current_room:
                    if (
                        rdoor.is_exit_door
                        or rdoor.is_locked
                        or rdoor.is_barred
                        or getattr(rdoor, "is_bolted", False)
                        or getattr(rdoor, "planks_remaining", 0) > 0
                    ):
                        reciprocal_blocked = True
                        break
            if not reciprocal_blocked:
                return door
        return None

    def process_ai(self, house, player, dt: float) -> None:
        self.max_duration -= dt
        if self.max_duration <= 0.0:
            PATROL(self.monster)
            return

        player_room_name = house.current_room.name if house.current_room else "FirstRoom"
        current_room = house.rooms.get(self.monster.current_room_name)
        player_rm = house.rooms.get(player_room_name)

        if current_room is player_rm and not player.is_hidden:
            if self.monster.can_detect_player(player, house):
                CHASE(self.monster)
                return

        while self.route_index < len(self.route):
            hop_rm = house.rooms.get(self.route[self.route_index])
            if hop_rm is current_room:
                self.route_index += 1
            else:
                break

        if self.route_index >= len(self.route):
            PATROL(self.monster)
            return

        next_room_name = self.route[self.route_index]

        if self.door is None:
            self.door = self._find_passable_door(house, current_room, next_room_name)
            if self.door is None:
                PATROL(self.monster)
                return
            self.target_x = self.door.x + self.door.width / 2.0
            self.target_y = self.door.y + self.door.height / 2.0
            self.door_timeout = 6.0
            self.path = []
            self.path_index = 0
            self.path_computed = False

        self.door_timeout -= dt
        door_rect = self.door.get_rect()
        raw_obstacles = current_room.get_obstacles() if current_room else []
        obstacles = [obs for obs in raw_obstacles if not obs.colliderect(door_rect)]

        if not self.path_computed and current_room:
            pathfinding_room = _RoomWithoutDoor(current_room, door_rect)
            route_width, min_route_width = self.monster.get_route_widths()
            self.path = Pathfinding.find_path(
                pathfinding_room,
                self.monster.get_collision_center(),
                (self.target_x, self.target_y),
                entity_width=route_width,
                min_entity_width=min_route_width,
            )
            self.path_index = 0
            self.path_computed = True

        if self.path_index < len(self.path):
            step_x, step_y = self.path[self.path_index]
            self.monster.move_towards(step_x, step_y, obstacles, dt)
            mx, my = self.monster.get_collision_center()
            if math.hypot(step_x - mx, step_y - my) < WAYPOINT_ARRIVAL_DIST:
                self.path_index += 1
        else:
            self.monster.move_towards(self.target_x, self.target_y, obstacles, dt)

        mx, my = self.monster.get_collision_center()
        dist_to_door = math.hypot(mx - self.target_x, my - self.target_y)

        if dist_to_door < 18.0 or self.door_timeout <= 0.0:
            next_rm = house.rooms.get(next_room_name)
            if next_rm is player_rm and current_room is not player_rm:
                # Reached the outside of the player's room after running: knock loudly
                # so the player has a tense warning window before entry.
                self.monster.change_state("knocking", door=self.door, target_room=player_room_name)
                return

            target_key = next_rm.name if next_rm else next_room_name
            self.monster.enter_room(
                target_key,
                self.door.target_spawn_x,
                self.door.target_spawn_y,
                next_rm,
            )
            self.route_index += 1
            self.door = None
            self.path = []
            self.path_index = 0
            self.path_computed = False

            if self.route_index >= len(self.route):
                if (
                    self.monster.current_room_name == player_room_name
                    and not player.is_hidden
                    and self.monster.can_detect_player(player, house)
                ):
                    CHASE(self.monster)
                else:
                    PATROL(self.monster)
