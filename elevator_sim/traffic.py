import random

def generate_arrivals(rng, floor_count, rate_per_second, mode):
    """Return (origin, destination) pairs arriving during this second."""
    arrivals = []
    # Poisson-like Bernoulli arrivals are sufficient for this first simulator.
    if mode == "rush":
        # Morning: mostly ground -> upper floors; evening: reverse.
        period = rng.randint(0, 1)
        rate = rate_per_second * 2.5
        if rng.random() < rate:
            if period == 0:
                origin, destination = 0, rng.randint(1, floor_count - 1)
            else:
                origin, destination = rng.randint(1, floor_count - 1), 0
            arrivals.append((origin, destination))
        return arrivals

    # Random traffic: one possible arrival per simulated second.
    if rng.random() < rate_per_second:
        origin = rng.randint(0, floor_count - 1)
        destination = rng.randint(0, floor_count - 1)
        while destination == origin:
            destination = rng.randint(0, floor_count - 1)
        arrivals.append((origin, destination))
    return arrivals
