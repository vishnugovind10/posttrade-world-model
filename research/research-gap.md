# Research gap and contribution

The project does not claim that settlement simulation or multi-agent settlement modelling is novel. BOF-PSS3 already provides substantial prior art. The proposed focus is a small, source-documented, open T+1 workbench that links operational readiness, custody resources, funding, queue policy and system events, then separately evaluates an action-conditioned learned transition model against simulator states.

Current implementation contributes:

- Three interacting funds and linked manager, broker, custody, FX and CSD services.
- Executable mechanics for eight scenarios, queue holds and retries, time deadlines, credit capacity, asset inventory and CSD outages.
- Multiple seeds, policy comparisons, a transparent weighted enumeration objective, event traces and downloadable data.
- One-step action-conditioned aggregate state prediction, seed-grouped calibration/test splits, a training-mean baseline, marginal conformal intervals and five-step counterfactual rollouts.

Still unresolved: institution-level workflow fidelity, richer heterogeneous strategies, realistic FX/collateral and message protocols, distribution-shift tests on unseen shock compositions, policy robustness across broader designs, and empirical validation. Synthetic test gains demonstrate only that this chosen model predicts this chosen simulator distribution better than the specified baseline.
