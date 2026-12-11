"""Atomic PostgreSQL import with replay/conflict checks and audit totals."""
import argparse
import csv
import hashlib
import json
import os
from datetime import datetime, timedelta
from pathlib import Path

import psycopg
from .validate import canonicalize

ROOT = Path(__file__).resolve().parents[2]


def migrate(connection):
    with connection.transaction():
        for migration in sorted((ROOT / 'sql').glob('[0-9]*.sql')):
            connection.execute(migration.read_text())


def ingest(connection, source: Path, batch_id: str, label_delay_days=7):
    if not batch_id.strip() or type(label_delay_days) is not int or label_delay_days < 0:
        raise ValueError('nonempty batch ID and nonnegative integer label delay required')
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    with source.open(newline='') as handle:
        rows = [canonicalize(row) for row in csv.DictReader(handle)]
    if len({r['source_id'] for r in rows}) != len(rows):
        raise ValueError('validated import must contain unique source IDs')
    if len({r['currency'] for r in rows}) > 1:
        raise ValueError('import one currency at a time')
    inserted = replayed = total = 0
    with connection.transaction():
        # Serialize this importer, including different batches with shared IDs.
        # All comparisons and writes then see a stable committed database.
        connection.execute('SELECT pg_advisory_xact_lock(732019426)')
        previous = connection.execute('SELECT source_sha256 FROM ingestion_batches WHERE batch_id=%s', (batch_id,)).fetchone()
        if previous:
            if previous[0] != digest:
                raise ValueError('batch ID reused with changed source bytes')
            # Continue checking hashes: a changed label-delay configuration is
            # a conflict even when the CSV itself is unchanged.
        else:
            connection.execute('INSERT INTO ingestion_batches VALUES (%s,%s,DEFAULT,%s,0,%s,0)', (batch_id, digest, len(rows), len(rows)))
        for row in rows:
            available = datetime.fromisoformat(row['occurred_at']) + timedelta(days=label_delay_days)
            payload = dict(row, available_at=available.isoformat())
            payload_hash = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
            old = connection.execute('SELECT payload_hash FROM transactions WHERE source_id=%s', (row['source_id'],)).fetchone()
            if old:
                if old[0] != payload_hash:
                    raise ValueError(f"conflicting source ID: {row['source_id']}")
                replayed += 1
                continue
            if previous:
                raise ValueError('previously imported batch has missing transactions')
            connection.execute('INSERT INTO transactions VALUES (%s,%s,%s,%s,%s,%s,%s,%s)', (row['source_id'],row['occurred_at'],row['customer_id'],row['terminal_id'],row['amount_minor'],row['currency'],payload_hash,batch_id))
            connection.execute('INSERT INTO transaction_labels VALUES (%s,%s,%s,%s)', (row['source_id'],bool(row['is_fraud']),row['scenario'],available))
            inserted += 1
            total += row['amount_minor']
        if not previous:
            connection.execute('UPDATE ingestion_batches SET inserted_rows=%s,replayed_rows=%s,inserted_amount_minor=%s WHERE batch_id=%s', (inserted,replayed,total,batch_id))
        actual = connection.execute('SELECT count(*),coalesce(sum(amount_minor),0) FROM transactions WHERE batch_id=%s', (batch_id,)).fetchone()
        audit = connection.execute('SELECT inserted_rows,inserted_amount_minor FROM ingestion_batches WHERE batch_id=%s', (batch_id,)).fetchone()
        if actual != audit:
            raise RuntimeError('database reconciliation failed')
    return {'inserted_rows': inserted, 'replayed_rows': replayed, 'inserted_amount_minor': total, 'source_sha256': digest}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=Path('data/derived/transactions.csv'))
    parser.add_argument('--batch-id', required=True)
    args = parser.parse_args()
    # Never log the connection string; it may contain credentials.
    with psycopg.connect(os.environ['DATABASE_URL']) as conn:
        migrate(conn)
        print(json.dumps(ingest(conn, args.source, args.batch_id), indent=2))
