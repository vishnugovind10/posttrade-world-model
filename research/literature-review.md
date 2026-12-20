# Literature review

## EU T+1 policy and settlement context

Regulation (EU) 2025/2075 amends CSDR so covered on-venue transferable securities settle no later than the first business day after trade, subject to listed scope exclusions. ESMA states the transition date is 11 October 2027 and the 2026 guidance describes allocation/confirmation and messaging preparations. These legal and policy materials motivate the domain; the simulator does not encode legal scope. The ECB TARGET Services Annual Report 2025 describes interconnected settlement and liquidity services and reports T2S liquidity transfers, reinforcing the need to model resource and operational dependencies separately.

## Settlement simulation

The Bank of Finland describes BOF-PSS3 as a simulator for analysing payment and securities settlement systems, including multi-system setups and agent-based behavioural rules. It is substantial prior art. The present project is deliberately narrower and makes no claim to replace or exceed it.

## AI and liquidity decisions

BIS Working Paper 1310 studies prompt-based AI agents performing cash-management tasks in simulated wholesale payment scenarios. Its domain is payment liquidity management; it motivates careful evaluation of decision support but does not establish the value of a learned post-trade world model. BIS Working Paper 1318 addresses auction-based liquidity-saving mechanisms and coordination trade-offs.

## World models

World-model research formalises prediction of environment dynamics conditioned on state and action. Ha and Schmidhuber demonstrate learned latent dynamics in control settings; DreamerV3 later uses learned dynamics for imagined planning across diverse tasks. Those results do not transfer automatically to financial infrastructure: the states, costs, regulatory constraints and data-generating process here differ. Model-based RL surveys identify stochasticity, uncertainty and partial observability as central challenges. Ensemble disagreement is a practical epistemic-uncertainty proxy; a held-out calibration set can then calibrate marginal prediction intervals, although it does not ensure conditional coverage under distribution shift.

A credible evaluation separates the simulator generating outcomes from the predictive model, uses seed-grouped holdouts to prevent trajectory leakage, compares against persistence, and reports state-wise errors and interval coverage separately. The present implementation uses a small action-conditioned ridge transition ensemble with split-conformal marginal intervals over synthetic aggregate state vectors; it is not a neural world model and does not establish decision improvement.

## References

- ESMA, [Shortening the settlement cycle to T+1 in the EU](https://www.esma.europa.eu/lt/node/215602).
- ESMA, [One year to go for T+1 settlement: regulatory framework and preparations](https://www.esma.europa.eu/press-news/esma-news/one-year-go-t1-settlement-regulatory-framework-complete-now-lets-make-it), 16 October 2026.
- European Union, [Regulation (EU) 2025/2075](https://eur-lex.europa.eu/eli/reg/2025/2075/oj/eng).
- ECB, [TARGET Services Annual Report 2025](https://www.ecb.europa.eu/press/targetservar/html/ecb.targetservar2025.en.html).
- Bank of Finland, [Payment and Settlement System Simulator (BOF-PSS3)](https://www.suomenpankki.fi/en/money-and-payments/payment-and-settlement-system-simulator/).
- Aldasoro and Desai, BIS, [AI Agents for Cash Management in Payment Systems, WP 1310](https://www.bis.org/publications/working-paper-1310-ai-agents-cash-management-payment-systems).
- BIS, [Auction-Based Liquidity Saving Mechanisms, WP 1318](https://www.bis.org/publications/working-paper-1318-auction-based-liquidity-saving-mechanisms).
- Ha and Schmidhuber, [World Models](https://arxiv.org/abs/1803.10122), 2018.
- Hafner et al., [Mastering diverse control tasks through world models](https://www.nature.com/articles/s41586-025-08744-2), Nature, 2025.
- Wang et al., [Model-based Reinforcement Learning: A Survey](https://arxiv.org/abs/2006.16712), 2020.
- Angelopoulos and Bates, [A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification](https://arxiv.org/abs/2107.07511), 2021.
- Kendall and Gal, [What Uncertainties Do We Need in Bayesian Deep Learning for Computer Vision?](https://proceedings.neurips.cc/paper/2017/hash/2650d6089a6d640c5e85b2b88265dc2b-Abstract.html), NeurIPS, 2017.

