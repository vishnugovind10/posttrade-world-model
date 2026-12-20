# Mathematical model

Represent the system as `S(t) = {Q(t), C(t), I(t), K(t), T(t), Z(t)}`: obligations, cash, inventory, participant readiness/dependencies, deadlines and scenario conditions. The intended transition form is `S(t+1) ~ pθ(S(t+1) | S(t), A(t), E(t))`; current v0.1 uses explicit rules, not a fitted `pθ`.

For obligation `j`, cash required is `q_j p_j`. Settlement is allowed iff buyer cash `C_b(t) ≥ q_j p_j` and seller inventory `I_s(t) ≥ q_j`, after the current confirmation event. Settlement debits cash and securities. Cash is never allowed to go negative. The current fixture processes sequentially; it does not model incoming settlement cash as reusable funding.

Ideal liquidity accounting is `L(t)=L(0)+Σ inflows(≤t)−Σ outflows(≤t)`. The executable subset currently uses initial buyer cash and transaction debits; no general intraday flow stream is implemented. Objective weights and real penalty proxies are not implemented.

