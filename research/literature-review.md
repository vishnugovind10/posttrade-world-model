# Literature review

## Settlement simulation

The Bank of Finland describes BOF-PSS3 as a simulator for analysing payment and securities settlement systems, including multi-system setups and agent-based behavioural rules. It is substantial prior art. The present project is deliberately narrower and makes no claim to replace or exceed it.

## AI and liquidity decisions

BIS Working Paper 1310 studies prompt-based AI agents performing cash-management tasks in simulated wholesale payment scenarios. Its domain is payment liquidity management; it motivates careful evaluation of decision support but does not establish the value of a learned post-trade world model. BIS Working Paper 1318 addresses auction-based liquidity-saving mechanisms and coordination trade-offs.

## World models

Model-based reinforcement learning uses learned or specified transition dynamics to evaluate actions over imagined trajectories. A credible evaluation separates the simulator generating outcomes from the predictive model, uses scenario-grouped holdouts to prevent near-duplicate leakage, compares to persistence and linear baselines, and reports uncertainty and decision quality separately. This repository has not yet implemented those learned-model experiments.

## References

- ESMA, [Shortening the settlement cycle to T+1 in the EU](https://www.esma.europa.eu/lt/node/215602).
- European Union, [Regulation (EU) 2025/2075](https://eur-lex.europa.eu/eli/reg/2025/2075/oj/eng).
- Bank of Finland, [Payment and Settlement System Simulator (BOF-PSS3)](https://www.suomenpankki.fi/en/money-and-payments/payment-and-settlement-system-simulator/).
- Aldasoro and Desai, BIS, [AI Agents for Cash Management in Payment Systems, WP 1310](https://www.bis.org/publications/working-paper-1310-ai-agents-cash-management-payment-systems).
- BIS, [Auction-Based Liquidity Saving Mechanisms, WP 1318](https://www.bis.org/publications/working-paper-1318-auction-based-liquidity-saving-mechanisms).
- Sutton and Barto, *Reinforcement Learning: An Introduction*, 2nd ed., 2018, chapters on model-based prediction and planning.

