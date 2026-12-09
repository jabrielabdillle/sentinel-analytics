import csv
import tempfile
import unittest
from pathlib import Path

from src.sentinel.validate import FIELDS, validate


class DataTests(unittest.TestCase):
    def write(self, path, rows):
        with path.open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    def row(self, **updates):
        return dict(source_id="a", occurred_at="2025-01-01T12:00:00+00:00", customer_id="1", terminal_id="2", amount_minor="100", currency="SMU", is_fraud="0", scenario="0") | updates

    def test_duplicates_and_quarantine_reconcile(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.write(root / "raw.csv", [self.row(), self.row(), self.row(source_id="b", amount_minor="NaN")])
            report = validate(root / "raw.csv", root / "out")
            self.assertEqual((report["input_rows"], report["accepted_rows"], report["duplicate_rows"], report["rejected_rows"]), (3, 1, 1, 1))
            self.assertEqual(report["accepted_amount_minor"], 100)
            self.assertTrue(report["row_reconciliation_passed"])

    def test_conflicting_id_fails_before_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.write(root / "raw.csv", [self.row(), self.row(amount_minor="200")])
            with self.assertRaises(RuntimeError):
                validate(root / "raw.csv", root / "out")
            self.assertFalse((root / "out").exists())

    def test_equivalent_timezones_are_duplicate(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.write(root / "raw.csv", [self.row(), self.row(occurred_at="2025-01-01T07:00:00-05:00")])
            self.assertEqual(validate(root / "raw.csv", root / "out")["duplicate_rows"], 1)

    def test_generated_sample_reproduces(self):
        from src.sentinel.generate import generate
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first = generate(root / "a", customers=5, terminals=50, days=3)
            second = generate(root / "b", customers=5, terminals=50, days=3)
            self.assertEqual(first["csv_sha256"], second["csv_sha256"])
            self.assertGreater(first["rows"], 0)
            result = validate(root / "a/transactions.csv", root / "validated")
            self.assertEqual(result["accepted_rows"], first["rows"])
