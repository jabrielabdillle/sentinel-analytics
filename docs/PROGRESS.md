# Development progress

## 2026-12-04 — Foundation

- Reviewed existing portfolio READMEs and presented plan; user approved.
- Created local project context and contracts.
- Selected pinned public GPL-3.0 simulator, preserved attribution/license, adapted six reviewed functions. Existing raw dataset is not redistributed.
- Chrome requires GitHub sign-in before repository creation; user notified. No remote repository/PR exists yet.
- Docker unavailable locally; no PostgreSQL integration result claimed.
- Implemented capacity-constrained financial policy, strict validation, quarantine, source-ID conflict rejection, and deterministic generation.
- `.venv/bin/python -m pytest -q`: 14 passed, 14 parameter subtests passed, six upstream pandas deprecation warnings.
- Full generation: 170,686 rows; validation accepted 170,683 and quarantined three zero amounts. Provenance manifest and quality report generated; evidence in docs/VALIDATION.md.

## Outstanding

Complete M0 repository publication and CI once GitHub sign-in is restored. Then follow M1–M6 in PLAN.md. No remote commit, PR, merge or deployment exists yet. Record actual links/SHAs when available.

## 2026-12-07 — PostgreSQL implementation prepared

- Rechecked GitHub: repository search has no Sentinel result; Chrome still requires sign-in. User asked to authenticate in the open tab.
- Added PostgreSQL schema, indexes, immutable transaction/label separation, and batch audit totals.
- Added atomic importer with a transaction-scoped advisory lock, content conflicts, repeat-batch validation, configurable label delay, and count/amount reconciliation.
- Added three PostgreSQL integration tests and a GitHub Actions PostgreSQL service job. These require actual database execution before M1 can be marked complete.
- Added loopback-only Compose PostgreSQL service and analytical SQL.
- No remote commits/PRs or deployment yet. Continue publication after sign-in; do not treat written integration tests as passed.

## 2026-12-09 — Publication

Public repository created and 31 files uploaded in PR #1. Initial head 245e201e895ba19833db7be5aae252038b57dffe. Local suite: 14 passed, 3 database tests skipped; awaiting GitHub PostgreSQL service execution. Fixed migration path before publishing.

2026-12-09: PR #1 checks passed on head 0950da01cc362f556752b9770262cfeb7cabb87c. Run 48344951781 completed unit and PostgreSQL jobs successfully, including three real PostgreSQL integration tests. Earlier service quoting failure fixed. PR merge requested after successful checks.

## 2026-12-11 — Models and backend

PR #2 merged at 3659b694fc1bab293ed297fb83242cb4402c94e6 after successful unit/PostgreSQL Actions checks. Four models trained with MLflow; selected XGBoost test AP 0.255938 on 32,254 chronological holdout transactions. Backend API and audit workflow prepared with real-database tests. Five browser tests passed locally; website deployment remains pending.

## 2026-12-12 — Live publication

PR #3 merged after real PostgreSQL API checks. PR #4 merged after unit, PostgreSQL and six browser checks. Main Pages run 48938047677 succeeded; live dashboard and zero-capacity control verified in Chrome. Desktop/mobile screenshots are in local artifacts. Public site: https://jabrielabdillle.github.io/sentinel-analytics/.

The CI-trained snapshot differs slightly from the local macOS benchmark (e.g. 380 vs 379 default review candidates). Each run exports matching scores/report; Python/browser parity is checked on that run. Reported local policy results are not claimed to be identical to every retraining.
