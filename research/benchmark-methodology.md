# Benchmark methodology

The CLI enumerates eight scenario labels and four obligation-ordering policies for a supplied seed. It writes one synthetic result per pair. This is a smoke benchmark matrix, not Monte Carlo evidence: it has no sample-size estimation, confidence intervals, calibration, or held-out scenario split. Three labels currently induce named effects (`fx_delay`, `ops_delay`, `ssi_error`); the remaining labels are catalogue placeholders and must not be interpreted as executed shocks.

Future learned-model evaluation should split by scenario family and seed, compare persistence/linear/nonlinear models, report state-wise error and interval calibration, and separate predictive metrics from counterfactual decision utility.

