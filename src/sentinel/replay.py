"""Replay validated transactions in bounded batches into the local API."""
import argparse
import csv
import hashlib
import time
from pathlib import Path
import httpx


def replay(source:Path,url:str,batch_size=100,delay=0.1):
    if not 1<=batch_size<=1000 or delay<0: raise ValueError('Invalid replay bounds')
    digest=hashlib.sha256(source.read_bytes()).hexdigest()[:16]
    with source.open() as file:
        rows=list(csv.DictReader(file))
    with httpx.Client(base_url=url,timeout=60) as client:
        for start in range(0,len(rows),batch_size):
            response=client.post('/transactions',json={'batch_id':f'replay-{digest}-{start}-{batch_size}','records':rows[start:start+batch_size]})
            response.raise_for_status()
            print(response.json())
            time.sleep(delay)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path('data/derived/transactions.csv'));p.add_argument('--url',default='http://127.0.0.1:8000');a=p.parse_args();replay(a.source,a.url)
