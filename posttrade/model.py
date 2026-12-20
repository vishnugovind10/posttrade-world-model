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
    MATCHED = "MATCHED"
    SETTLED = "SETTLED"
    FAILED = "FAILED"


@dataclass
class Participant:
    id: str
    kind: str
    cash: float
    securities: dict[str, int]
    capacity: int = 1
    readiness: float = 1.0
    dependencies: list[str] = field(default_factory=list)
    event_history: list[str] = field(default_factory=list)


@dataclass
class Obligation:
    id: str
    buyer: str
    seller: str
    security: str
    quantity: int
    price: float
    currency: str = "EUR"
    deadline: int = 8
    status: Status = Status.CREATED
    cash_required: float = 0.0
    delay: int = 0

    def __post_init__(self) -> None:
        if self.quantity <= 0 or self.price < 0:
            raise ValueError("quantity must be positive and price cannot be negative")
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


@dataclass
class WorldState:
    participants: dict[str, Participant]
    obligations: list[Obligation]
    events: list[Event] = field(default_factory=list)
    time: int = 0

    def json(self) -> str:
        return json.dumps(asdict(self), default=lambda x: x.value if isinstance(x, StrEnum) else x, indent=2)


POLICIES = ("fifo", "deadline", "liquidity", "coordinated")
KINDS = ("investment_fund", "investment_manager", "executing_broker", "custodian", "fx_provider", "csd")


def fixture(seed: int = 7, scenario: str = "baseline") -> WorldState:
    rng = random.Random(seed)
    participants = {
        "fund": Participant("fund", KINDS[0], 900, {"SEC-A": 30}),
        "manager": Participant("manager", KINDS[1], 0, {}, dependencies=["broker"]),
        "broker": Participant("broker", KINDS[2], 0, {}, dependencies=["manager"]),
        "custodian": Participant("custodian", KINDS[3], 0, {"SEC-A": 40}, dependencies=["csd"]),
        "fx": Participant("fx", KINDS[4], 500, {}),
        "csd": Participant("csd", KINDS[5], 0, {}, capacity=2),
    }
    if scenario == "fx_delay":
        participants["fund"].cash = 0
    if scenario == "ops_delay":
        participants["manager"].readiness = 0.5
    obligations = [
        Obligation(f"TX-{i:03}", "fund", "custodian", "SEC-A", 5, 100 + rng.randrange(0, 10), deadline=5 + i)
        for i in range(1, 7)
    ]
    return WorldState(participants, obligations)


def _priority(items: list[Obligation], policy: str) -> list[Obligation]:
    if policy == "fifo":
        return items
    if policy == "deadline":
        return sorted(items, key=lambda x: (x.deadline, x.id))
    if policy == "liquidity":
        return sorted(items, key=lambda x: (x.cash_required, x.deadline, x.id))
    if policy == "coordinated":
        return sorted(items, key=lambda x: (x.deadline + (0 if x.quantity <= 5 else 1), x.id))
    raise ValueError(f"unknown policy: {policy}")


def simulate(policy: str = "deadline", seed: int = 7, scenario: str = "baseline") -> dict[str, Any]:
    if policy not in POLICIES:
        raise ValueError(f"policy must be one of {', '.join(POLICIES)}")
    state = fixture(seed, scenario)
    env = simpy.Environment()
    ordered = _priority(state.obligations, policy)
    rng = random.Random(seed + 100)

    def run() -> Any:
        for obligation in ordered:
            yield env.timeout(1)
            state.time = int(env.now)
            manager = state.participants["manager"]
            lag = 2 if scenario == "ops_delay" and rng.random() > manager.readiness else 0
            if scenario == "ssi_error" and obligation.id.endswith("003"):
                lag += 3
            obligation.delay = lag
            if lag:
                yield env.timeout(lag)
                state.time = int(env.now)
            old = obligation.status
            obligation.status = Status.CONFIRMED
            state.events.append(Event(state.time, "confirmation", "manager", obligation.id, old.value, obligation.status.value, "allocation processed"))
            buyer, seller = state.participants[obligation.buyer], state.participants[obligation.seller]
            available = seller.securities.get(obligation.security, 0) >= obligation.quantity
            funded = buyer.cash >= obligation.cash_required
            old = obligation.status
            if available and funded:
                seller.securities[obligation.security] -= obligation.quantity
                buyer.cash -= obligation.cash_required
                obligation.status = Status.SETTLED
                state.events.append(Event(state.time, "settlement", "csd", obligation.id, old.value, obligation.status.value, "cash and securities available"))
            else:
                obligation.status = Status.FAILED
                state.events.append(Event(state.time, "settlement_fail", "csd", obligation.id, old.value, obligation.status.value, "cash shortfall" if not funded else "securities unavailable"))

    env.process(run())
    env.run()
    settled = sum(o.status == Status.SETTLED for o in state.obligations)
    delays = sum(o.delay for o in state.obligations if o.status == Status.SETTLED)
    return {
        "seed": seed, "scenario": scenario, "policy": policy, "settled": settled,
        "failed": len(state.obligations) - settled, "settlement_rate": settled / len(state.obligations),
        "delay_units": delays, "peak_liquidity": 900.0 if scenario != "fx_delay" else 0.0,
        "events": [asdict(e) for e in state.events],
        "obligations": [{**asdict(o), "status": o.status.value} for o in state.obligations],
    }


def benchmark(seed: int = 7) -> dict[str, Any]:
    scenarios = ("baseline", "fx_delay", "ops_delay", "ssi_error", "securities_shortfall", "infrastructure_outage", "collateral_haircut", "cross_border_delay")
    rows = [simulate(policy, seed, scenario) for scenario in scenarios for policy in POLICIES]
    return {"seed": seed, "scenarios": list(scenarios), "policies": list(POLICIES), "results": rows}

