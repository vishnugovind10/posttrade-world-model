from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any

import simpy


class Status(StrEnum):
    CREATED = "CREATED"
    ALLOCATED = "ALLOCATED"
    CONFIRMED = "CONFIRMED"
    INSTRUCTED = "INSTRUCTED"
    MATCHED = "MATCHED"
    ON_HOLD = "ON_HOLD"
    SETTLED = "SETTLED"
    FAILED = "FAILED"


@dataclass
class Participant:
    id: str
    kind: str
    cash: float = 0.0
    securities: dict[str, int] = field(default_factory=dict)
    credit_limit: float = 0.0
    credit_used: float = 0.0
    capacity: int = 1
    dependencies: list[str] = field(default_factory=list)
    event_history: list[str] = field(default_factory=list)

    @property
    def available_cash(self) -> float:
        return self.cash + self.credit_limit - self.credit_used


@dataclass
class Obligation:
    id: str
    buyer: str
    seller: str
    security: str
    quantity: int
    price: float
    buyer_custodian: str
    seller_custodian: str
    currency: str = "EUR"
    deadline: int = 8
    status: Status = Status.CREATED
    cash_required: float = 0.0
    ready_at: int = 0
    delay: int = 0
    settled_at: int | None = None

    def __post_init__(self) -> None:
        if self.quantity <= 0 or self.price <= 0:
            raise ValueError("quantity and price must be positive")
        if not self.buyer or not self.seller or self.buyer == self.seller:
            raise ValueError("buyer and seller must be distinct non-empty participants")
        self.cash_required = round(self.quantity * self.price, 2)


@dataclass
class Event:
    timestamp: int
    event_type: str
    participant: str
    obligation: str
    previous_state: str
    resulting_state: str
    cause: str
    financial_amount: float = 0.0
    event_id: str = ""

    def __post_init__(self) -> None:
        if not self.event_id:
            suffix = self.obligation or self.participant
            self.event_id = f"EV-{self.timestamp:03}-{self.event_type}-{suffix}"


@dataclass
class WorldState:
    participants: dict[str, Participant]
    obligations: list[Obligation]
    events: list[Event] = field(default_factory=list)
    time: int = 0

    def json(self) -> str:
        return json.dumps(asdict(self), default=lambda value: value.value if isinstance(value, StrEnum) else value, indent=2)


POLICIES = ("fifo", "deadline", "liquidity", "coordinated")
SCENARIOS = (
    "baseline", "fx_delay", "ops_delay", "ssi_error", "securities_shortfall",
    "infrastructure_outage", "collateral_haircut", "cross_border_delay",
)
KINDS = ("investment_fund", "investment_manager", "executing_broker", "custodian", "fx_provider", "csd")


