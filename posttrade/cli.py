import argparse
import csv
import json
from pathlib import Path

from posttrade.model import POLICIES, SCENARIOS, benchmark, optimise_policy, simulate
from posttrade.world_model import train_evaluate


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the synthetic post-trade settlement workbench")
    parser.add_argument("--policy", default="deadline", choices=("fifo", "deadline", "liquidity", "coordinated"))
    parser.add_argument("--scenario", default="baseline")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--world-model", action="store_true", help="train and evaluate an action-conditioned transition model")
    parser.add_argument("--optimise", action="store_true", help="enumerate policies under the documented weighted cost")
    parser.add_argument("--replications", type=int, default=1)
    parser.add_argument("--output", default="data/results.json")
    parser.add_argument("--csv", action="store_true", help="write compact benchmark rows to CSV")
    args = parser.parse_args()
    result = (train_evaluate() if args.world_model else
              optimise_policy(args.scenario, args.seed) if args.optimise else
              benchmark(args.seed, args.replications) if args.benchmark else
              simulate(args.policy, args.seed, args.scenario))
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    if args.csv:
        if not args.benchmark:
            parser.error("--csv requires --benchmark")
        rows = result["results"]
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    else:
        path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        if args.world_model:
            rollout_path = path.with_name(f"{path.stem}-rollouts{path.suffix}")
            rollouts = {"scenarios": list(SCENARIOS), "policies": list(POLICIES),
                        "rollouts": result["counterfactual_rollouts"]}
            rollout_path.write_text(json.dumps(rollouts, separators=(",", ":")), encoding="utf-8")
            print(f"wrote {rollout_path}")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()

