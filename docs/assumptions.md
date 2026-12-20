# Assumptions

- All participants, transaction terms and resource balances are synthetic.
- Currency is labelled EUR, with no FX conversion or valuation risk calculation.
- The network has three synthetic funds, two securities, three custody accounts and shared manager, broker, FX provider and CSD services.
- Time is an integer event clock. Allocation/confirmation and route/SSI delays, funding arrival, CSD outage windows and obligation deadlines are represented as integer ticks.
- Policies select which eligible obligation to release from the queue; participant preferences are compact heuristics rather than learned strategies.
- FX funding is a synthetic external inflow. Settlement cash and asset movements are transfers among simulated participants.
- Collateral credit capacity uses synthetic collateral values and scenario haircut parameters; encumbrance and mobilisation delay are not yet represented.
- Finality, reconciliation, corporate actions, legal settlement scope and real penalty calculations are outside scope.

