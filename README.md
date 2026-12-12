# Sentinel Analytics

Which transactions should investigators review when capacity is limited and false alarms have a cost?

Sentinel Analytics is a production-inspired financial transaction monitoring project connecting reliable data pipelines, fraud models, investigation workflows, and transparent financial trade-offs. It is an educational portfolio project, not a banking service.

**Status:** Public research implementation: synthetic data pipeline, PostgreSQL ingestion, four trained models, local FastAPI investigation service, and tested React dashboard. Website publication uses GitHub Pages. This is not a production banking system.

[Public dashboard](https://jabrielabdillle.github.io/sentinel-analytics/) · [Model card](docs/MODEL_CARD.md) · [Policy results](docs/POLICY_MONITORING.md) · [Run locally](docs/OPERATIONS.md) · [Interview guide](docs/INTERVIEW.md)

Measured local benchmark: 170,683 validated records; 32,254 test transactions; validation-selected XGBoost test AP 0.255938. Four classifiers/anomaly models are compared. Financial benefits are explicitly simulated in SMU.

## Research experience

- Inspect transaction histories and model risk scores.
- Compare fraud detection models on a chronological holdout.
- Adjust thresholds, review capacity, recovery assumptions, and investigation costs.
- Trace alerts through an auditable investigation queue.
- Inspect reconciliation failures, rejected records, and data drift.

## Architecture

```mermaid
flowchart LR
  Source[Versioned data] --> ETL[Validation and reconciliation]
  ETL --> DB[(PostgreSQL)]
  DB --> Features[Point-in-time features]
  Features --> Models[Training and MLflow]
  Models --> API[FastAPI scoring]
  API --> Queue[Investigation workflow]
  Queue --> UI[React and TypeScript]
  Models --> Export[Validated snapshot exports]
  Export --> Pages[GitHub Pages demo]
  Export --> BI[Power BI datasets]
```

The backend is configured for local Docker Compose; Docker runtime is not available in the development environment. The public demo uses a generated snapshot and session-only investigation state. No paid infrastructure is used. GitHub Pages cannot run PostgreSQL or FastAPI.

## Context

Start with [agent instructions](AGENTS.md), [memory](MEMORY.md), [milestones](PLAN.md), and [progress](docs/PROGRESS.md).
See [architecture](docs/ARCHITECTURE.md), [data selection](docs/DATA.md), [evaluation](docs/EVALUATION.md), [business model](docs/BUSINESS.md), [contracts](docs/CONTRACTS.md), and [learning guide](docs/LEARNING.md).

## Foundation checks

Python 3.12 (tested with 3.12.0):

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.lock
python -m pytest -q
python -m src.sentinel.generate
python -m src.sentinel.validate
```

The default generator produced 170,686 synthetic transactions; validation accepted 170,683 and quarantined three zero amounts. These are source-generation and quality results, not model evaluation results. Full measured evidence is in [foundation validation](docs/VALIDATION.md). Code is GPL-3.0-only; see [third-party notices](NOTICE.md).
