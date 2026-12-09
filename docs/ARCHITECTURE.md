# Architecture and deployment boundary

Python package `src/sentinel` owns validation, ETL, feature computation, modeling, policy simulation, and API services. SQL migrations own database structure. React/TypeScript is the dashboard. Unit tests are fast and deterministic; integration tests use real PostgreSQL. Playwright exercises the built frontend.

PostgreSQL entities: ingestion_batches, transactions, transaction_labels (label and availability time), feature_snapshots, model_versions, predictions, investigation_cases, case_events, quality_results. Transactions are immutable source facts; corrections are explicit versioned events. Predictions reference model and feature versions. Cases track analyst decisions separately from source truth.

Airflow calls the same tested Python functions as the CLI. It schedules acquisition → validation → import → features → evaluation/export; it does not duplicate business logic. MLflow records experiments and artifacts; selecting a registry version is an explicit operation, not an automatic deployment on a better test score.

The API scores only validated pre-event features, stores model version and latency, and exposes bounded search and case operations. Local development is bound to loopback. An internet backend would require authentication, authorization, rate limiting, and operational review; public write access is not part of the Pages demo.

The free static demo exports a bounded transaction sample plus full-cohort aggregates/curves, so the browser never silently extrapolates sample counts to the entire dataset. Browser investigation edits are local simulation state, not persistent shared cases. Downloads include provenance and cohort identifiers.

Docker Compose will run PostgreSQL/API with optional MLflow/Airflow profiles to avoid requiring every service for basic usage. Azure is an assessed alternative, not a promised free runtime.
