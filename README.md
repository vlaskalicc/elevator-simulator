# Two-Elevator Simulator (backend v1)

A first working discrete-time Python simulator for a 13-floor building (ground + floors 1-12), two elevators, capacity 8, traditional UP/DOWN hall calls, and unknown destinations until passengers board.

## Run

Python 3.10+; no third-party dependencies.

```bash
python run_simulation.py --mode random --seconds 3600 --seed 7
python run_simulation.py --mode rush --seconds 3600 --seed 7
```

## Architecture

- `models.py`: Passenger, HallCall, Elevator state.
- `dispatcher.py`: online route-aware heuristic for assigning hall calls.
- `traffic.py`: random and rush traffic generation.
- `simulation.py`: simulation clock, queues, elevator movement, boarding/alighting, metrics.
- `run_simulation.py`: command-line entry point.

Floor 0 is ground. Elevator direction is -1 (down), 0 (idle), +1 (up).

## Important v1 simplifications

1. One passenger arrival at most per simulated second.
2. Travel is deterministic: 2 seconds per floor.
3. Door dwell is fixed at 3 seconds; boarding is currently represented within that dwell.
4. The rush generator randomly selects a morning-like or evening-like trip for each generated passenger. It is a stress-test distribution, not a realistic clock-based daily schedule.
5. The dispatcher is a heuristic baseline, not a proven global optimum.
6. Hall calls are grouped by floor and direction. Destination becomes known only after boarding.

## Next improvements

- Add unit tests and invariant checks.
- Make rush periods depend on simulated time (morning up / evening down).
- Model door and per-person boarding times explicitly.
- Improve route feasibility and capacity-aware reassignment.
- Add baseline dispatchers (nearest, direction-aware) and compare them using identical seeded arrivals.
- Export `history` as JSON for a separate animation frontend.
