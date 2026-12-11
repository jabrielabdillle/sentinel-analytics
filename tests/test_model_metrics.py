import numpy as np
from src.sentinel.train import metrics


def test_perfect_classifier_metrics():
    result=metrics(np.array([0,0,1,1]),np.array([.1,.2,.8,.9]),.5)
    assert result['average_precision']==1
    assert result['confusion']==[[2,0],[0,2]]
    assert result['f1']==1


def test_anomaly_has_no_probability_brier():
    assert metrics(np.array([0,1]),np.array([2.,4.]),3,False)['brier'] is None