def fixture(seed: int = 7, scenario: str = "baseline") -> WorldState:
    if scenario not in SCENARIOS:
        raise ValueError(f"scenario must be one of {', '.join(SCENARIOS)}")
    rng = random.Random(seed)
    haircut = 0.75 if scenario == "collateral_haircut" else 0.2
    participants = {
        "fund-a": Participant("fund-a", KINDS[0], 230, {"SEC-A": 20}),
        "fund-b": Participant("fund-b", KINDS[0], 200, {"SEC-B": 20}),
        "fund-c": Participant("fund-c", KINDS[0], 160, {"SEC-A": 12, "SEC-B": 12}),
        "manager": Participant("manager", KINDS[1], dependencies=["fund-a", "fund-b", "fund-c"]),
        "broker": Participant("broker", KINDS[2], dependencies=["manager"]),
        "custodian-a": Participant("custodian-a", KINDS[3], securities={"SEC-A": 20}, credit_limit=260 * (1 - haircut), dependencies=["csd"]),
        "custodian-b": Participant("custodian-b", KINDS[3], securities={"SEC-B": 20}, credit_limit=220 * (1 - haircut), dependencies=["csd"]),
        "custodian-c": Participant("custodian-c", KINDS[3], securities={"SEC-A": 12, "SEC-B": 12}, credit_limit=160 * (1 - haircut), dependencies=["csd"]),
        "fx": Participant("fx", KINDS[4], 900, dependencies=["fund-a", "fund-b", "fund-c"]),
        "csd": Participant("csd", KINDS[5], capacity=2),
    }
    routes = (("fund-a", "fund-b", "SEC-B", "custodian-a", "custodian-b"),
              ("fund-b", "fund-c", "SEC-A", "custodian-b", "custodian-c"),
              ("fund-c", "fund-a", "SEC-A", "custodian-c", "custodian-a"),
              ("fund-a", "fund-c", "SEC-A", "custodian-a", "custodian-c"),
              ("fund-c", "fund-b", "SEC-B", "custodian-c", "custodian-b"),
              ("fund-b", "fund-a", "SEC-A", "custodian-b", "custodian-a"))
    obligations: list[Obligation] = []
    for i in range(12):
        buyer, seller, security, buyer_custodian, seller_custodian = routes[i % len(routes)]
        quantity = 2 + rng.randrange(0, 3)
        price = 24 + rng.randrange(0, 25)
        obligations.append(Obligation(f"TX-{i + 1:03}", buyer, seller, security, quantity, price,
                                      buyer_custodian, seller_custodian, deadline=7 + (i % 3)))
    if scenario == "securities_shortfall":
        participants["custodian-c"].securities["SEC-A"] = 2
    return WorldState(participants, obligations)


def _rank(items: list[Obligation], policy: str, state: WorldState) -> list[Obligation]:
    if policy == "fifo":
        return sorted(items, key=lambda item: item.id)
    if policy == "deadline":
        return sorted(items, key=lambda item: (item.deadline, item.id))
    if policy == "liquidity":
        return sorted(items, key=lambda item: (item.cash_required, item.deadline, item.id))
    if policy == "coordinated":
        def score(item: Obligation) -> tuple[int, int, float, str]:
            buyer = state.participants[item.buyer]
            seller = state.participants[item.seller_custodian]
            credit = state.participants[item.buyer_custodian]
            feasible = buyer.cash + credit.credit_limit - credit.credit_used >= item.cash_required and seller.securities.get(item.security, 0) >= item.quantity
            # Choose immediately executable obligations first, then deadline and lower cash draw.
            return (0 if feasible else 1, item.deadline, item.cash_required, item.id)
        return sorted(items, key=score)
    raise ValueError(f"policy must be one of {', '.join(POLICIES)}")


