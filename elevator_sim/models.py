from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Passenger:
    id: int
    origin: int
    destination: int
    arrival_time: int
    direction: int
    assigned_elevator: Optional[int] = None
    pickup_time: Optional[int] = None
    dropoff_time: Optional[int] = None

    @property
    def wait_time(self):
        return None if self.pickup_time is None else self.pickup_time - self.arrival_time

    @property
    def journey_time(self):
        return None if self.dropoff_time is None else self.dropoff_time - self.arrival_time


@dataclass
class HallCall:
    floor: int
    direction: int
    created_at: int
    passengers: list[Passenger] = field(default_factory=list)
    assigned_elevator: Optional[int] = None

    @property
    def key(self):
        return (self.floor, self.direction)


@dataclass
class Elevator:
    id: int
    floor: int = 0
    capacity: int = 8
    direction: int = 0       # -1 down, 0 idle, +1 up
    state: str = "idle"      # idle, moving, doors
    passengers: list[Passenger] = field(default_factory=list)
    door_seconds_left: int = 0
    travel_seconds_left: int = 0
    target_floor: Optional[int] = None
    # A set of floors for onboard destinations and assigned hall pickups.
    stops: set[int] = field(default_factory=set)

    @property
    def load(self):
        return len(self.passengers)

    def onboard_destination_floors(self):
        return {p.destination for p in self.passengers}
