# Model card — chronological experiment v1

This is a synthetic fraud benchmark, not a deployed banking classifier. XGBoost was selected by validation average precision (0.24710), narrowly ahead of random forest (0.24658). On test, random forest AP (0.25655) is slightly higher than XGBoost (0.25594). Selection is preserved rather than retuned against test.

Train: 85,287 records, Jan 1–Feb 14. Validation: 26,414 records, Feb 22–Mar 7. Test: 32,254 records, Mar 15–31. Seven-day gaps accommodate the simulated seven-day confirmation delay. Gap events may contribute unlabeled historical activity but never fitting labels. Features do not use fraud labels, scenario IDs, identities as predictors, or current/future events. Tied timestamps share strictly earlier history.

Features: amount, cyclical hour, previous-seven-day customer count and mean amount, amount-to-historical-mean ratio, terminal count. Fixed model configurations are in src/sentinel/train.py. Random seeds are 42. No test tuning or automated deployment is performed.

| Model | Test AP | ROC-AUC | F1 at validation threshold |
|---|---:|---:|---:|
| Logistic regression |0.24000|0.59440|0.23953|
| Random forest |0.25655|0.60463|0.26394|
| XGBoost |0.25594|0.60439|0.23490|
| Isolation Forest |0.21509|0.57560|0.22378|

Average precision is sklearn's non-interpolated AP, not trapezoidal PR area. Test fraud prevalence is 2,164/32,254, approximately 6.71%. Metrics are modest: these features do not directly observe terminal compromise. Class-weighted logistic/forest scores are not assumed calibrated. XGBoost's Brier score is 0.05427; occupied reliability bins are exported. Isolation Forest scores are anomalies, never probabilities.

The selected model's AP day-block bootstrap interval is [0.24088,0.26661], 100 draws with seed 42. This is conditional on a fixed model and does not capture retraining uncertainty or real-world domain shift. Global explanation uses validation permutation importance (3 repeats), not causal explanations or personalized fraud reasons.

Latency is warm 256-row batch prediction including preprocessing, 20 repeats on the recorded local platform. It excludes HTTP/database time and is not a production SLA. Detailed values, thresholds, confusion matrices, and financial assumptions are in reports/benchmark.json. All financial benefits are conditional simulations.

MLflow uses a local SQLite tracking store and logs run configuration, metrics, evaluation JSON and fitted artifacts. Reproduction: generate, validate, then `python -m src.sentinel.train`. On macOS without Homebrew libomp, set DYLD_LIBRARY_PATH to the scikit-learn wheel's .dylibs directory (see docs/OPERATIONS.md). Only trusted locally created joblib files are loaded.
