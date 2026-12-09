"""Strict raw CSV validation with explicit quarantine and reconciliation."""
import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ["source_id", "occurred_at", "customer_id", "terminal_id", "amount_minor", "currency", "is_fraud", "scenario"]


def canonicalize(row):
    if set(row) != set(FIELDS):
        raise ValueError("schema mismatch")
    result = dict(row)
    for key in ("source_id", "customer_id", "terminal_id", "currency"):
        if not isinstance(row[key], str) or not row[key].strip() or row[key] != row[key].strip():
            raise ValueError(f"invalid {key}")
    when = datetime.fromisoformat(row["occurred_at"])
    if when.utcoffset() is None:
        raise ValueError("timestamp must have timezone")
    result["occurred_at"] = when.astimezone(timezone.utc).isoformat()
    if not row["amount_minor"].isascii() or not row["amount_minor"].isdigit() or int(row["amount_minor"]) <= 0:
        raise ValueError("amount_minor must be a positive integer")
    result["amount_minor"] = int(row["amount_minor"])
    if row["is_fraud"] not in ("0", "1") or row["scenario"] not in ("0", "1", "2", "3"):
        raise ValueError("invalid label/scenario")
    result["is_fraud"] = int(row["is_fraud"])
    result["scenario"] = int(row["scenario"])
    if bool(result["is_fraud"]) != bool(result["scenario"]):
        raise ValueError("label/scenario mismatch")
    return result


def validate(source: Path, output: Path):
    seen, accepted, rejected = {}, [], []
    duplicates = 0
    input_count = 0
    with source.open(newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS:
            raise ValueError("CSV header does not match version 1 contract")
        for line, raw in enumerate(reader, start=2):
            input_count += 1
            try:
                row = canonicalize(raw)
                old = seen.get(row["source_id"])
                if old is not None:
                    if old != row:
                        # A conflicting source ID makes the batch ambiguous;
                        # fail before writing any accepted export.
                        raise RuntimeError(f"conflicting source ID at line {line}: {row['source_id']}")
                    duplicates += 1
                    continue
                seen[row["source_id"]] = row
                accepted.append(row)
            except (ValueError, TypeError, AttributeError) as error:
                rejected.append({"line": line, "reason": str(error), "record": raw})
    currencies = {r["currency"] for r in accepted}
    if len(currencies) > 1:
        raise ValueError("mixed currencies: split before import")
    report = {
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "input_rows": input_count, "accepted_rows": len(accepted),
        "duplicate_rows": duplicates, "rejected_rows": len(rejected),
        "accepted_amount_minor": sum(r["amount_minor"] for r in accepted),
        "currency": next(iter(currencies), None),
        "row_reconciliation_passed": input_count == len(accepted) + duplicates + len(rejected),
        "amount_reconciliation_scope": "Accepted valid rows only; rejected malformed amounts are not assigned a monetary value",
    }
    output.mkdir(parents=True, exist_ok=True)
    with (output / "transactions.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(accepted)
    (output / "quarantine.json").write_text(json.dumps(rejected, indent=2) + "\n")
    (output / "quality.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=Path("data/raw/transactions.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/derived"))
    args = parser.parse_args()
    print(json.dumps(validate(args.source, args.output), indent=2))
