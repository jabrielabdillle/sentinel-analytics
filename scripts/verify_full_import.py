"""Full-size import/replay proof in a disposable test schema."""
import csv
import json
import os
import uuid
from pathlib import Path
import psycopg
from psycopg import sql
from src.sentinel.database import migrate, ingest

source=Path('data/derived/transactions.csv')
with source.open() as handle:
    rows=list(csv.DictReader(handle))
expected=(len(rows),sum(int(r['amount_minor']) for r in rows))
schema='full_'+uuid.uuid4().hex
with psycopg.connect(os.environ['SENTINEL_TEST_DATABASE_URL'],autocommit=True) as conn:
    conn.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema)))
    conn.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(schema)))
    try:
        migrate(conn)
        first=ingest(conn,source,'full-scale')
        replay=ingest(conn,source,'full-scale')
        totals=conn.execute('SELECT count(*),sum(amount_minor) FROM transactions').fetchone()
        assert totals==expected
        assert first['inserted_rows']==expected[0]
        assert replay['inserted_rows']==0 and replay['replayed_rows']==expected[0]
        print(json.dumps(dict(rows=totals[0],amount_minor=int(totals[1]),replayed=replay['replayed_rows'],source_sha256=first['source_sha256'])))
    finally:
        conn.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(schema)))
