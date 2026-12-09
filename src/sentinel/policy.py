"""Capacity-constrained policy evaluation; monetary outcomes are simulated."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from math import isfinite


@dataclass(frozen=True)
class Observation:
    source_id: str
    occurred_at: datetime
    amount_minor: int
    currency: str
    score: float
    is_fraud: bool


@dataclass(frozen=True)
class Assumptions:
    threshold: float = 0.5
    daily_capacity: int = 50
    recovery_fraction: Decimal = Decimal("0.5")
    review_cost_minor: int = 500
    friction_cost_minor: int = 1000


def _integer(value, name, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


def _probability(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number in [0, 1]")
    if not isfinite(value) or not 0 <= value <= 1:
        raise ValueError(f"{name} must be a finite number in [0, 1]")


def evaluate(observations: list[Observation], assumptions: Assumptions) -> dict:
    """Rank eligible transactions by score per UTC day, then evaluate labels.

    Labels are consulted only after selection. Recovery rounds per transaction
    to the nearest minor unit, with halves rounded up. Empty cohorts have no
    inferred currency. ROI is null when operating cost is zero.
    """
    _probability(assumptions.threshold, "threshold")
    _integer(assumptions.daily_capacity, "daily_capacity")
    _integer(assumptions.review_cost_minor, "review_cost_minor")
    _integer(assumptions.friction_cost_minor, "friction_cost_minor")
    r = assumptions.recovery_fraction
    if not isinstance(r, Decimal) or not r.is_finite() or not Decimal(0) <= r <= Decimal(1):
        raise ValueError("recovery_fraction must be a finite Decimal in [0, 1]")
    seen, currencies = set(), set()
    days = defaultdict(list)
    for row in observations:
        if not isinstance(row.source_id, str) or not row.source_id.strip() or row.source_id in seen:
            raise ValueError("source_id must be nonempty and unique")
        seen.add(row.source_id)
        _integer(row.amount_minor, "amount_minor", 1)
        _probability(row.score, "score")
        if type(row.is_fraud) is not bool:
            raise ValueError("is_fraud must be boolean")
        if not isinstance(row.currency, str) or not row.currency.strip():
            raise ValueError("currency must be explicit")
        currencies.add(row.currency)
        if not isinstance(row.occurred_at, datetime) or row.occurred_at.utcoffset() is None:
            raise ValueError("occurred_at must be timezone-aware")
        if row.score >= assumptions.threshold:
            days[row.occurred_at.astimezone(timezone.utc).date()].append(row)
    if len(currencies) > 1:
        raise ValueError("mixed currencies require separate evaluations")
    selected = []
    for day in sorted(days):
        selected.extend(sorted(days[day], key=lambda x: (-x.score, x.source_id))[:assumptions.daily_capacity])
    tp = sum(x.is_fraud for x in selected)
    fp = len(selected) - tp
    frauds = sum(x.is_fraud for x in observations)
    exposure = sum(x.amount_minor for x in observations if x.is_fraud)
    prevented = sum(int((Decimal(x.amount_minor) * r).quantize(Decimal("1"), rounding=ROUND_HALF_UP)) for x in selected if x.is_fraud)
    review_cost = len(selected) * assumptions.review_cost_minor
    friction_cost = fp * assumptions.friction_cost_minor
    operating_cost = review_cost + friction_cost
    net_benefit = prevented - operating_cost
    return {
        "simulated": True,
        "currency": next(iter(currencies), None),
        "transactions": len(observations),
        "selected_ids": [x.source_id for x in selected],
        "flagged": len(selected), "true_positives": tp, "false_positives": fp,
        "false_negatives": frauds - tp,
        "true_negatives": len(observations) - frauds - fp,
        "precision": tp / len(selected) if selected else None,
        "recall": tp / frauds if frauds else None,
        "baseline_exposure_minor": exposure,
        "potential_prevented_minor": prevented,
        "residual_loss_minor": exposure - prevented,
        "review_cost_minor": review_cost,
        "false_positive_cost_minor": friction_cost,
        "total_policy_cost_minor": exposure - prevented + operating_cost,
        "net_benefit_minor": net_benefit,
        "roi": net_benefit / operating_cost if operating_cost else None,
    }
