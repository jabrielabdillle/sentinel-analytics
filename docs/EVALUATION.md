# Experimental protocol

Split by chronological whole days. Reserve final period as test; select hyperparameters, thresholds, and calibration on earlier validation data only. Decide dates after data profiling, before inspecting model results. Training labels must be available by the training cutoff; use a purge gap reflecting the configured confirmation delay.

Fit preprocessors on training only. Customer/terminal identifiers are grouping keys, not categorical identity shortcuts. Strictly past rolling aggregates may use prior unlabeled events; target-derived aggregates may use only confirmations already available. Never use outcome, future balances, synthetic fraud scenario, eventual case decision, or provider risk labels as inference features.

Compare logistic regression, random forest, XGBoost, and Isolation Forest. Begin with class weights rather than oversampling the entire dataset. Any resampling is training-only. Anomaly scoring remains distinct from calibrated probability estimation.

Report average precision (explicit definition, not an ambiguously labeled trapezoidal PR area), ROC-AUC, precision/recall/F1, confusion matrices, Brier/calibration for probabilities, and capacity-constrained recall. For single-class subsets report undefined metrics as null with explanation, not zeros.

Benchmark warm and cold scoring separately, include preprocessing, batch size, hardware, repeats, p50/p95, and package versions. Do not call end-to-end API latency model latency. Bootstrap whole days for uncertainty; state its limits and dependence assumptions.

Track data manifest, seed, feature schema, split boundaries, parameters, artifacts, dependency lock, and code revision in MLflow and exported reports. Keep a simple amount-rule and no-review baseline. Explanations describe model associations, not causal fraud evidence.
