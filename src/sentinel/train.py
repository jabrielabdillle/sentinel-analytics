"""Reproducible chronological benchmark and browser/BI exports."""
import hashlib
import json
import platform
import time
from pathlib import Path

import joblib
import mlflow
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_auc_score, precision_recall_fscore_support, confusion_matrix, brier_score_loss
from sklearn.inspection import permutation_importance
from xgboost import XGBClassifier
from .features import build, partitions, FEATURES
from .policy import Observation, Assumptions, evaluate


def metrics(y, score, threshold, probability=True):
    pred = score >= threshold
    p, r, f, _ = precision_recall_fscore_support(y, pred, average='binary', zero_division=0)
    return dict(average_precision=float(average_precision_score(y, score)), roc_auc=float(roc_auc_score(y, score)), precision=float(p), recall=float(r), f1=float(f), confusion=confusion_matrix(y, pred, labels=[0, 1]).tolist(), brier=float(brier_score_loss(y, score)) if probability else None)


def run():
    output = Path('artifacts/models'); output.mkdir(parents=True, exist_ok=True)
    public = Path('web/public/data'); public.mkdir(parents=True, exist_ok=True)
    source = Path('data/derived/transactions.csv')
    frame, x = build(pd.read_csv(source, dtype={'source_id':str, 'customer_id':str, 'terminal_id':str}))
    masks = partitions(frame)
    y = frame.is_fraud
    train, val, test = [masks[k] for k in ('train', 'validation', 'test')]
    models = {
        'Logistic regression': make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42)),
        'Random forest': RandomForestClassifier(n_estimators=100, max_depth=12, min_samples_leaf=20, class_weight='balanced', random_state=42, n_jobs=2),
        'XGBoost': XGBClassifier(n_estimators=120, max_depth=4, learning_rate=.06, subsample=.8, colsample_bytree=.9, reg_lambda=5, random_state=42, n_jobs=2),
        'Isolation Forest': IsolationForest(n_estimators=100, contamination='auto', random_state=42, n_jobs=2),
    }
    mlflow.set_tracking_uri('sqlite:///artifacts/mlflow.db')
    mlflow.set_experiment('sentinel-chronological-v1')
    scores, results = {}, []
    for name, model in models.items():
        start = time.perf_counter()
        model.fit(x[train], y[train])
        fit_seconds = time.perf_counter() - start
        probability = name != 'Isolation Forest'
        def predict(data):
            return model.predict_proba(data)[:, 1] if probability else -model.score_samples(data)
        score = predict(x)
        scores[name] = score
        candidates = np.unique(np.quantile(score[val], np.linspace(0, 1, 101)))
        # F1 is a diagnostic operating point. Capacity/cost policies remain a
        # separate explicitly simulated decision layer.
        threshold = max(candidates, key=lambda t: metrics(y[val], score[val], t, probability)['f1'])
        batch = x[test].iloc[:256]
        timings=[]
        predict(batch)
        for _ in range(20):
            start=time.perf_counter(); predict(batch); timings.append((time.perf_counter()-start)*1000)
        result = dict(name=name, score_kind='probability' if probability else 'anomaly', threshold=float(threshold), fit_seconds=fit_seconds, validation=metrics(y[val],score[val],threshold,probability), test=metrics(y[test],score[test],threshold,probability), latency=dict(batch_size=len(batch), warm_batch_p50_ms=float(np.median(timings)), warm_batch_p95_ms=float(np.quantile(timings,.95)), repeats=20))
        results.append(result)
        with mlflow.start_run(run_name=name):
            mlflow.log_params({'seed':42, 'features':','.join(FEATURES), 'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(), 'train_end_exclusive':'2025-02-15', 'validation_start':'2025-02-22', 'test_start':'2025-03-15'})
            mlflow.log_metrics({f'test_{k}':v for k,v in result['test'].items() if isinstance(v,(int,float))})
            mlflow.log_metric('validation_average_precision', result['validation']['average_precision'])
            mlflow.log_dict(result, 'evaluation.json')
            joblib.dump(model, output / 'current.joblib')
            mlflow.log_artifact(str(output / 'current.joblib'))
    selected = max((r for r in results if r['score_kind']=='probability'), key=lambda r:r['validation']['average_precision'])['name']
    model=models[selected]; score=scores[selected]
    joblib.dump({'model':model,'features':FEATURES,'name':selected}, output/'selected.joblib')
    test_frame=frame[test].copy(); test_frame['score']=score[test]
    test_frame['occurred_at']=test_frame.occurred_at.map(lambda d:d.isoformat())
    observations=[Observation(r.source_id,pd.Timestamp(r.occurred_at).to_pydatetime(),int(r.amount_minor),r.currency,float(r.score),bool(r.is_fraud)) for r in test_frame.itertuples()]
    policy=evaluate(observations,Assumptions())
    # Day-block bootstrap, conditional on fitted model; does not estimate
    # uncertainty due to retraining or changes in fraud mechanisms.
    day=test_frame.occurred_at.str[:10].to_numpy(); days=np.unique(day); rng=np.random.default_rng(42)
    ap=[]
    for _ in range(100):
        idx=np.concatenate([np.flatnonzero(day==d) for d in rng.choice(days,len(days),replace=True)])
        yy=test_frame.is_fraud.to_numpy()[idx]
        if len(np.unique(yy))==2: ap.append(average_precision_score(yy,test_frame.score.to_numpy()[idx]))
    importance=permutation_importance(model,x[val],y[val],scoring='average_precision',n_repeats=3,random_state=42,n_jobs=1)
    explanation=[dict(feature=f,mean_ap_drop=float(m),std=float(s)) for f,m,s in zip(FEATURES,importance.importances_mean,importance.importances_std)]
    calibration=[]
    for lo in np.arange(0,1,.1):
        keep=(test_frame.score>=lo)&(test_frame.score<(lo+.1) if lo<.9 else test_frame.score<=1)
        if keep.any(): calibration.append(dict(lower=float(lo),count=int(keep.sum()),predicted=float(test_frame.loc[keep,'score'].mean()),observed=float(test_frame.loc[keep,'is_fraud'].mean())))
    report=dict(synthetic=True,currency='SMU',selected_model=selected,selection='Validation average precision among probability models; test never selects model',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),features=FEATURES,models=results,splits={k:dict(rows=int(m.sum()),frauds=int(y[m].sum()),start=str(frame.loc[m,'occurred_at'].min()),end=str(frame.loc[m,'occurred_at'].max())) for k,m in masks.items()},ap_bootstrap_95=[float(v) for v in np.quantile(ap,[.025,.975])],bootstrap_replicates=len(ap),importance=explanation,calibration=calibration,policy=policy,environment=dict(python=platform.python_version(),platform=platform.platform()),limitations=['Synthetic generator rules are easier than real fraud','SMU is not CAD; all financial benefits are simulations','No protected characteristics or fairness claims','Permutation importance is global association, not a causal explanation','Latency includes preprocessing but excludes HTTP/database time'])
    (public/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    # Entire test cohort, no hidden sampling for browser costs or counts.
    test_frame[['source_id','occurred_at','customer_id','terminal_id','amount_minor','currency','is_fraud','score']].to_json(public/'transactions.json',orient='records',double_precision=12)
    test_frame.to_csv(public/'transactions.csv',index=False)
    Path('reports').mkdir(exist_ok=True)
    (Path('reports')/'benchmark.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'selected':selected,'models':results,'splits':report['splits']},indent=2))


if __name__=='__main__': run()
