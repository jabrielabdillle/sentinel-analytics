"""Validation-only policy selection and descriptive drift monitoring."""
import hashlib
import json
import os
import importlib.metadata
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score
from .features import build, partitions
from .policy import Observation, Assumptions, evaluate


def psi(reference, current):
    """Smoothed population stability index using reference-only deciles."""
    edges = np.unique(np.quantile(reference, np.linspace(0, 1, 11)))
    edges = np.r_[-np.inf, edges[1:-1], np.inf]
    a = np.histogram(reference, edges)[0] + .5
    b = np.histogram(current, edges)[0] + .5
    a, b = a/a.sum(), b/b.sum()
    return float(np.sum((b-a)*np.log(b/a)))


def observations(frame, scores):
    return [Observation(r.source_id,r.occurred_at.to_pydatetime(),int(r.amount_minor),r.currency,float(s),bool(r.is_fraud)) for r,s in zip(frame.itertuples(),scores)]


def summary(rows, assumptions):
    result = evaluate(rows, assumptions)
    result.pop('selected_ids')
    return result


def run():
    source = Path('data/derived/transactions.csv')
    frame, x = build(pd.read_csv(source,dtype={'source_id':str,'customer_id':str,'terminal_id':str}))
    masks = partitions(frame)
    path = Path('artifacts/models/selected.joblib')
    model = joblib.load(path)['model']
    scores = model.predict_proba(x)[:,1]
    val = observations(frame[masks['validation']],scores[masks['validation']])
    test = observations(frame[masks['test']],scores[masks['test']])
    base = Assumptions()
    # Predeclared 21-point grid, fixed daily budget and cost assumptions.
    grid = [replace(base,threshold=float(t)) for t in np.linspace(0,1,21)]
    chosen = max(grid,key=lambda a:evaluate(val,a)['net_benefit_minor'])
    # Amount-only rank is monotone and uses no labels to select candidates.
    amount = [replace(r,score=r.amount_minor/(r.amount_minor+10000)) for r in test]
    policies = {
        'no_review': summary(test,replace(base,daily_capacity=0)),
        'amount_top_50_per_day': summary(amount,replace(base,threshold=0)),
        'risk_top_50_per_day': summary(test,replace(base,threshold=0)),
        'validation_selected_threshold': summary(test,chosen),
    }
    as_of = frame.occurred_at.max()
    available = masks['test'] & (frame.occurred_at + pd.Timedelta(days=7) <= as_of)
    report = dict(synthetic=True,model_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        environment=dict(packages={name:importlib.metadata.version(name) for name in ['numpy','pandas','scikit-learn','xgboost','mlflow']},code_revision=os.getenv('GITHUB_SHA','local-uncommitted'),code_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path('src/sentinel/features.py'),Path('src/sentinel/train.py'),Path('src/sentinel/analysis.py')]}),
        selected_model_parameters={k:(None if isinstance(v,float) and not np.isfinite(v) else v) for k,v in model.get_params().items()},
        policy_selection=dict(cohort='validation only',threshold=chosen.threshold,candidates=21,daily_capacity=50,
            recovery_fraction='0.5',review_cost_minor=500,friction_cost_minor=1000),
        test_policies=policies,
        drift=dict(reference='train',current='test',feature_psi={f:psi(x.loc[masks['train'],f],x.loc[masks['test'],f]) for f in x.columns},score_psi=psi(scores[masks['train']],scores[masks['test']])),
        delayed_labels=dict(as_of=str(as_of),delay_days=7,eligible_rows=int(available.sum()),average_precision=float(average_precision_score(frame.loc[available,'is_fraud'],scores[available]))),
        limitations=['PSI is descriptive, not proof of concept drift or a universal alert threshold','Costs and recoverability are assumptions, not observed savings','Delayed-label metric excludes outcomes not yet available as of the final event','Policy candidates were specified after model benchmark; no test outcomes are used in threshold selection'])
    Path('reports/policy-monitoring.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__ == '__main__': run()
