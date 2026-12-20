"""Action-conditioned, one-step ensemble transition model for synthetic trajectories."""

from __future__ import annotations

from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from posttrade.model import POLICIES, SCENARIOS, simulate

TARGETS = ("cash_a", "cash_b", "cash_c", "securities_a", "securities_b", "pending",
           "settled_count", "failed_count", "credit_used")
SCALES = np.array([1000, 1000, 1000, 50, 50, 12, 12, 12, 1000], dtype=float)
FLOAT = NDArray[np.float64]
FEATURE_NAMES = (
    "intercept", "time_scaled", "cash_a_scaled", "cash_b_scaled", "cash_c_scaled",
    "securities_a_scaled", "securities_b_scaled", "pending_scaled", "settled_scaled",
    "failed_scaled", "credit_used_scaled",
    *(f"scenario:{scenario}" for scenario in SCENARIOS),
    *(f"policy:{policy}" for policy in POLICIES),
    *(f"scenario-policy:{scenario}:{policy}" for scenario in SCENARIOS for policy in POLICIES),
    *(f"state-policy:{name}:{policy}" for name in ("time", "cash_a", "cash_b", "cash_c", "securities_a", "securities_b", "pending", "settled_count", "failed_count", "credit_used") for policy in POLICIES),
)


def _feature(state: dict[str, float | int], scenario: str, policy: str) -> FLOAT:
    continuous = np.array([
        float(state["time"]) / 10,
        float(state["cash_a"]) / 1000, float(state["cash_b"]) / 1000, float(state["cash_c"]) / 1000,
        float(state["securities_a"]) / 50, float(state["securities_b"]) / 50,
        float(state["pending"]) / 12, float(state["settled_count"]) / 12,
        float(state["failed_count"]) / 12, float(state["credit_used"]) / 1000,
    ], dtype=float)
    scenario_vector = np.array([float(item == scenario) for item in SCENARIOS], dtype=float)
    policy_vector = np.array([float(item == policy) for item in POLICIES], dtype=float)
    interaction = np.outer(scenario_vector, policy_vector).ravel()
    state_action = np.outer(continuous, policy_vector).ravel()
    return cast(FLOAT, np.asarray(np.concatenate(([1.0], continuous, scenario_vector, policy_vector, interaction, state_action)), dtype=np.float64))


def _target(state: dict[str, float | int]) -> FLOAT:
    return np.array([float(state[name]) / scale for name, scale in zip(TARGETS, SCALES, strict=True)])


def _dataset(seeds: range) -> tuple[FLOAT, FLOAT, list[tuple[int, str, str, int]]]:
    inputs: list[FLOAT] = []
    outputs: list[FLOAT] = []
    keys: list[tuple[int, str, str, int]] = []
    for seed in seeds:
        for scenario in SCENARIOS:
            for policy in POLICIES:
                run = simulate(policy, seed, scenario)
                states = run["trajectory"]
                for index in range(len(states) - 1):
                    inputs.append(_feature(states[index], scenario, policy))
                    outputs.append(_target(states[index + 1]))
                    keys.append((seed, scenario, policy, index + 1))
    return np.vstack(inputs), np.vstack(outputs), keys


def _fit(x: FLOAT, y: FLOAT) -> FLOAT:
    penalty = np.eye(x.shape[1], dtype=float) * 1e-4
    penalty[0, 0] = 0
    return cast(FLOAT, np.linalg.solve(x.T @ x + penalty, x.T @ y))


def _mae(actual: FLOAT, predicted: FLOAT) -> list[float]:
    return cast(list[float], np.mean(np.abs(actual - predicted), axis=0).tolist())


def _rff(x: FLOAT, frequencies: FLOAT, phases: FLOAT) -> FLOAT:
    return cast(FLOAT, np.asarray(np.concatenate((x, np.sqrt(2 / frequencies.shape[1])
                                                  * np.cos(x @ frequencies + phases)), axis=1), dtype=np.float64))


