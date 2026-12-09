# Foundation evidence — 2026-12-04

Local commands:

```sh
.venv/bin/python -m pytest -q
.venv/bin/python -m src.sentinel.generate
.venv/bin/python -m src.sentinel.validate
```

14 tests passed, including 14 parameter subtests. Coverage: hand-calculated costs; daily UTC capacity; stable score ties; label-independent selection; zero capacity; per-transaction rounding; empty cohorts; invalid inputs; duplicate/mixed-currency rejection; quarantine reconciliation; conflicting source IDs; equivalent timezone normalization; repeated seeded generation yielding identical CSV hashes.

Six pandas deprecation warnings originate from upstream inplace calls. Dependencies are locked; these calls still work in the tested version. They should be modernized before a future pandas major upgrade. No PostgreSQL, API, model, or browser tests have run yet.

Full generation: 170,686 rows, 10,068 synthetic fraud labels, 960,646,092 SMU minor units. Source CSV SHA-256: `5176b306d990e4de7a3991bf16098722fa02f2f41e16d8ef878b4bc930f14646`.

Validation: 170,683 accepted, 0 duplicate, 3 rejected (zero amounts), 960,646,092 accepted SMU minor units. Row reconciliation passes. Accepted amount equals raw amount in this run because all quarantined amounts are zero; general malformed amounts are not silently assigned zero. Raw labels are simulated ground truth, not investigations.

Environment: Python 3.12.0, NumPy 2.5.5, pandas 3.1.2. Full dependency versions in requirements.lock. Generated data is ignored by Git; reproducible commands create data/raw and data/derived. Source configuration and generator hash are in generated manifest.json.

Publication pending GitHub authentication. No remote CI result, repository URL, PR merge, or deployment is asserted by this evidence.
