from .models import HallCall

class Dispatcher:
    """
    Online, route-aware heuristic.
    It estimates time to reach a hall call, penalizing direction reversals,
    existing assigned work, and full/near-full cars.
    """
    def __init__(self, elevators):
        self.elevators = elevators

    def estimate_pickup_time(self, elevator, call):
        distance = abs(elevator.floor - call.floor)
        travel = distance * 2  # matches SIM travel_seconds_per_floor

        if elevator.state == "moving" and elevator.target_floor is not None:
            # Account approximately for the current leg before reconsidering.
            travel += elevator.travel_seconds_left

        has_work = bool(elevator.stops) or bool(elevator.passengers)
        reversal = 0
        if elevator.direction and elevator.direction != call.direction:
            reversal = 8
        if elevator.direction and (call.floor - elevator.floor) * elevator.direction < 0:
            reversal += 6

        # Assigned stops are a rough workload proxy. This is intentionally
        # simple in v1; a later route simulator can replace it.
        workload = len(elevator.stops) * 4
        capacity_penalty = 1000 if elevator.load >= elevator.capacity else elevator.load * 1.5
        idle_bonus = -2 if not has_work else 0
        return travel + reversal + workload + capacity_penalty + idle_bonus

    def assign(self, call):
        candidates = [
            (self.estimate_pickup_time(e, call), e.id, e)
            for e in self.elevators
            if e.load < e.capacity
        ]
        if not candidates:
            return None
        _, _, chosen = min(candidates)
        call.assigned_elevator = chosen.id
        chosen.stops.add(call.floor)
        return chosen
