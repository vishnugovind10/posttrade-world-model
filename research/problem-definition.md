# Problem definition

Regulation (EU) 2025/2075 amends CSDR to require covered on-venue transferable security transactions to settle no later than the first business day after trading from the applicable transition date, with enumerated scope exclusions. ESMA states the EU transition date is 11 October 2027. ESMA's 2026 preparations also address allocation/confirmation and standardised machine-readable messaging. Binding legislation, regulatory guidance and industry recommendations have different legal status; the simulator models neither legal scope nor compliance.

The shorter cycle compresses time for allocation, confirmation, instruction, matching, funding and delivery. A delay at one participant can leave an otherwise funded transaction unready at the relevant cutoff. Operational and financial constraints interact across funds, managers, brokers, custodians, FX providers and CSDs. ECB TARGET Services reporting describes inter-service liquidity transfers and the connected settlement/collateral landscape, while BOF-PSS3 demonstrates established payment and settlement simulation prior art.

The research question is whether an action-conditioned model can predict selected system states and help compare interventions. This repository provides a synthetic, rule-based environment and a learned transition-model evaluation over generated trajectories. It is not calibrated to any institution or actual transaction data.

## Modelled participant roles

Three funds exchange two synthetic securities through their linked custody accounts. An investment manager handles allocations and confirmations, an executing broker submits instructions, an FX liquidity provider delivers synthetic funding, and a capacity-constrained CSD matches and settles obligations. Roles and balances are illustrative.

## Workflow and bottlenecks

Trade allocation and confirmation precede instruction submission and matching. Settlement requires matched instructions and timely cash/credit and securities availability. Implemented synthetic bottlenecks include operational delay, SSI repair, delayed FX funding, unavailable securities, CSD outage, increased collateral haircut and cross-border processing time. These are simplified mechanisms, not empirical frequency estimates.

## Regulatory source boundary

Regulation (EU) 2025/2075 and ESMA transition publications ground the public context. The regulation is binding within its scope; ESMA guidance and industry roadmaps inform preparations. This project does not encode legal obligations or interpret institution-specific scope. Check official texts and applicability before using them for operational advice.
