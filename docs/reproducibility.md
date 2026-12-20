# Reproducibility

Install Python 3.11+, then run `pip install -e ".[dev]"`, `pytest`, `ruff check posttrade tests`, and `mypy posttrade`. Recreate the 512 published benchmark runs with `posttrade --benchmark --seed 7 --replications 16 --output apps/web/public/benchmark.json`; export CSV with the same command plus `--csv --output apps/web/public/benchmark.csv`. Train/evaluate the transition ensemble and export its compact rollout asset with `posttrade --world-model --output apps/web/public/world-model.json`. The same code, dependency versions and seed groups produce identical simulation and evaluation results.

