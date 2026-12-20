# PostTrade World Model

Multi-Agent Simulation and Quantitative Decision Intelligence for Financial Market Infrastructure.

This research workbench explores how operational readiness, funding, asset availability, deadlines and participant policies can interact in a synthetic securities settlement network. The current release is an explicit event-rule simulator. A learned transition model is a research objective, not an implemented capability.

## Implemented

- Six synthetic participant roles and validated settlement obligations.
- SimPy event scheduling, traceable confirmation and settlement events, and cash and securities gates.
- Four ordering policies and an eight-scenario by four-policy benchmark matrix.
- Seeded outputs via a small CLI; JSON is written for inspection and web data pipelines.
- A responsive Next.js research landing page.

Run locally:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
posttrade --benchmark --output data/results.json
cd apps/web; npm install; npm run build
```

## Architecture

```mermaid
flowchart LR
  C[Scenario and seed] --> P[Policy ordering]
  P --> E[SimPy event environment]
  E --> G{Cash + securities available?}
  G -->|yes| S[Settled obligation]
  G -->|no| F[Failed obligation]
  S --> T[Event trace and JSON metrics]
  F --> T
  T --> W[Research workbench]
```

The world state is represented by pending obligations, participant cash and inventory, readiness/dependencies, deadlines and scenario conditions. A settlement requires both sufficient buyer cash and seller securities. Eligible collateral value follows `market value × (1 − haircut)` in the documented model; collateral mobilisation and full funding policies are not yet part of the executable engine.

## Research boundary

BoF-PSS3 already supports multi-system payment and securities settlement analysis and agent-based participant rules. This project does not claim to invent settlement simulation. It focuses on a compact, inspectable T+1 dependency workbench and a future evaluation path for action-conditioned prediction. See [prior-art analysis](research/prior-art-analysis.md) and [limitations](docs/limitations.md).

Initial hypotheses H1–H6 are recorded in [research hypotheses](research/hypotheses.md). They remain untested. The present implementation does not train a learned transition model, report predictive accuracy, or demonstrate policy superiority.

## Synthetic benchmark

Run `posttrade --benchmark --seed 7`. It produces 32 rows (8 named scenarios × 4 policies) with settlement count, failure count, event trace and delay units. Some scenario labels are catalogue entries only in v0.1; model execution currently applies specific effects to `fx_delay`, `ops_delay`, and `ssi_error`. Do not interpret the other labels as implemented shock mechanics. The fixture is synthetic and illustrative, not an estimate of actual market performance.

## Documents

- [Problem definition](research/problem-definition.md)
- [Literature review](research/literature-review.md)
- [Research gap](research/research-gap.md)
- [Hypotheses](research/hypotheses.md)
- [Mathematical model](docs/mathematical-model.md)
- [Assumptions](docs/assumptions.md)
- [Benchmark methodology](research/benchmark-methodology.md)
- [Reproducibility](docs/reproducibility.md)

## Related research

[Institutional Digital Collateral Stack](https://github.com/vishnugovind10/institutional-digital-collateral-stack) · [Temporal Liquidity Risk](https://github.com/vishnugovind10/temporal-liquidity-risk) · [Institutional Settlement State Machine](https://github.com/vishnugovind10/institutional-settlement-state-machine) · [Agentic Financial Consequence](https://github.com/vishnugovind10/agentic-financial-consequence) · [Market Choice Integrity](https://github.com/vishnugovind10/market-choice-integrity)

These projects cover transaction controls, settlement states, liquidity and authorised financial consequences. This workbench extends that portfolio toward multi-participant system dynamics and reproducible counterfactual experiments; it does not copy their code.

## Limitations

Synthetic inputs only; no market, custodian, CSD, FX or bank integration. There is no legal finality model, actual penalty formula, real T2S replica, collateral mobilisation engine, learned model, calibration, or empirical validation. Policy names currently determine obligation ordering, not strategic agents with distinct objective functions. See [limitations](docs/limitations.md).

## License and citation

Apache-2.0. Cite using [CITATION.cff](CITATION.cff). Production workbench: [posttrade-world-model.vercel.app](https://posttrade-world-model.vercel.app).

