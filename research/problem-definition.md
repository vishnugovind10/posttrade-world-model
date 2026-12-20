# Problem definition

The EU move to T+1 compresses the time available for allocation, confirmation, instruction, matching, funding and delivery. A delay at one participant can leave an otherwise funded transaction unready at the relevant cutoff. Operational and financial constraints therefore interact across funds, managers, brokers, custodians, FX providers and CSDs.

The proposed research question is whether an action-conditioned model can predict system states and help compare interventions. This repository begins with a synthetic, rule-based environment that makes these dependencies inspectable. It is not calibrated to any institution or actual transaction data.

**Evidence context:** ESMA’s T+1 transition page and Regulation (EU) 2025/2075 define the public regulatory context. This project does not encode legal obligations or interpret institution-specific scope. Actual workflows and operational recommendations must be checked against the applicable official texts and dates.

## Modelled participant roles

Fund (cash and asset owner), investment manager (allocation/confirmation readiness), executing broker, custodian (asset access), FX liquidity provider and CSD (settlement coordination). Roles are simplified and synthetic.

## Workflow and bottlenecks

Trade allocation and confirmation precede instruction submission and matching. Settlement requires correctly matched instructions and timely cash and securities availability. Candidate bottlenecks include late confirmation, SSI exceptions, FX funding delays, unavailable securities and infrastructure interruption. Only selected confirmation/SSI and funding/asset checks currently execute; the scenario catalogue is broader than current mechanics.

