"""Requires a disposable PostgreSQL database; never a production database."""
import csv
import os
from pathlib import Path
import tempfile
import uuid

import psycopg
import pytest
from psycopg import sql
from src.sentinel.database import migrate, ingest
from src.sentinel.validate import FIELDS


@pytest.fixture
def db():
    url = os.getenv('SENTINEL_TEST_DATABASE_URL')
    if not url:
        pytest.skip('SENTINEL_TEST_DATABASE_URL not set; PostgreSQL not tested')
    schema = 'test_' + uuid.uuid4().hex
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema)))
        conn.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(schema)))
        try:
            migrate(conn)
            yield conn
        finally:
            conn.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(schema)))


def write(path, ids=('a', 'b'), amount='100'):
    with path.open('w', newline='') as handle:
        w = csv.DictWriter(handle, fieldnames=FIELDS)
        w.writeheader()
        for source_id in ids:
            w.writerow(dict(source_id=source_id, occurred_at='2025-01-01T12:00:00+00:00', customer_id='c', terminal_id='t', amount_minor=amount, currency='SMU', is_fraud='0', scenario='0'))


def test_replay_and_reconciliation(db, tmp_path):
    source = tmp_path/'data.csv'
    write(source)
    assert ingest(db, source, 'first')['inserted_rows'] == 2
    assert ingest(db, source, 'first')['replayed_rows'] == 2
    assert ingest(db, source, 'second')['inserted_rows'] == 0
    assert db.execute('SELECT count(*),sum(amount_minor) FROM transactions').fetchone() == (2, 200)


def test_conflict_rolls_back_entire_batch(db, tmp_path):
    source = tmp_path/'data.csv'
    write(source, ('a',))
    ingest(db, source, 'first')
    write(source, ('new', 'a'), '200')
    with pytest.raises(ValueError, match='conflicting source ID'):
        ingest(db, source, 'conflict')
    assert db.execute('SELECT count(*) FROM transactions').fetchone()[0] == 1
    assert db.execute("SELECT count(*) FROM ingestion_batches WHERE batch_id='conflict'").fetchone()[0] == 0


def test_changed_label_availability_conflicts(db, tmp_path):
    source = tmp_path/'data.csv'
    write(source)
    ingest(db, source, 'first')
    with pytest.raises(ValueError, match='conflicting source ID'):
        ingest(db, source, 'first', label_delay_days=1)


def test_api_case_audit_and_version_conflict(db, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    import src.sentinel.api as api
    schema=db.execute('SELECT current_schema()').fetchone()[0]
    def connection():
        return psycopg.connect(os.environ['SENTINEL_TEST_DATABASE_URL'], options=f'-c search_path={schema}')
    monkeypatch.setattr(api,'connect',connection)
    source=tmp_path/'data.csv';write(source,('case-a',))
    ingest(db,source,'api-case')
    client=TestClient(api.app)
    assert client.post('/cases/case-a').status_code==200
    assert client.post('/cases/case-a').status_code==200
    change=dict(expected_version=1,status='closed',decision='legitimate',reason='Reviewed evidence')
    assert client.patch('/cases/case-a',json=change).json()['version']==2
    assert client.patch('/cases/case-a',json=change).status_code==409
    events=client.get('/cases/case-a/events').json()
    assert len(events)==2
    assert events[-1]['decision']=='legitimate'


def test_api_import_replay_and_conflict(db, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    import src.sentinel.api as api
    schema = db.execute('SELECT current_schema()').fetchone()[0]
    monkeypatch.setattr(api, 'connect', lambda: psycopg.connect(
        os.environ['SENTINEL_TEST_DATABASE_URL'], options=f'-c search_path={schema}'))
    source = tmp_path/'api.csv'
    write(source)
    records = list(csv.DictReader(source.open()))
    client = TestClient(api.app)
    payload = dict(batch_id='api-import', records=records)
    first = client.post('/transactions', json=payload)
    assert first.status_code == 200
    assert first.json()['inserted_rows'] == 2
    assert client.post('/transactions', json=payload).json()['replayed_rows'] == 2
    records[0]['amount_minor'] = '900'
    assert client.post('/transactions', json=dict(batch_id='conflict', records=records)).status_code == 409
    assert db.execute('SELECT count(*),sum(amount_minor) FROM transactions').fetchone() == (2, 200)
