import pytest

from posttrade.model import POLICIES, Obligation, benchmark, simulate


def test_obligation_value_and_validation() -> None:
    assert Obligation("x", "a", "b", "s", 2, 10).cash_required == 20
    with pytest.raises(ValueError):
        Obligation("x", "a", "b", "s", 0, 10)


def test_policy_settles_only_when_cash_and_assets_available() -> None:
    result = simulate("deadline")
    assert result["settled"] == 1
    assert result["failed"] == 5


@pytest.mark.parametrize("policy", POLICIES)
def test_seed_reproducibility(policy: str) -> None:
    assert simulate(policy, 21) == simulate(policy, 21)


def test_benchmark_scenario_policy_matrix() -> None:
    result = benchmark()
    assert len(result["results"]) == 32
    assert len(result["scenarios"]) == 8

