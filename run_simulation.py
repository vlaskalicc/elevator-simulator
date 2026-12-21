import argparse
from elevator_sim.simulation import Simulation

def main():
    parser = argparse.ArgumentParser(description="Two-elevator simulator")
    parser.add_argument("--mode", choices=["random", "rush"], default="random")
    parser.add_argument("--seconds", type=int, default=3600)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--rate", type=float, default=0.12)
    args = parser.parse_args()

    sim = Simulation(
        floors=13, elevator_count=2, capacity=8,
        traffic_mode=args.mode, arrival_rate=args.rate, seed=args.seed,
    )
    metrics = sim.run(seconds=args.seconds)
    print(f"Traffic mode: {args.mode}")
    for key, value in metrics.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    main()
