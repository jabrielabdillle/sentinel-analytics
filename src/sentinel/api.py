"""Local research API. Bind to loopback; internet authentication is out of scope."""
import csv
import hashlib
import json
import os
import tempfile
import time
from functools import lru_cache
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, ConfigDict, model_validator
from .database import ingest
from .features import FEATURES
from .validate import FIELDS

app=FastAPI(title='Sentinel Analytics',version='0.1.0',description='Local synthetic fraud research API; not a public banking service.')


def connect():
    url=os.getenv('DATABASE_URL')
    if not url: raise HTTPException(503,'Database is not configured')
    return psycopg.connect(url)


@lru_cache
def artifact():
    path=Path(os.getenv('SENTINEL_MODEL_PATH','artifacts/models/selected.joblib'))
    if not path.exists(): raise HTTPException(503,'Train a model before scoring')
    # Only locally trained artifacts are trusted, never user-uploaded pickle.
    return joblib.load(path),hashlib.sha256(path.read_bytes()).hexdigest()


class Features(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    amount: float=Field(gt=0)
    hour_sin: float=Field(ge=-1,le=1)
    hour_cos: float=Field(ge=-1,le=1)
    customer_count_7d: int=Field(ge=0)
    customer_mean_7d: float=Field(ge=0)
    amount_ratio: float=Field(ge=0)
    terminal_count_7d: int=Field(ge=0)


class CaseUpdate(BaseModel):
    expected_version: int=Field(ge=1)
    status: Literal['open','in_review','closed']
    decision: Literal['unresolved','fraud','legitimate']
    reason: str=Field(min_length=3,max_length=1000)
    @model_validator(mode='after')
    def consistent(self):
        if (self.status=='closed') != (self.decision!='unresolved'):
            raise ValueError('Closed cases require a resolved decision; open cases remain unresolved')
        return self


@app.get('/health')
def health(): return {'status':'ok','mode':'local research','synthetic':True}


@app.post('/score')
def score(features:Features):
    saved,version=artifact()
    x=pd.DataFrame([features.model_dump()])[FEATURES]
    start=time.perf_counter()
    probability=float(saved['model'].predict_proba(x)[0,1])
    return {'score':probability,'score_kind':'probability','model':saved['name'],'model_version':version,'latency_ms':(time.perf_counter()-start)*1000,'feature_contract':'Externally supplied pre-event features; caller must preserve event-time semantics'}


@app.get('/transactions')
def transactions(customer_id:str|None=None, limit:int=Query(25,ge=1,le=100),offset:int=Query(0,ge=0,le=1000000)):
    with connect() as conn, conn.cursor(row_factory=dict_row) as cur:
        cur.execute('SELECT source_id,occurred_at,customer_id,terminal_id,amount_minor,currency FROM transactions WHERE (%s::text IS NULL OR customer_id=%s) ORDER BY occurred_at,source_id LIMIT %s OFFSET %s',(customer_id,customer_id,limit,offset))
        return cur.fetchall()


@app.get('/cases')
def cases(limit:int=Query(25,ge=1,le=100)):
    with connect() as conn, conn.cursor(row_factory=dict_row) as cur:
        cur.execute('SELECT * FROM investigation_cases ORDER BY updated_at DESC,source_id LIMIT %s',(limit,))
        return cur.fetchall()


@app.post('/cases/{source_id}')
def open_case(source_id:str):
    with connect() as conn:
        if not conn.execute('SELECT 1 FROM transactions WHERE source_id=%s',(source_id,)).fetchone(): raise HTTPException(404,'Transaction not found')
        conn.execute('INSERT INTO investigation_cases(source_id) VALUES (%s) ON CONFLICT DO NOTHING',(source_id,))
        conn.execute("INSERT INTO case_events(source_id,version,status,decision,reason,actor) VALUES (%s,1,'open','unresolved','Opened for review','local-demo') ON CONFLICT DO NOTHING",(source_id,))
    return {'source_id':source_id}


@app.patch('/cases/{source_id}')
def update_case(source_id:str, change:CaseUpdate):
    with connect() as conn:
        row=conn.execute('UPDATE investigation_cases SET status=%s,decision=%s,version=version+1,updated_at=now() WHERE source_id=%s AND version=%s RETURNING version',(change.status,change.decision,source_id,change.expected_version)).fetchone()
        if not row: raise HTTPException(409,'Case missing or version changed; reload before editing')
        conn.execute('INSERT INTO case_events(source_id,version,status,decision,reason,actor) VALUES (%s,%s,%s,%s,%s,%s)',(source_id,row[0],change.status,change.decision,change.reason,'local-demo'))
    return {'version':row[0]}


@app.get('/cases/{source_id}/events')
def events(source_id:str):
    with connect() as conn, conn.cursor(row_factory=dict_row) as cur:
        cur.execute('SELECT version,status,decision,reason,actor,created_at FROM case_events WHERE source_id=%s ORDER BY version',(source_id,))
        return cur.fetchall()


class ImportRequest(BaseModel):
    batch_id: str=Field(min_length=1,max_length=100)
    records: list[dict[str,str]]=Field(min_length=1,max_length=1000)


@app.post('/transactions')
def import_transactions(request:ImportRequest):
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/'batch.csv'
        try:
            with path.open('w',newline='') as file:
                writer=csv.DictWriter(file,fieldnames=FIELDS);writer.writeheader();writer.writerows(request.records)
            with connect() as conn: result=ingest(conn,path,request.batch_id)
        except (ValueError,TypeError,KeyError) as error:
            raise HTTPException(409,str(error)) from error
    return result
