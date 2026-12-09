# Agent instructions

Read README.md, MEMORY.md, PLAN.md, and docs/PROGRESS.md before working. Update progress and memory at each handoff. User approval covers public GitHub publication and merging milestone PRs after required checks. No paid resources are authorized.

## Working rules

- Implement milestones in dependency order; use a branch, commit, and PR for each milestone. Merge only after relevant checks pass and inspect the actual merged result.
- Never claim intended components are implemented, skipped tests passed, synthetic records are real bank records, or modeled savings are observed savings.
- Persist measured results with source hashes, configuration, seed, software versions, code revision, and split dates.
- Keep raw labels and scenario identifiers out of scoring features. All rolling features must exclude the current and future events; delayed labels require availability timestamps.
- Choose models and operating thresholds on validation only. Preserve test results even when they disappoint.
- Money uses integer minor units and an explicit currency/unit. No implicit currency conversion or mixing.
- Ingestion is transactional and idempotent. Identical replay is a no-op; conflicting reuse of a source ID is an error, never a silent overwrite.
- Do not publish credentials, private user material, downloaded executable pickle files, or datasets with unverified redistribution terms.
- Dashboard copy must distinguish source labels, investigator decisions, model alerts, and simulated outcomes.
- Use parameterized SQL, request validation, bounded pagination, and explicit error responses.
- Use Taste and Emil skills for frontend work if available; locate and read them first. Test critical flows with Playwright. Do not invent skill compliance when unavailable.
- Keep deployments free. Azure assessment is documentation until an actually free deployment is verified. No trial-dependent always-on services by default.
- Power BI export files and DAX are distinct from a tested PBIX. Do not claim a working report without opening and validating it in supported tooling.

## Completion evidence

Tests must cover leakage boundaries, duplicate/conflict handling, count/amount reconciliation, fixed financial fixtures, PostgreSQL rollback, API idempotency, and browser workflows. Record environmental blockers plainly. Never mark an entire milestone complete because only documentation exists.
