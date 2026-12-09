# Data and API contracts

Transaction: source_id (nonempty string), occurred_at (UTC timestamp), customer_id, terminal_id, amount_minor (positive integer), currency (explicit code/unit), source_batch_id, payload_hash. Reject missing/invalid identifiers and nonfinite or fractional minor units. Refunds require a separate modeled event type; do not treat them as ordinary purchases.

Label: source_id, is_fraud (boolean), available_at (UTC), source. Labels are not accepted as inference features. Synthetic scenario labels are retained solely for diagnostics.

Feature snapshot: source_id, as_of, feature_schema_version, historical counts/amounts and availability-qualified label aggregates. Tied timestamps must not consume each other's future information; define deterministic ordering or aggregate strictly earlier timestamps.

Prediction: source_id, model_version, scored_at, score, score_kind (probability or anomaly), feature_version, latency_ms. Probability bounds [0,1]; anomaly values are never displayed as percent chance.

Case: case_id, source_id, status (open/in_review/closed), decision (unresolved/fraud/legitimate), version, updated_at. Audit events preserve prior/new state, actor, and reason. Ingestion retry returns prior result for identical payload; conflicting payload returns conflict.

Proposed endpoints: GET /health, POST /transactions, POST /score, GET /transactions with bounded filters/cursor, GET /transactions/{id}, GET /cases, PATCH /cases/{id} with expected_version, GET /metrics. These are planned contracts until implemented and tested.
