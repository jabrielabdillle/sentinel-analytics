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

2026-12-12: PR #3 merged (9d8ad4f5d2ba73fd4df6f6b03514e64bebdc01b9), PR #4 merged (4e4f51ab0c5fb738c34473ea00bc12cec19404ef). Pages run 48938047677 succeeded. Live URL https://jabrielabdillle.github.io/sentinel-analytics/ verified in Chrome; zero-capacity policy works. CI retraining produces slightly different scores than local macOS benchmark; each snapshot has its own report and parity tests. Local reports retain their original measured results. Preparing policy/monitoring/full-scale reconciliation and final learning documentation PR.
