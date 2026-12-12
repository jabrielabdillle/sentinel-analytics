# Milestones and acceptance gates

## M0 — Blueprint and reproducibility foundation
Create public repository, context, contracts, architecture, data shortlist, test workflow, dependency feasibility checks. Verify data rights and a pinned source before completing M0. Publish context PR and merge after checks.

## M1 — Data engineering
Acquire a credible public dataset or reproducibly generate from an appropriately licensed public simulator. Target at least 100,000 transactions, subject to resource measurements, not a claimed achievement. Store provenance hashes and schema. Implement PostgreSQL migrations, quarantine, duplicates/conflicts, transactional ingestion, batch audit, reconciliation, and analytical SQL. Pass integration tests on PostgreSQL; repeat an import without changing totals.

## M2 — Models and evaluation
Implement pre-event historical features and delayed-label availability. Chronological train/validation/test with a purge gap appropriate to label delay. Compare logistic, random forest, XGBoost, Isolation Forest, and transparent policy baselines. Record MLflow experiments, calibration, AP/ROC-AUC, precision/recall/F1, confusion matrices, latency, and uncertainty. Isolation Forest anomaly scores are not probabilities. Explain predictions with a validated method and limitations. No minimum accuracy promise.

## M3 — Financial decision policies
Evaluate review/no-review policy, amount and risk ranking, capacity-constrained selection, threshold trade-offs, costs, recovery assumptions, and simulated net benefit. Tune only on validation. Compare all policies on identical cohorts and budgets. Tests must catch cost double counting and mismatched currencies.

## M4 — Backend and orchestration
FastAPI health/ingest/score/search/case endpoints, optimistic case updates and audit log, versioned model loading, replay producer, Compose services, and Airflow DAG for validated pipeline steps. Verify retries, migrations, rollbacks, and concurrency behavior. Add data/score drift and delayed-label performance reports.

## M5 — Dashboard
React/TypeScript executive overview, investigations, transaction detail, model evaluation, threshold/capacity lab, data quality. Taste/Emil design workflow and Playwright. Test empty/loading/error states, keyboard access, small screens, pagination, downloads, and parity with Python cost outputs. Separate snapshot and live-backend modes clearly.

## M6 — Publication and learning
Deploy free Pages demo and verify live flows. Produce screenshots, SQL/CSV star-schema exports, DAX and Power BI setup (PBIX only if actually supported and validated), Azure cost/deployment assessment, operations runbook, teaching exercises, interview questions, 6 evidence-backed resume bullets, LinkedIn draft, 30-second and 2-minute pitches. No unmeasured accomplishments.

Every milestone ends with a commit, PR, required checks, and merge to main. Record links and SHAs in docs/PROGRESS.md. A blocked external action does not stop independent local work.

## Current delivery status — 2026-12-12

M0 and the core M1/M2 implementations are merged. M3 policy comparisons and M4 descriptive monitoring are implemented with measured local reports; full-size PostgreSQL replay is being added to CI. Core M4 API/audit tests passed real PostgreSQL. M5 dashboard merged after Python, PostgreSQL and six browser checks; Pages deployment is running. M6 interview/learning/BI guidance is prepared.

Explicit scope limits: optional Airflow DAG and Docker runtime are not locally validated; no PBIX is claimed; Azure is an assessment only; no authenticated public backend or automatic drift alerts. Model artifacts are hash-versioned and tracked with MLflow, without an automated promotion service.
