import pytest

from posttrade.model import (
    POLICIES,
    SCENARIOS,
    Obligation,
    Status,
    benchmark,
    fixture,
    optimise_policy,
    simulate,
)
from posttrade.world_model import train_evaluate


def test_obligation_value_and_validation() -> None:
    obligation = Obligation("x", "a", "b", "s", 2, 10, "ca", "cb")
    assert obligation.cash_required == 20
    with pytest.raises(ValueError):
        Obligation("x", "a", "b", "s", 0, 10, "ca", "cb")


def test_fixture_is_connected_and_has_distinct_participant_roles() -> None:
    state = fixture(7)
    assert {participant.kind for participant in state.participants.values()} >= {
        "investment_fund", "investment_manager", "executing_broker", "custodian", "fx_provider", "csd"
    }
    assert len({(item.buyer, item.seller) for item in state.obligations}) > 3
    assert len({(item.buyer_custodian, item.seller_custodian) for item in state.obligations}) > 3


def test_cash_and_security_constraints_hold_for_every_settlement() -> None:
    result = simulate("coordinated", 21, "baseline")
    by_id = {participant["id"]: participant for participant in result["participants"]}
    obligations = {item["id"]: item for item in result["obligations"]}
    for event in result["events"]:
        if event["event_type"] == "settlement":
            item = obligations[event["obligation"]]
            assert item["status"] == Status.SETTLED.value
            assert event["financial_amount"] == item["cash_required"]
    assert len({event["event_id"] for event in result["events"]}) == len(result["events"])
    assert all(by_id[key]["cash"] >= 0 for key in ("fund-a", "fund-b", "fund-c"))


def test_all_scenarios_change_documented_system_mechanics() -> None:
    expected = {
        "fx_delay": "fx_funding", "ops_delay": "delay_units", "ssi_error": "ssi_exception",
        "securities_shortfall": "asset_hold", "infrastructure_outage": "infrastructure_unavailable",
        "collateral_haircut": "credit_limit", "cross_border_delay": "delay_units",
    }
    for scenario, marker in expected.items():
        result = simulate("coordinated", 13, scenario)
        if marker == "delay_units":
            assert result["delay_units"] > simulate("coordinated", 13, "baseline")["delay_units"]
        elif marker == "credit_limit":
            state = fixture(13, scenario)
            baseline = fixture(13, "baseline")
            assert sum(x.credit_limit for x in state.participants.values()) < sum(x.credit_limit for x in baseline.participants.values())
        else:
            assert any(event["event_type"] == marker for event in result["events"])


@pytest.mark.parametrize("policy", POLICIES)
def test_seed_reproducibility(policy: str) -> None:
    assert simulate(policy, 21, "infrastructure_outage") == simulate(policy, 21, "infrastructure_outage")


def test_counterfactual_policy_outcomes_differ_under_stress() -> None:
    rows = [simulate(policy, 7, "securities_shortfall") for policy in POLICIES]
    assert len({row["settled"] for row in rows}) > 1


def test_policy_optimiser_selects_a_measured_candidate() -> None:
    result = optimise_policy("infrastructure_outage", 7)
    assert result["selected_policy"] in POLICIES
    assert result["selected_policy"] == min(
        result["candidates"], key=lambda row: (row["objective"], row["policy"])
    )["policy"]
    with pytest.raises(ValueError):
        optimise_policy(weights={"failure": -1.0})


def test_benchmark_monte_carlo_aggregation() -> None:
    result = benchmark(seed=7, replications=3)
    assert len(result["results"]) == len(SCENARIOS) * len(POLICIES) * 3
    assert len(result["summaries"]) == len(SCENARIOS) * len(POLICIES)
    assert all(0 <= row["mean_settlement_rate"] <= 1 for row in result["summaries"])
    assert all("funding_cost_proxy" in row and "unsettled_value" in row for row in result["results"])


def test_transition_model_uses_disjoint_seed_splits_and_reports_uncertainty() -> None:
    result = train_evaluate(train_count=4, calibration_count=2, test_count=2, ensemble_size=3)
    assert result["train_seed_range"][1] < result["calibration_seed_range"][0]
    assert result["calibration_seed_range"][1] < result["test_seed_range"][0]
    assert result["test_transitions"] == len(SCENARIOS) * len(POLICIES) * 2 * 10
    assert 0 <= result["interval_coverage_by_target"][0] <= 1
    assert all(row["epistemic_sd_mean"] >= 0 for row in result["predictions"])
    assert len(result["mae_linear_normalized"]) == 9
    assert len(result["counterfactual_rollouts"]) == len(SCENARIOS) * len(POLICIES) * 5
    assert sum(result["mae_model_normalized"]) < sum(result["mae_persistence_normalized"])
