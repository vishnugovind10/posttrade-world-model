# Reproducibility

Install Python 3.11+, then run `pip install -e ".[dev]"`, `pytest`, and `posttrade --benchmark --seed 7 --output data/results.json`. The same code and seed produce the same core fixture and event trace. Python dependency resolution should be recorded in a lock file before formal release evidence is claimed.

