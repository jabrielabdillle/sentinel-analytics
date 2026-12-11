# Project memory

Updated 2026-12-11. Public repository: https://github.com/jabrielabdillle/sentinel-analytics.
User authorizes public publication, milestone PRs and merges after checks, and free hosting only.

PR #1 foundation and PostgreSQL ingestion merged at d8816d96eb24a24c544f99815598eeba82e34831; real PostgreSQL tests passed in Actions.
PR #2 chronological model comparison merged at 3659b694fc1bab293ed297fb83242cb4402c94e6 after successful checks.
170,686 synthetic records generated; 170,683 accepted. XGBoost selected using validation AP; test AP 0.255938. See reports/benchmark.json and docs/MODEL_CARD.md.

Backend API, audit cases, replay, Compose and optional Airflow DAG prepared next. Docker is unavailable locally; PostgreSQL tests run in GitHub Actions. Airflow reference is not runtime validated.
Dashboard local Playwright suite passed all five tests, including responsive layouts. Screenshots inspected. Dashboard not yet published; GitHub Pages is still outstanding.
Use Taste/Emil design instructions; actual skills restored under /private/tmp/sentinel-skills. Do not claim all design gates passed.

Local directory has no Git checkout; publish via GitHub Git object connector. Python .venv, Node /private/tmp/node-v22.14.0-darwin-arm64/bin. XGBoost on macOS needs sklearn/.dylibs in DYLD_LIBRARY_PATH.
Complete remaining PLAN.md gates and documentation; do not label synthetic financial gains as observed savings. Never upload data/raw, artifacts, credentials or node_modules.