def simulate(policy: str = "deadline", seed: int = 7, scenario: str = "baseline") -> dict[str, Any]:
    if policy not in POLICIES:
        raise ValueError(f"policy must be one of {', '.join(POLICIES)}")
    state = fixture(seed, scenario)
    rng = random.Random(seed + 1009)
    manager_delay = 2 if scenario == "ops_delay" else 0
    route_delay = 2 if scenario == "cross_border_delay" else 0
    fx_delay = 4 if scenario == "fx_delay" else 1
    ssi_index = rng.randrange(len(state.obligations)) if scenario == "ssi_error" else -1
    outage = (3, 3) if scenario == "infrastructure_outage" else (-1, 0)
    for index, obligation in enumerate(state.obligations):
        obligation.ready_at = 1 + manager_delay + route_delay + (2 if index == ssi_index else 0)
        obligation.delay = obligation.ready_at - 1
    peak_gross_liquidity = 0.0
    peak_shortfall = 0.0
    funding_received = 0.0
    credit_tick_exposure = 0.0
    net_outflow = {key: 0.0 for key in state.participants if key.startswith("fund-")}
    peak_liquidity_requirement = 0.0
    initial_cash = {key: state.participants[key].cash for key in net_outflow}
    trajectory: list[dict[str, float | int]] = []

    def run() -> Any:
        nonlocal peak_gross_liquidity, peak_shortfall, funding_received, peak_liquidity_requirement, credit_tick_exposure
        for tick in range(1, 12):
            yield env.timeout(1)
            state.time = tick
            if tick == 1 and scenario == "ssi_error":
                obligation = state.obligations[ssi_index]
                obligation.status = Status.ON_HOLD
                state.events.append(Event(tick, "ssi_exception", "broker", obligation.id,
                                          Status.CREATED.value, Status.ON_HOLD.value,
                                          "synthetic SSI mismatch requires repair"))
            if tick == fx_delay:
                amount = 110.0 if scenario == "fx_delay" else 220.0
                state.participants["fx"].cash -= amount
                state.participants["fund-a"].cash += amount
                net_outflow["fund-a"] -= amount
                funding_received = amount
                state.events.append(Event(tick, "fx_funding", "fx", "", "FUNDED", "DELIVERED", scenario, amount))
            if tick == 3 and scenario == "ssi_error":
                obligation = state.obligations[ssi_index]
                obligation.status = Status.CREATED
                state.events.append(Event(tick, "ssi_repair", "broker", obligation.id,
                                          Status.ON_HOLD.value, Status.CREATED.value,
                                          "synthetic standing instruction corrected"))
            infrastructure_available = not (outage[0] <= tick < outage[0] + outage[1])
            if not infrastructure_available:
                state.events.append(Event(tick, "infrastructure_unavailable", "csd", "", "AVAILABLE", "UNAVAILABLE", "scenario outage"))
            ready = ([item for item in state.obligations if item.status in (Status.CREATED, Status.ON_HOLD) and item.ready_at <= tick]
                     if infrastructure_available else [])
            candidates = _rank(ready, policy, state)
            capacity = state.participants["csd"].capacity
            for obligation in candidates[:capacity]:
                old = obligation.status
                obligation.status = Status.ALLOCATED
                state.events.append(Event(tick, "allocation", "manager", obligation.id, old.value, obligation.status.value, "participant allocation"))
                old = obligation.status
                obligation.status = Status.CONFIRMED
                state.events.append(Event(tick, "confirmation", "manager", obligation.id, old.value, obligation.status.value, "operational dependency ready"))
                old = obligation.status
                obligation.status = Status.INSTRUCTED
                state.events.append(Event(tick, "instruction", "broker", obligation.id, old.value, obligation.status.value, "valid synthetic SSI"))
                old = obligation.status
                obligation.status = Status.MATCHED
                state.events.append(Event(tick, "matching", "csd", obligation.id, old.value, obligation.status.value, "counterparty instruction matched"))
                buyer = state.participants[obligation.buyer]
                seller = state.participants[obligation.seller]
                seller_custodian = state.participants[obligation.seller_custodian]
                if tick > obligation.deadline:
                    obligation.status = Status.FAILED
                    cause = "settlement deadline missed"
                elif (buyer.cash + state.participants[obligation.buyer_custodian].credit_limit
                      - state.participants[obligation.buyer_custodian].credit_used < obligation.cash_required):
                    obligation.status = Status.ON_HOLD
                    cause = "queued: cash and eligible credit insufficient"
                    state.events.append(Event(tick, "liquidity_hold", obligation.buyer, obligation.id,
                                              old.value, obligation.status.value, cause, obligation.cash_required))
                    continue
                elif seller_custodian.securities.get(obligation.security, 0) < obligation.quantity:
                    obligation.status = Status.ON_HOLD
                    cause = "queued: seller custody inventory insufficient"
                    state.events.append(Event(tick, "asset_hold", obligation.seller_custodian, obligation.id,
                                              old.value, obligation.status.value, cause))
                    continue
                else:
                    obligation.status = Status.SETTLED
                    obligation.settled_at = tick
                    cash_from_balance = min(buyer.cash, obligation.cash_required)
                    buyer.cash -= cash_from_balance
                    credit_provider = state.participants[obligation.buyer_custodian]
                    credit_provider.credit_used += obligation.cash_required - cash_from_balance
                    seller_credit = state.participants[obligation.seller_custodian]
                    credit_repaid = min(seller_credit.credit_used, obligation.cash_required)
                    seller_credit.credit_used -= credit_repaid
                    seller.cash += obligation.cash_required - credit_repaid
                    net_outflow[obligation.buyer] += obligation.cash_required
                    net_outflow[obligation.seller] -= obligation.cash_required
                    seller_custodian.securities[obligation.security] -= obligation.quantity
                    state.participants[obligation.buyer_custodian].securities[obligation.security] = (
                        state.participants[obligation.buyer_custodian].securities.get(obligation.security, 0) + obligation.quantity
                    )
                    cause = "cash/credit and securities available; delivery versus payment"
                state.events.append(Event(tick, "settlement" if obligation.status == Status.SETTLED else "settlement_fail",
                                          "csd", obligation.id, old.value, obligation.status.value, cause,
                                          obligation.cash_required if obligation.status == Status.SETTLED else 0.0))
            for obligation in state.obligations:
                if obligation.status in (Status.CREATED, Status.ON_HOLD) and tick > obligation.deadline:
                    obligation.status = Status.FAILED
                    state.events.append(Event(tick, "deadline_failure", "csd", obligation.id, "CREATED", "FAILED", "not operationally ready before deadline"))
            gross = sum(item.cash_required for item in state.obligations
                        if item.status == Status.SETTLED and item.settled_at == tick)
            shortfall = sum(max(0.0, item.cash_required - state.participants[item.buyer].cash
                                - state.participants[item.buyer_custodian].credit_limit
                                + state.participants[item.buyer_custodian].credit_used)
                            for item in state.obligations if item.status in (Status.CREATED, Status.ON_HOLD))
            peak_gross_liquidity = max(peak_gross_liquidity, gross)
            peak_shortfall = max(peak_shortfall, shortfall)
            requirement = sum(max(0.0, net_outflow[key] - initial_cash[key]) for key in net_outflow)
            peak_liquidity_requirement = max(peak_liquidity_requirement, requirement)
            credit_tick_exposure += sum(state.participants[f"custodian-{letter}"].credit_used for letter in "abc")
            trajectory.append({
                "time": tick,
                "cash_a": state.participants["fund-a"].cash,
                "cash_b": state.participants["fund-b"].cash,
                "cash_c": state.participants["fund-c"].cash,
                "securities_a": state.participants["custodian-a"].securities.get("SEC-A", 0)
                + state.participants["custodian-b"].securities.get("SEC-A", 0)
                + state.participants["custodian-c"].securities.get("SEC-A", 0),
                "securities_b": state.participants["custodian-a"].securities.get("SEC-B", 0)
                + state.participants["custodian-b"].securities.get("SEC-B", 0)
                + state.participants["custodian-c"].securities.get("SEC-B", 0),
                "pending": sum(item.status in (Status.CREATED, Status.ON_HOLD) for item in state.obligations),
                "settled_count": sum(item.status == Status.SETTLED for item in state.obligations),
                "failed_count": sum(item.status == Status.FAILED for item in state.obligations),
                "credit_used": sum(participant.credit_used for participant in state.participants.values()),
            })

    env = simpy.Environment()
    env.process(run())
    env.run()
    settled = [item for item in state.obligations if item.status == Status.SETTLED]
    failed = [item for item in state.obligations if item.status == Status.FAILED]
    delays = [item.settled_at - 1 for item in settled if item.settled_at is not None]
    cost_components = {
        "funding_cost_proxy": round(credit_tick_exposure * 0.001, 4),
        "unsettled_value": round(sum(item.cash_required for item in failed), 2),
        "settlement_delay_cost": float(sum(delays) * 2),
        "failure_cost_proxy": float(len(failed) * 100),
        "idle_liquidity": round(sum(max(0.0, state.participants[key].cash) for key in net_outflow), 2),
        "operational_interventions": sum(event.event_type in ("ssi_exception", "liquidity_hold", "asset_hold") for event in state.events),
        "collateral_credit_used": round(sum(participant.credit_used for participant in state.participants.values()), 2),
    }
    return {
        "seed": seed, "scenario": scenario, "policy": policy,
        "participants": [asdict(participant) for participant in state.participants.values()],
        "obligations": [{**asdict(item), "status": item.status.value} for item in state.obligations],
        "events": [asdict(event) for event in state.events],
        "settled": len(settled), "failed": len(failed),
        "settlement_rate": len(settled) / len(state.obligations),
        "delay_units": sum(delays), "mean_settlement_delay": sum(delays) / len(delays) if delays else 0.0,
        "peak_gross_settlement_value": peak_gross_liquidity,
        "peak_liquidity_requirement": peak_liquidity_requirement, "peak_queued_shortfall": peak_shortfall,
        "trajectory": trajectory,
        "funding_received": funding_received, "remaining_cash": {key: p.cash for key, p in state.participants.items() if p.kind == KINDS[0]},
        "cost_components": cost_components,
    }


