# PostgreSQL operations

Install Docker through its official distribution if needed. This environment currently has no Docker executable, so local database execution has not been verified.

Set POSTGRES_PASSWORD to a local development password, then run `docker compose up -d postgres`. Set DATABASE_URL to the matching PostgreSQL connection string for database sentinel, user sentinel, localhost port 5432. Do not commit the password or connection string.

Run `python -m src.sentinel.database --batch-id handbook-v1` after generation and validation. Repeating the command verifies identical payloads without inserting duplicates. A changed payload or label-delay configuration for an existing source ID fails and rolls back the whole transaction. Batch hashes refer to the validated CSV bytes. Labels become available seven days after the event by default; this is a simulation assumption.

For integration tests set SENTINEL_TEST_DATABASE_URL to a disposable test database and run `python -m pytest tests/test_postgres.py -q`. Each test creates a unique schema and removes that test schema afterward. Never point this test URL at production. Without the variable these tests are explicitly skipped, not passed.

SQL analytics in sql/analytics.sql reports daily synthetic exposure and batch reconciliation discrepancies. Import transactions are serialized with an advisory lock for correctness; this is not a high-throughput streaming architecture. Per-row SQL is intentionally simple and should be profiled before scale claims. A later optimization can use staged COPY while retaining the same conflict and reconciliation contracts.
