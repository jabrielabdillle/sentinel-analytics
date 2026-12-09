"""Generate a pinned Handbook-derived dataset without executing notebooks."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

from .simulator import generate_dataset, add_frauds


def generate(output: Path, customers=1000, terminals=1000, days=90):
    if customers < 3 or terminals < 2 or days < 2:
        raise ValueError("need >=3 customers, >=2 terminals, >=2 days")
    output.mkdir(parents=True, exist_ok=True)
    profiles, terminal_profiles, transactions = generate_dataset(
        n_customers=customers, n_terminals=terminals, nb_days=days,
        start_date="2025-01-01", r=10)
    transactions = add_frauds(profiles, terminal_profiles, transactions)
    frame = pd.DataFrame({
        "source_id": transactions.TRANSACTION_ID.map(lambda x: f"hb-{x}"),
        "occurred_at": pd.to_datetime(transactions.TX_DATETIME, utc=True).map(lambda x: x.isoformat()),
        "customer_id": transactions.CUSTOMER_ID.astype(int).astype(str),
        "terminal_id": transactions.TERMINAL_ID.astype(int).astype(str),
        "amount_minor": (transactions.TX_AMOUNT * 100).round().astype("int64"),
        "currency": "SMU", "is_fraud": transactions.TX_FRAUD.astype(int),
        "scenario": transactions.TX_FRAUD_SCENARIO.astype(int),
    })
    # Zero amounts can arise from upstream rounding; retain them in raw data
    # so validation reports them rather than silently altering source facts.
    target = output / "transactions.csv"
    frame.to_csv(target, index=False, lineterminator="\n")
    manifest = {
        "synthetic": True, "source": "Fraud Detection Handbook simulator (adapted)",
        "source_commit": "81cf7d1714bb7b2f5b496407d9055d91dc68dc25",
        "source_notebook_sha256": "3906c03740e37ecf1606f548fa937a2e8664127f76a54edad43d1bd64e9a731b",
        "generator_sha256": hashlib.sha256(Path(__file__).with_name("simulator.py").read_bytes()).hexdigest(),
        "csv_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "configuration": {"customers": customers, "terminals": terminals, "days": days, "radius": 10, "start_date": "2025-01-01", "customer_seed": 0, "terminal_seed": 1, "per_customer_seed": "customer_id", "fraud_seed": "day"},
        "rows": len(frame), "fraud_rows": int(frame.is_fraud.sum()),
        "amount_minor": int(frame.amount_minor.sum()), "currency": "SMU",
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "limitations": ["Synthetic simulator rules, not bank transactions", "SMU is not CAD", "Latent fraud labels are not investigator confirmations", "Scenario is diagnostic only and must not be a predictor"],
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/raw"))
    parser.add_argument("--customers", type=int, default=1000)
    parser.add_argument("--terminals", type=int, default=1000)
    parser.add_argument("--days", type=int, default=90)
    args = parser.parse_args()
    print(json.dumps(generate(args.output, args.customers, args.terminals, args.days), indent=2))
