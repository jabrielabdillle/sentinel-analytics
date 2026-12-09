import unittest
from dataclasses import replace
from datetime import datetime, timezone, timedelta
from decimal import Decimal

from src.sentinel.policy import Assumptions, Observation, evaluate


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.day = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        self.rows = [
            Observation("a", self.day, 10000, "SMU", .9, True),
            Observation("b", self.day, 2000, "SMU", .8, False),
            Observation("c", self.day, 4000, "SMU", .1, True),
        ]

    def test_hand_calculated_costs(self):
        result = evaluate(self.rows, Assumptions(review_cost_minor=100, friction_cost_minor=200))
        self.assertEqual(result["baseline_exposure_minor"], 14000)
        self.assertEqual(result["potential_prevented_minor"], 5000)
        self.assertEqual(result["residual_loss_minor"], 9000)
        self.assertEqual(result["total_policy_cost_minor"], 9400)
        self.assertEqual(result["net_benefit_minor"], 4600)
        self.assertEqual(result["roi"], 11.5)
        self.assertEqual((result["precision"], result["recall"]), (.5, .5))

    def test_capacity_resets_daily_and_ties_are_stable(self):
        rows = [replace(self.rows[1], score=.9), self.rows[0], replace(self.rows[2], occurred_at=self.day + timedelta(days=1), score=.9)]
        self.assertEqual(evaluate(rows, Assumptions(daily_capacity=1))["selected_ids"], ["a", "c"])

    def test_labels_do_not_affect_selection(self):
        flipped = [replace(x, is_fraud=not x.is_fraud) for x in self.rows]
        a = Assumptions(daily_capacity=1)
        self.assertEqual(evaluate(self.rows, a)["selected_ids"], evaluate(flipped, a)["selected_ids"])

    def test_zero_capacity_and_zero_denominator(self):
        result = evaluate(self.rows, Assumptions(daily_capacity=0))
        self.assertEqual(result["total_policy_cost_minor"], 14000)
        self.assertIsNone(result["roi"])
        self.assertIsNone(result["precision"])

    def test_per_transaction_recovery_rounding(self):
        result = evaluate([replace(self.rows[0], amount_minor=3)], Assumptions())
        self.assertEqual(result["potential_prevented_minor"], 2)

    def test_empty_cohort(self):
        result = evaluate([], Assumptions())
        self.assertIsNone(result["currency"])
        self.assertIsNone(result["recall"])
        self.assertEqual(result["net_benefit_minor"], 0)

    def test_utc_capacity_boundary(self):
        other = replace(self.rows[1], occurred_at=datetime(2026, 1, 2, 1, tzinfo=timezone(timedelta(hours=14))))
        self.assertEqual(evaluate([self.rows[0], other], Assumptions(daily_capacity=1))["flagged"], 1)

    def test_invalid_observations(self):
        for changes in [{"score": float("nan")}, {"score": True}, {"amount_minor": 1.5}, {"amount_minor": -1}, {"occurred_at": datetime(2026, 1, 1)}, {"is_fraud": 1}, {"source_id": ""}, {"currency": ""}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                evaluate([replace(self.rows[0], **changes)], Assumptions())

    def test_duplicate_and_mixed_currency_rejected(self):
        for rows in [[self.rows[0], self.rows[0]], [self.rows[0], replace(self.rows[1], currency="CAD")]]:
            with self.assertRaises(ValueError):
                evaluate(rows, Assumptions())

    def test_invalid_assumptions(self):
        for changes in [{"daily_capacity": True}, {"daily_capacity": -1}, {"threshold": 1.1}, {"review_cost_minor": -1}, {"recovery_fraction": Decimal("NaN")}, {"recovery_fraction": Decimal("1.1")}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                evaluate(self.rows, replace(Assumptions(), **changes))


if __name__ == "__main__":
    unittest.main()
