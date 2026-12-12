# Learning roadmap

## Data engineering
Understand immutable facts, primary/foreign keys, transactions, upserts versus conflict detection, indexes, and count/amount reconciliation. Exercise: explain why ON CONFLICT DO NOTHING alone can hide changed transaction amounts. Write a daily count and amount query and reconcile it with a Python aggregate.

## Python
Study dataclasses, type hints, Decimal versus binary float, generators for replay, exception handling, context managers for transactions, and tests around boundary values. Exercise: create a failing fixture for a duplicate source ID with a changed amount.

## Machine learning
Learn logistic odds, tree ensembles, anomaly scores, class imbalance, temporal leakage, calibration, precision-recall trade-offs, and train/validation/test responsibilities. Exercise: explain why a high ROC-AUC does not imply a manageable investigation queue.

## Financial analytics
Distinguish fraud exposure, residual loss, recoverable amounts, investigator effort, customer friction, and realized savings. Exercise: calculate the cost of reviewing 20 transactions with 3 true frauds under stated assumptions, then reduce recovery to 50%.

## Interview explanations
Why PostgreSQL? It models immutable transactions, versioned predictions, and auditable case state with constraints and transactional updates.
Why chronological splits? Deployment predicts future events using only information already available.
Why a static demo? It provides free reliable public exploration; local services demonstrate backend behavior separately.
Why not claim actual savings? Dataset outcomes and recovery assumptions do not establish counterfactual real-world financial impact.

See INTERVIEW.md for measured pitches and six role-specific bullets. See POLICY_MONITORING.md for actual financial comparisons.

## Worked exercise

Twenty reviews include three true frauds of 100 SMU each. At 50% recovery, 5 SMU review cost and 10 SMU false-positive friction, prevented loss is 150 SMU; costs are 100 + 170 = 270 SMU; net benefit is -120 SMU. A positive fraud count does not imply a beneficial policy.

## SQL exercise and solution

Question: reconcile daily transaction counts and amounts without multiplying rows through a label or case join.

```sql
SELECT occurred_at::date AS day, currency,
       count(*) AS transactions, sum(amount_minor) AS amount_minor
FROM transactions
GROUP BY occurred_at::date, currency
ORDER BY day, currency;
```

Set the database session timezone to UTC for canonical daily groups. Compare sums with the accepted CSV, not the quarantined raw input. Joining multiple case events before aggregation would duplicate transaction amounts.

## Suggested progression

1. Run the fixture tests and change one amount to trigger rollback.
2. Explain the same-timestamp feature test and why current events are excluded.
3. Reproduce the four-model benchmark and identify the validation/test ranking reversal.
4. Recalculate the policy exercise by hand; reproduce it using policy.py.
5. Run the monitoring report and explain which labels are excluded as unavailable.
6. Walk through a case version conflict and demonstrate browser session-only behavior.

