# Mathematical model

Represent the system as `S(t) = {Q(t), C(t), I(t), K(t), T(t), Z(t)}`: obligations, cash, inventory, participant readiness/dependencies, deadlines and scenario conditions. The simulator defines an explicit transition `S(t+1)=f(S(t), A(t), E(t))`. The fitted transition ensemble approximates selected numeric components of `S(t+1)` conditioned on a numeric snapshot, scenario and release policy.

For obligation `j`, cash required is `q_j p_j`. Settlement is allowed iff buyer cash plus unused eligible secured credit `C_b(t)+K_b(t)-K_b^{used}(t) ≥ q_j p_j` and seller custody inventory `I_s(t) ≥ q_j`, after allocation, confirmation, instruction and matching transitions. Settlement debits buyer cash first, then credit, credits the seller, and transfers securities between custodial inventories. A shortfall queues the instruction until a deadline; it does not silently settle.

Liquidity follows `L_i(t)=L_i(0)+Σ inflows_i(≤t)−Σ outflows_i(≤t)`. Peak simulated external liquidity requirement is the sum across funds of the maximum positive cumulative outflow in excess of initial cash. It is a synthetic metric, not an actual regulatory liquidity measure. Collateral credit capacity is `eligible market value × (1-haircut)` using fixture market-value proxies; mobilisation queues and live valuations are not modelled.

The policy enumerator evaluates an illustrative weighted cost `J = w_f × failures + w_d × delay ticks + w_l × peak liquidity requirement`. Default weights are 100, 2 and 0.1 respectively. Separate output components include funding-cost proxy (credit exposure-ticks × 0.001), unsettled value, delay cost, failure-cost proxy, idle end cash, operational intervention count and credit usage. These unit costs are synthetic knobs, not market quotes, legal penalty calculations or universally optimal preferences.

