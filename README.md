# PostTrade World Model

**Multi-agent simulation and quantitative decision intelligence for financial market infrastructure.**

An open research environment for modelling synthetic securities settlement networks, stress testing operational and resource dependencies, comparing release policies, and evaluating an action-conditioned state-transition predictor.

## What is implemented

- A SimPy discrete-event environment with three interacting funds, investment manager, broker, three custodians, FX provider and a capacity-constrained CSD.
- Cyclic settlement obligations across two securities with allocation, confirmation, instruction, matching, hold, settlement and failure events.
- Time-dependent cash, FX funding, secured credit capacity, custody inventory, queue shortfall, deadlines and CSD availability.
- Eight active stress mechanisms: baseline, FX delay, operational delay, SSI repair, custody securities shortfall, CSD outage, collateral haircut and cross-border processing delay.
- Four release rules: FIFO, deadline priority, smaller-liquidity-draw priority, and coordinated feasibility/deadline/cash priority.
- Seeded Monte Carlo policy comparisons, compact JSON and CSV exports, and a weighted policy enumerator.
- A fitted action-conditioned nonlinear ridge transition ensemble over simulator trajectory snapshots using random Fourier features. It is evaluated against linear ridge and training-mean baselines on disjoint seed groups, with split-conformal marginal interval calibration and ensemble disagreement.
- A Next.js workbench with the scenario explorer, generated policy summaries, model evaluation, research references and methodology pages.

All data are synthetic. The predictor forecasts selected aggregate next-step variables from simulator traces; it does not control the simulator or claim real-world predictive performance.

## Run it

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
ruff check posttrade tests
mypy posttrade
posttrade --scenario infrastructure_outage --policy coordinated --seed 7 --output data/run.json
posttrade --benchmark --seed 7 --replications 16 --output data/benchmark.json
posttrade --benchmark --seed 7 --replications 16 --csv --output data/benchmark.csv
posttrade --world-model --output data/world-model.json
posttrade --optimise --scenario infrastructure_outage --seed 7 --output data/optimisation.json
```

The web app is in `apps/web`:

```powershell
cd apps/web
npm ci
npm run lint
npx tsc --noEmit
npm run build
```

## Architecture

```mermaid
flowchart LR
  A[Scenario and seed] --> S[SimPy settlement network]
  S --> P[Participant cash, credit, securities and queues]
  P --> R[Policy chooses eligible releases]
  R --> E[Allocation, confirmation, instruction, match]
  E --> D{Cash, assets, deadline, CSD capacity?}
  D -->|yes| SET[Delivery versus payment]
  D -->|blocked| Q[Hold and retry until deadline]
  SET --> T[State trajectory and event trace]
  Q --> T
  T --> M[Held-out transition ensemble]
  T --> W[Interactive research workbench]
```

For obligation `j`, settlement amount is `q_j × p_j`. Settlement requires buyer cash plus unused eligible credit to cover that amount and seller custody inventory to cover `q_j`. A blocked instruction remains queued while future funding, asset or infrastructure conditions can change. Cash and securities move between the synthetic participants on successful delivery versus payment.

The fitted predictor uses current aggregate cash, securities, queue, settled/failed counts and credit usage, plus scenario and release policy, to predict the next simulator snapshot. Seeds 0–23 train; 100–107 calibrate marginal intervals; 200–207 are held out for testing. It also produces recursive five-step scenario/policy rollouts. The benchmark file reports 512 simulator runs (16 seeds × 8 scenarios × 4 policies). Recreate the published assets with the exact commands in `research/benchmark-methodology.md`.

## Actual benchmark evidence

The checked-in benchmark and model evaluation are generated from the executable Python system. With 16 Monte Carlo seed replications, mean settlement rates varied by scenario and policy. In the synthetic securities-shortfall case, coordinated priority settled 77.6% and deadline priority 21.9%; in the outage case, coordinated priority settled 98.4%. Those results are fixture-specific and do not show generally superior policy performance.

On the disjoint 8-seed test group, the nonlinear transition ensemble's mean normalized MAE across nine state targets is 0.0264 versus 0.0315 for linear ridge and 0.1107 for the training-mean baseline. Mean marginal interval coverage across targets is 90.4% for nominal 90%. Target-wise results, model coefficients, predictions, actual values and intervals are downloadable from the website. These are synthetic in-distribution results; no real-world, conditional-coverage or decision-quality claim follows.

## Research grounding

EU T+1 regulation and operational preparations motivate the scenario domain. BOF-PSS3 is acknowledged as prior art for payment/securities system simulation and agent-based modelling. The proposed research contribution is a compact, reproducible workbench focused on operational dependencies and transition-model evaluation, not the invention of settlement simulation.

See [literature review](research/literature-review.md), [prior-art analysis](research/prior-art-analysis.md), [research hypotheses](research/hypotheses.md), [model equations](docs/mathematical-model.md), [assumptions](docs/assumptions.md), [limitations](docs/limitations.md) and [benchmark methodology](research/benchmark-methodology.md).

## Workbench

Production site: [posttrade-world-model.vercel.app](https://posttrade-world-model.vercel.app)

- [Scenario laboratory](https://posttrade-world-model.vercel.app/explorer)
- [Learned transition evaluation](https://posttrade-world-model.vercel.app/world-model)
- [Research and sources](https://posttrade-world-model.vercel.app/research)
- [Methodology](https://posttrade-world-model.vercel.app/methodology)
- [About](https://posttrade-world-model.vercel.app/about)

## Boundaries

This is a synthetic research reference implementation. It is not a production CSD simulator, T2S replica, legal settlement-finality model, institution-calibrated forecast or autonomous trading/settlement system. There is no production integration, real institution data, live market valuation, full collateral encumbrance/mobilisation, legal scope engine or actual penalty calculation. Policy rules are transparent queue heuristics, not strategic game-theoretic agents. See [limitations](docs/limitations.md).

## Related work

[Institutional Digital Collateral Stack](https://github.com/vishnugovind10/institutional-digital-collateral-stack) · [Temporal Liquidity Risk](https://github.com/vishnugovind10/temporal-liquidity-risk) · [Institutional Settlement State Machine](https://github.com/vishnugovind10/institutional-settlement-state-machine) · [Agentic Financial Consequence](https://github.com/vishnugovind10/agentic-financial-consequence) · [Market Choice Integrity](https://github.com/vishnugovind10/market-choice-integrity)

## License

Apache-2.0. Citation metadata is in [CITATION.cff](CITATION.cff).
