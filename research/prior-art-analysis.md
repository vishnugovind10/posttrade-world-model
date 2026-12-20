# Prior-art analysis

| Work | Established capability | Relationship to this project |
|---|---|---|
| BOF-PSS3 | Payment/securities settlement simulation, multi-system configurations, participant behavioural rules, liquidity and settlement risk study | Direct, important prior art with a mature and broader analysis purpose |
| BIS WP 1310 | Prompt-based AI cash-management experiments in wholesale payment scenarios | Informs questions about agent liquidity decisions; different model and domain |
| BIS WP 1318 | Auction-based liquidity-saving mechanism, agent-based evaluation on four RTGS systems | Establishes relevant coordination, incentive and liquidity/delay trade-offs |
| ECB TARGET Services | Connected T2/T2S/TIPS/ECMS services, participant liquidity transfers and collateral management | Official system context; this repository contains no platform integration |
| Commercial FMI platforms | Production settlement processing, participant workflows and institution-specific services | This repository has no production integration or proprietary data |
| This workbench | Synthetic T+1 network with eight shock mechanics, queue policies, event traces, Monte Carlo outputs and a held-out learned transition model | Compact reproducible research scaffold; not empirically validated or a substitute for established simulators |

The defensible contribution is educational and methodological: a readable synthetic workflow that connects operational delays, funding, custody inventory and infrastructure constraints to policy comparisons, with a separately evaluated transition predictor. It does not claim novelty for settlement simulation, agent-based modelling, or world models as a general method. See the [research gap](research-gap.md) for implemented scope and open questions.
