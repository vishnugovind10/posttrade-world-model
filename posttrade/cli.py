import argparse
import json
from pathlib import Path

from posttrade.model import benchmark, simulate


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the synthetic post-trade settlement workbench")
    parser.add_argument("--policy", default="deadline", choices=("fifo", "deadline", "liquidity", "coordinated"))
    parser.add_argument("--scenario", default="baseline")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--output", default="data/results.json")
    args = parser.parse_args()
    result = benchmark(args.seed) if args.benchmark else simulate(args.policy, args.seed, args.scenario)
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()

