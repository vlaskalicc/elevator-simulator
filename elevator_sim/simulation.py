from collections import defaultdict
import random

from .models import Elevator, Passenger, HallCall
from .dispatcher import Dispatcher
from .traffic import generate_arrivals

class Simulation:
    def __init__(
        self, floors=13, elevator_count=2, capacity=8,
        travel_seconds_per_floor=2, door_dwell_seconds=3,
        boarding_seconds_per_person=1, seed=7,
        traffic_mode="random", arrival_rate=0.12,
    ):
        self.floors = floors             # 0 = ground, 1..12
        self.travel_seconds_per_floor = travel_seconds_per_floor
        self.door_dwell_seconds = door_dwell_seconds
        self.boarding_seconds_per_person = boarding_seconds_per_person
        self.traffic_mode = traffic_mode
        self.arrival_rate = arrival_rate
        self.rng = random.Random(seed)
        self.time = 0
        self.next_passenger_id = 1
        self.elevators = [
            Elevator(id=i, floor=0, capacity=capacity)
            for i in range(elevator_count)
        ]
        self.dispatcher = Dispatcher(self.elevators)
        self.waiting = defaultdict(list)  # (floor, direction) -> passengers
        self.calls = {}                   # key -> HallCall
        self.completed = []
        self.history = []

    def add_passenger(self, origin, destination):
        if not (0 <= origin < self.floors and 0 <= destination < self.floors):
            raise ValueError("Floor outside building")
        if origin == destination:
            raise ValueError("Origin and destination must differ")
        direction = 1 if destination > origin else -1
        p = Passenger(self.next_passenger_id, origin, destination, self.time, direction)
        self.next_passenger_id += 1
        key = (origin, direction)
        self.waiting[key].append(p)
        if key not in self.calls:
            call = HallCall(origin, direction, self.time, self.waiting[key])
            self.calls[key] = call
            self.dispatcher.assign(call)
        else:
            self.calls[key].passengers = self.waiting[key]
        return p

    def _dispatch_unassigned_calls(self):
        for key, call in list(self.calls.items()):
            if call.assigned_elevator is None:
                chosen = self.dispatcher.assign(call)
                if chosen is not None:
                    chosen.stops.add(call.floor)

    def _choose_next_stop(self, e):
        # Prioritize continuing in the current direction. Reverse only when
        # there is no remaining stop ahead in that direction.
        valid = [f for f in e.stops if f != e.floor]
        if not valid:
            return None
        ahead = [f for f in valid if (f - e.floor) * e.direction > 0] if e.direction else []
        if ahead:
            return min(ahead) if e.direction > 0 else max(ahead)
        # If no stops ahead, choose nearest; tie-break deterministically.
        target = min(valid, key=lambda f: (abs(f - e.floor), f))
        e.direction = 1 if target > e.floor else -1
        return target

    def _open_doors(self, e):
        e.state = "doors"
        e.door_seconds_left = self.door_dwell_seconds
        # Drop off first.
        remaining = []
        for p in e.passengers:
            if p.destination == e.floor:
                p.dropoff_time = self.time
                self.completed.append(p)
            else:
                remaining.append(p)
        e.passengers = remaining

        # Board waiting passengers matching this elevator's direction.
        keys_here = [(e.floor, d) for d in (-1, 1)]
        for key in keys_here:
            call = self.calls.get(key)
            if not call or call.assigned_elevator != e.id:
                continue
            queue = self.waiting[key]
            while queue and e.load < e.capacity:
                p = queue.pop(0)
                p.pickup_time = self.time
                p.assigned_elevator = e.id
                e.passengers.append(p)
                e.stops.add(p.destination)
            if not queue:
                self.calls.pop(key, None)
                self.waiting.pop(key, None)
            else:
                # Capacity reached: leave remaining passengers waiting and
                # release the call so it can be reassigned after this trip.
                call.assigned_elevator = None
                call.passengers = queue
        e.stops.discard(e.floor)

    def _step_elevator(self, e):
        if e.state == "doors":
            e.door_seconds_left -= 1
            if e.door_seconds_left <= 0:
                e.state = "idle"
            return

        if e.state == "moving":
            e.travel_seconds_left -= 1
            if e.travel_seconds_left <= 0:
                e.floor = e.target_floor
                e.target_floor = None
                e.state = "idle"
                self._open_doors(e)
            return

        # Keep onboard destinations in the stop set.
        e.stops.update(e.onboard_destination_floors())
        # A newly assigned hall call may be on the elevator's current floor.
        if e.floor in e.stops:
            self._open_doors(e)
            return
        target = self._choose_next_stop(e)
        if target is None:
            e.direction = 0
            e.state = "idle"
            return
        e.target_floor = target
        e.direction = 1 if target > e.floor else -1
        e.state = "moving"
        e.travel_seconds_left = abs(target - e.floor) * self.travel_seconds_per_floor

    def step(self, generate=True):
        if generate:
            for origin, destination in generate_arrivals(
                self.rng, self.floors, self.arrival_rate, self.traffic_mode
            ):
                self.add_passenger(origin, destination)

        self._dispatch_unassigned_calls()
        for e in self.elevators:
            self._step_elevator(e)
        self._dispatch_unassigned_calls()
        self._record_state()
        self.time += 1

    def _record_state(self):
        self.history.append({
            "time": self.time,
            "elevators": [{
                "id": e.id, "floor": e.floor, "direction": e.direction,
                "state": e.state, "load": e.load, "capacity": e.capacity,
                "target_floor": e.target_floor, "stops": sorted(e.stops),
            } for e in self.elevators],
            "waiting": [
                {"floor": floor, "direction": direction, "count": len(queue),
                 "oldest_wait": self.time - min(p.arrival_time for p in queue)}
                for (floor, direction), queue in self.waiting.items() if queue
            ],
            "completed": len(self.completed),
        })

    def run(self, seconds=3600, generate=True):
        for _ in range(seconds):
            self.step(generate=generate)
        return self.metrics()

    def metrics(self):
        picked = [p for p in self.completed if p.pickup_time is not None]
        waits = [p.wait_time for p in picked]
        journeys = [p.journey_time for p in self.completed]
        all_waiting = [p for queue in self.waiting.values() for p in queue]
        waits_sorted = sorted(waits)
        p95 = waits_sorted[min(len(waits_sorted)-1, int(0.95 * len(waits_sorted)))] if waits_sorted else 0
        return {
            "completed_passengers": len(self.completed),
            "currently_waiting": len(all_waiting),
            "average_wait_seconds": round(sum(waits) / len(waits), 2) if waits else 0,
            "p95_wait_seconds": p95,
            "maximum_wait_seconds": max(waits) if waits else 0,
            "average_journey_seconds": round(sum(journeys) / len(journeys), 2) if journeys else 0,
        }
