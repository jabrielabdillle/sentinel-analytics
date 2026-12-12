# Policies and monitoring

Run `python -m src.sentinel.analysis` after training. The checked-in report records a local run, artifact hash and source hash; regenerated artifact hashes can differ across hosts.

A 21-point threshold grid uses validation net benefit with a maximum of 50 reviews per UTC day, 50% assumed recovery, 5 SMU review cost and 10 SMU false-positive friction. The chosen threshold is approximately 0.30. Test outcomes do not select it.

On 32,254 held-out transactions, the chosen policy reviews 410, detects 355 fraud labels (86.6% precision, 16.4% recall), and models 62,070.44 SMU net benefit. This is simulated, not money saved. No-review models zero net benefit; amount-ranked top-50/day models 58,030.63 SMU; risk-ranked top-50/day models 57,782.68 SMU. The amount baseline slightly beats risk ranking on this financial objective despite detecting fewer frauds. Classification metrics alone cannot choose an operating policy. The dashboard starts at a separate illustrative 0.50 threshold.

Every policy uses the same held-out cohort and maximum daily budget; thresholds may leave review slots unused. Recovery rounds per record before summation; costs are subtracted once.

Feature and score population stability indices use training-only decile boundaries and 0.5 pseudocount smoothing. They describe marginal shifts, not proof of concept drift or automatic retraining triggers. At the final event time, 18,979 test events have labels available under the seven-day delay assumption; their AP is 0.2517. Full-holdout offline metrics assume all labels eventually arrive.