def benchmark(seed: int = 7, replications: int = 1) -> dict[str, Any]:
    if replications < 1:
        raise ValueError("replications must be at least one")
    detailed = [simulate(policy, seed + replicate, scenario)
                for replicate in range(replications) for scenario in SCENARIOS for policy in POLICIES]
    rows = []
    for run in detailed:
        compact = {key: run[key] for key in ("seed", "scenario", "policy", "settled", "failed", "settlement_rate",
                                               "delay_units", "mean_settlement_delay", "peak_gross_settlement_value",
                                               "peak_liquidity_requirement", "peak_queued_shortfall", "funding_received")}
        compact.update(run["cost_components"])
        rows.append(compact)
    summaries = []
    for scenario in SCENARIOS:
        for policy in POLICIES:
            group = [row for row in rows if row["scenario"] == scenario and row["policy"] == policy]
            values = [row["settlement_rate"] for row in group]
            mean = sum(values) / len(values)
            variance = sum((value - mean) ** 2 for value in values) / max(1, len(values) - 1)
            summaries.append({"scenario": scenario, "policy": policy, "replications": len(group),
                              "mean_settlement_rate": mean, "sd_settlement_rate": variance ** 0.5,
                              "mean_peak_gross_settlement_value": sum(x["peak_gross_settlement_value"] for x in group) / len(group),
                              "mean_peak_liquidity_requirement": sum(x["peak_liquidity_requirement"] for x in group) / len(group),
                              "mean_funding_cost_proxy": sum(x["funding_cost_proxy"] for x in group) / len(group),
                              "mean_unsettled_value": sum(x["unsettled_value"] for x in group) / len(group),
                              "mean_idle_liquidity": sum(x["idle_liquidity"] for x in group) / len(group),
                              "mean_operational_interventions": sum(x["operational_interventions"] for x in group) / len(group),
                              "mean_delay_units": sum(x["delay_units"] for x in group) / len(group)})
    return {"seed": seed, "replications": replications, "scenarios": list(SCENARIOS),
            "policies": list(POLICIES), "summaries": summaries, "results": rows}


def optimise_policy(scenario: str = "baseline", seed: int = 7,
                    weights: dict[str, float] | None = None) -> dict[str, Any]:
    """Enumerate executable policies under an explicit illustrative system cost."""
    costs = weights or {"failure": 100.0, "delay_tick": 2.0, "liquidity_unit": 0.1}
    if any(value < 0 for value in costs.values()):
        raise ValueError("objective weights must be non-negative")
    outcomes = []
    for policy in POLICIES:
        result = simulate(policy, seed, scenario)
        objective = (costs.get("failure", 0.0) * result["failed"]
                     + costs.get("delay_tick", 0.0) * result["delay_units"]
                     + costs.get("liquidity_unit", 0.0) * result["peak_liquidity_requirement"])
        outcomes.append({"policy": policy, "objective": objective, "settled": result["settled"],
                         "failed": result["failed"], "delay_units": result["delay_units"],
                         "peak_liquidity_requirement": result["peak_liquidity_requirement"]})
    return {"scenario": scenario, "seed": seed, "weights": costs,
            "selected_policy": min(outcomes, key=lambda item: (item["objective"], item["policy"]))["policy"],
            "candidates": outcomes}
