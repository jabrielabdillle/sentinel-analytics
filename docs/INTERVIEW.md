# Interview and portfolio guide

## Thirty seconds

I built Sentinel Analytics to explore which transactions investigators should review with a limited budget. I generated and validated about 170,000 synthetic transactions, compared four models using chronological splits, and built a dashboard showing detection versus cost. The key finding was that a better ranking metric does not automatically produce better financial decisions. The public site is a free static research demo; the PostgreSQL and FastAPI services run separately.

## Two minutes

The problem is prioritizing a limited investigation queue, not simply maximizing accuracy. I adapted a versioned public simulator and generated 170,686 records. Validation quarantined three zero amounts and preserved lineage hashes. The database importer uses atomic transactions, conflict checks and reconciliation so repeating a batch cannot double count money.

I computed seven pre-event features, including rolling seven-day customer and terminal activity. Tied events share only earlier history. I compared logistic regression, random forest, XGBoost and Isolation Forest using fixed chronological partitions with seven-day gaps. XGBoost won validation average precision, so I retained it even though random forest scored slightly higher on the test set. XGBoost test AP was about 0.256 against about 6.7% fraud prevalence: useful lift in this simulator, but modest generalization and low recall at strict thresholds.

I separated model evaluation from financial policy. A validation-only threshold search with a 50-review daily cap yielded a test policy with 410 reviews, 355 fraud labels and 16.4% recall. Modeled net benefit depends on assumed recovery and costs; it is not observed savings. A simple amount-ranked baseline slightly beat risk ranking when both filled the same budget, which is a valuable result rather than something to hide.

FastAPI supports scoring, ingestion and versioned case decisions with audit history. GitHub Actions tests real PostgreSQL and Playwright workflows. The public React dashboard uses generated snapshots to stay free; its local review state is deliberately separate from persistent backend cases.

## Questions to practice

- Why not random splits? They mix future behavior into historical evaluation; rolling history and delayed outcomes make time boundaries important.
- Why AP? Fraud is imbalanced; precision-recall focuses on retrieval of the positive class. ROC-AUC and calibration remain useful complementary measures.
- Why keep XGBoost when random forest wins test AP? Test-based model selection would contaminate the evaluation. Selection was fixed on validation.
- What is not production-ready? Authentication, live feature serving, multi-user roles, durable public cases, real banking validation, automated drift alerts and cloud operations.
- What does PSI establish? Marginal distribution change under chosen bins; it cannot establish causal concept drift.
- How are duplicate amounts handled? Exact source-ID replay is a no-op. A conflicting payload raises an error and rolls back the entire transaction.
- What would improve the model? Richer legitimate pre-event information, realistic delayed outcomes, stronger baselines and another untouched future cohort. Never add simulator scenario IDs as predictors.

## Six evidence-backed XYZ bullets

Choose two relevant to the role; do not present all as separate jobs.

- Established reproducible fraud analysis across **170,683 validated transactions** by building a **Python/PostgreSQL ETL pipeline** with quarantine, transactional imports, payload conflict detection and financial reconciliation.
- Evaluated **4 ML models** on a **32,254-transaction chronological holdout**, obtaining **0.256 average precision** with validation-selected **XGBoost** through **7 pre-event features**, temporal gaps and **MLflow** experiment tracking.
- Prioritized **355 fraud-labeled transactions in 410 reviews** at **86.6% precision** by selecting a **capacity-constrained threshold on validation data** and evaluating assumed recovery and investigation costs on synthetic holdout data.
- Quantified differences among **4 financial policies** using a **50-review daily cap**, comparing amount ranking, model ranking, no review and validation-selected thresholds with integer monetary accounting.
- Implemented **5 PostgreSQL integration tests** covering replay, rollback, label availability and API audit behavior by combining **FastAPI**, optimistic version checks and transactional case history.
- Validated a **React/TypeScript dashboard** with **6 Playwright tests** across **5 viewport widths**, including exact **Python/TypeScript financial parity** on the complete test cohort.

## LinkedIn draft

Built Sentinel Analytics, an end-to-end synthetic fraud research project connecting data validation, PostgreSQL, four ML baselines, FastAPI and an interactive React dashboard. The interesting result: model ranking and financial value can disagree. I kept chronological evaluation, transparent assumptions and simple policy baselines visible instead of presenting simulated savings as real outcomes. Repository: https://github.com/jabrielabdillle/sentinel-analytics.
