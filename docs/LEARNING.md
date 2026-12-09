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

Final guides will add measured results, worked SQL, exercises with separate solutions, and role-specific resume bullets after validation. No result placeholders should appear as accomplishments.
