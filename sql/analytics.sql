-- Transaction volume and exposure are separate from recovered losses.
SELECT date_trunc('day', t.occurred_at AT TIME ZONE 'UTC') AS utc_day,
       currency, count(*) AS transactions,
       sum(amount_minor) AS amount_minor,
       count(*) FILTER (WHERE l.is_fraud) AS latent_fraud_count,
       coalesce(sum(amount_minor) FILTER (WHERE l.is_fraud), 0) AS latent_fraud_exposure_minor
FROM transactions t JOIN transaction_labels l USING (source_id)
GROUP BY 1, 2 ORDER BY 1, 2;

-- Reconcile persisted inserts against their ingestion batch.
SELECT b.batch_id, b.inserted_rows, count(t.source_id) AS actual_rows,
       b.inserted_amount_minor, coalesce(sum(t.amount_minor), 0) AS actual_amount_minor
FROM ingestion_batches b LEFT JOIN transactions t USING (batch_id)
GROUP BY b.batch_id
HAVING b.inserted_rows <> count(t.source_id)
    OR b.inserted_amount_minor <> coalesce(sum(t.amount_minor), 0);
