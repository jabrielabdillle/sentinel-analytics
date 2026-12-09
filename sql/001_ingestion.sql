CREATE TABLE IF NOT EXISTS ingestion_batches (
    batch_id text PRIMARY KEY,
    source_sha256 text NOT NULL CHECK (length(source_sha256) = 64),
    imported_at timestamptz NOT NULL DEFAULT now(),
    input_rows bigint NOT NULL CHECK (input_rows >= 0),
    inserted_rows bigint NOT NULL CHECK (inserted_rows >= 0),
    replayed_rows bigint NOT NULL CHECK (replayed_rows >= 0),
    inserted_amount_minor numeric(30,0) NOT NULL,
    CHECK (input_rows = inserted_rows + replayed_rows)
);
CREATE TABLE IF NOT EXISTS transactions (
    source_id text PRIMARY KEY,
    occurred_at timestamptz NOT NULL,
    customer_id text NOT NULL,
    terminal_id text NOT NULL,
    amount_minor bigint NOT NULL CHECK (amount_minor > 0),
    currency text NOT NULL,
    payload_hash text NOT NULL CHECK (length(payload_hash) = 64),
    batch_id text NOT NULL REFERENCES ingestion_batches(batch_id)
);
CREATE INDEX IF NOT EXISTS transactions_customer_time ON transactions(customer_id, occurred_at);
CREATE INDEX IF NOT EXISTS transactions_terminal_time ON transactions(terminal_id, occurred_at);
CREATE TABLE IF NOT EXISTS transaction_labels (
    source_id text PRIMARY KEY REFERENCES transactions(source_id),
    is_fraud boolean NOT NULL,
    scenario smallint NOT NULL CHECK (scenario BETWEEN 0 AND 3),
    available_at timestamptz NOT NULL,
    CHECK (is_fraud = (scenario > 0))
);