def train_evaluate(train_count: int = 24, calibration_count: int = 8, test_count: int = 8,
                   ensemble_size: int = 9) -> dict[str, Any]:
    """Train, conformal-calibrate, then evaluate on disjoint contiguous seed groups."""
    if min(train_count, calibration_count, test_count) < 2 or ensemble_size < 3:
        raise ValueError("use at least two seeds per split and three ensemble members")
    train_x, train_y, _ = _dataset(range(train_count))
    cal_x, cal_y, _ = _dataset(range(100, 100 + calibration_count))
    test_x, test_y, test_keys = _dataset(range(200, 200 + test_count))
    rng = np.random.default_rng(4107)
    linear_weights = _fit(train_x, train_y)
    linear_test = test_x @ linear_weights
    feature_rng = np.random.default_rng(2601)
    frequencies = feature_rng.normal(0, 1.25 / np.sqrt(train_x.shape[1]), (train_x.shape[1], 128))
    phases = feature_rng.uniform(0, 2 * np.pi, size=128)
    nonlinear_train = _rff(train_x, frequencies, phases)
    nonlinear_cal = _rff(cal_x, frequencies, phases)
    nonlinear_test = _rff(test_x, frequencies, phases)
    models = []
    for _ in range(ensemble_size):
        sampled = rng.integers(0, len(train_x), len(train_x))
        models.append(_fit(nonlinear_train[sampled], train_y[sampled]))
    cal_predictions = np.stack([nonlinear_cal @ model for model in models])
    cal_mean = np.mean(cal_predictions, axis=0)
    residuals = np.abs(cal_y - cal_mean)
    radii = np.quantile(residuals, 0.9, axis=0, method="higher")
    test_predictions = np.stack([nonlinear_test @ model for model in models])
    prediction = np.mean(test_predictions, axis=0)
    epistemic_sd = np.std(test_predictions, axis=0, ddof=1)
    persistence = np.repeat(np.mean(train_y, axis=0, keepdims=True), len(test_y), axis=0)
    lower = prediction - radii
    upper = prediction + radii
    coverage = np.mean((test_y >= lower) & (test_y <= upper), axis=0)
    scales = SCALES
    rows = []
    for idx, key in enumerate(test_keys):
        values: dict[str, Any] = {name: float(value) for name, value in zip(TARGETS, prediction[idx] * scales, strict=True)}
        for target_index, (name, scale) in enumerate(zip(TARGETS, scales, strict=True)):
            values[f"actual_{name}"] = float(test_y[idx, target_index] * scale)
            values[f"interval_low_{name}"] = float(lower[idx, target_index] * scale)
            values[f"interval_high_{name}"] = float(upper[idx, target_index] * scale)
            values[f"epistemic_sd_{name}"] = float(epistemic_sd[idx, target_index] * scale)
        values.update({"seed": key[0], "scenario": key[1], "policy": key[2], "step": key[3],
                       "epistemic_sd_mean": float(np.mean(epistemic_sd[idx] * scales)),
                       "interval_coverage": float(np.mean((test_y[idx] >= lower[idx]) & (test_y[idx] <= upper[idx])))})
        rows.append(values)
    rollouts: list[dict[str, Any]] = []
    for scenario in SCENARIOS:
        for policy in POLICIES:
            current = simulate(policy, 200, scenario)["trajectory"][0]
            for horizon in range(1, 6):
                vector = _rff(_feature(current, scenario, policy)[None, :], frequencies, phases)[0]
                samples = np.stack([vector @ model for model in models])
                mean = np.mean(samples, axis=0)
                next_state: dict[str, Any] = {name: float(np.clip(value * scale, 0, None))
                                              for name, value, scale in zip(TARGETS, mean, scales, strict=True)}
                next_state.update({"time": int(current["time"]) + 1, "scenario": scenario,
                                   "policy": policy, "horizon": horizon,
                                   "ensemble_sd_mean": float(np.mean(np.std(samples, axis=0, ddof=1) * scales))})
                rollouts.append(next_state)
                current = next_state
    return {
        "method": "action-conditioned random Fourier feature ridge ensemble with split-conformal marginal intervals",
        "base_feature_names": list(FEATURE_NAMES), "nonlinear_feature_count": frequencies.shape[1],
        "rff_frequencies": frequencies.tolist(), "rff_phases": phases.tolist(),
        "ensemble_coefficients": [model.tolist() for model in models],
        "target_variables": list(TARGETS), "train_seed_range": [0, train_count - 1],
        "calibration_seed_range": [100, 99 + calibration_count],
        "test_seed_range": [200, 199 + test_count],
        "train_transitions": len(train_y), "calibration_transitions": len(cal_y),
        "test_transitions": len(test_y), "ensemble_size": ensemble_size,
        "mae_model_normalized": _mae(test_y, prediction),
        "mae_linear_normalized": _mae(test_y, linear_test),
        "mae_persistence_normalized": _mae(test_y, persistence),
        "interval_coverage_by_target": coverage.tolist(),
        "interval_nominal_coverage": 0.9,
        "counterfactual_rollout_horizon": 5,
        "counterfactual_rollouts": rollouts,
        "predictions": rows,
    }
